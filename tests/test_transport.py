"""Transport tests."""

import errno
import socket
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from bleak.exc import BleakError
from habluetooth import BaseHaRemoteScanner
import pytest

from custom_components.nelko_p21 import transport as module
from custom_components.nelko_p21.protocol import P21Client, P21ConnectionError

from .conftest import ADDRESS

ROLL = bytes.fromhex("000c011203000301121215280f0eed03")


async def test_classic_round_trip(socket_enabled):
    ours, printer = socket.socketpair()
    transport = module.ClassicTransport(ours)
    printer.sendall(b"stale")
    assert await transport.read(1) == b"stale"
    assert await transport.read(0) == b""
    await transport.write(b"CONFIG?\r\n")
    assert printer.recv(64) == b"CONFIG?\r\n"
    printer.close()
    with pytest.raises(P21ConnectionError):
        await transport.read(1)
    await transport.close()


async def test_ble_chunks_and_replies(hass):
    client = MagicMock(is_connected=True)
    client.start_notify = AsyncMock()
    client.disconnect = AsyncMock()
    written = []

    async def write(uuid, data, response):
        assert (uuid, response) == (module.UUID_WRITE, False)
        written.append(data)
        if data.endswith(b"!o\r\n"):
            notify = client.start_notify.call_args_list[0].args[1]
            notify(None, bytearray(ROLL[:9]))
            notify(None, bytearray(ROLL[9:]))

    client.write_gatt_char = write
    with patch.object(module, "establish_connection", AsyncMock(return_value=client)):
        transport = await module.BleTransport.connect(SimpleNamespace(name="P21", address=ADDRESS))
    await transport.write(bytes(50))
    assert [len(chunk) for chunk in written] == [20, 20, 10]
    assert (await P21Client(transport).get_roll()).label.length_mm == 40


def _route(local, proxy, device):
    remote = MagicMock(spec=BaseHaRemoteScanner)
    scanners = ([MagicMock()] if local else []) + ([remote] if proxy else [])
    return patch.multiple(
        module.bluetooth,
        async_current_scanners=lambda hass: scanners,
        async_last_service_info=lambda *a, **k: SimpleNamespace(source="x") if device else None,
        async_scanner_by_source=lambda *a: remote if proxy else MagicMock(),
        async_ble_device_from_address=lambda *a, **k: device,
    )


@pytest.mark.parametrize(
    ("local", "proxy", "expected"),
    [
        (True, False, ["classic", "ble"]),
        (True, True, ["ble", "classic"]),
        (False, True, ["ble"]),
    ],
)
async def test_order_of_connections(hass, local, proxy, expected):
    tried = []

    def fail(kind):
        async def connect(target):
            tried.append(kind)
            raise P21ConnectionError(kind)

        return connect

    with (
        _route(local, proxy, MagicMock()),
        patch.object(module.ClassicTransport, "connect", fail("classic")),
        patch.object(module.BleTransport, "connect", fail("ble")),
        pytest.raises(P21ConnectionError),
    ):
        await module.async_connect(hass, ADDRESS, "auto")
    assert tried == expected


async def test_receive_only_proxy_is_reported(hass):
    with _route(False, True, None), pytest.raises(module.NoRouteError):
        await module.async_connect(hass, ADDRESS, "auto")


@pytest.fixture
def ble_client():
    client = MagicMock(is_connected=True)
    client.start_notify = AsyncMock()
    client.write_gatt_char = AsyncMock()
    client.disconnect = AsyncMock()
    with patch.object(module, "establish_connection", AsyncMock(return_value=client)):
        yield client


async def _connect_ble():
    return await module.BleTransport.connect(SimpleNamespace(name="P21", address=ADDRESS))


@pytest.mark.parametrize("error", [BleakError("gone"), TimeoutError()])
async def test_ble_connection_fails(error):
    with (
        patch.object(module, "establish_connection", AsyncMock(side_effect=error)),
        pytest.raises(P21ConnectionError, match=r"Bluetooth LE: (gone|TimeoutError)"),
    ):
        await _connect_ble()


async def test_ble_disconnects_when_subscribing_fails(ble_client):
    ble_client.start_notify.side_effect = BleakError("no characteristic")
    with pytest.raises(P21ConnectionError):
        await _connect_ble()
    ble_client.disconnect.assert_awaited_once()


async def test_ble_connection_lost_while_writing(ble_client):
    transport = await _connect_ble()
    ble_client.write_gatt_char.side_effect = [None, BleakError("lost")]
    with pytest.raises(P21ConnectionError, match="lost"):
        await transport.write(bytes(60))


async def test_ble_read_without_data(ble_client):
    transport = await _connect_ble()
    assert await transport.read(0) == b""
    assert await transport.read(0.01) == b""
    ble_client.is_connected = False
    with pytest.raises(P21ConnectionError, match="disconnected"):
        await transport.read(1)


async def test_ble_error_while_disconnecting_is_ignored(ble_client):
    transport = await _connect_ble()
    ble_client.disconnect.side_effect = BleakError("already gone")
    await transport.close()


@pytest.fixture
def classic_socket():
    sock = MagicMock()
    with (
        patch.object(module.socket, "AF_BLUETOOTH", 31, create=True),
        patch.object(module.socket, "BTPROTO_RFCOMM", 3, create=True),
        patch.object(module.socket, "socket", return_value=sock),
    ):
        yield sock


async def test_classic_connects_to_channel_1(classic_socket):
    await module.ClassicTransport.connect(ADDRESS)
    classic_socket.connect.assert_called_once_with((ADDRESS, 1))
    classic_socket.close.assert_not_called()


@pytest.mark.parametrize(
    ("code", "error"),
    [(errno.EHOSTDOWN, P21ConnectionError), (errno.ENODEV, module.NoRouteError)],
)
async def test_classic_connection_fails(classic_socket, code, error):
    classic_socket.connect.side_effect = OSError(code, "failed")
    with pytest.raises(P21ConnectionError) as err:
        await module.ClassicTransport.connect(ADDRESS)
    assert type(err.value) is error
    classic_socket.close.assert_called_once()


async def test_classic_connection_lost(classic_socket):
    transport = await module.ClassicTransport.connect(ADDRESS)
    classic_socket.sendall.side_effect = BrokenPipeError(errno.EPIPE, "lost")
    with pytest.raises(P21ConnectionError, match="lost"):
        await transport.write(b"x")
    classic_socket.recv.side_effect = ConnectionResetError(errno.ECONNRESET, "reset")
    with pytest.raises(P21ConnectionError, match="reset"):
        await transport.read(1)


async def test_classic_without_support_in_python(monkeypatch):
    monkeypatch.delattr(module.socket, "AF_BLUETOOTH", raising=False)
    with pytest.raises(module.NoRouteError):
        await module.ClassicTransport.connect(ADDRESS)


async def test_second_way_is_used_when_the_first_fails(hass):
    expected = object()
    with (
        _route(True, False, MagicMock()),
        patch.object(
            module.ClassicTransport, "connect", AsyncMock(side_effect=P21ConnectionError("x"))
        ),
        patch.object(module.BleTransport, "connect", AsyncMock(return_value=expected)),
    ):
        assert await module.async_connect(hass, ADDRESS, "auto") is expected


async def test_chosen_way_has_no_fallback(hass):
    ble = AsyncMock()
    with (
        _route(True, True, MagicMock()),
        patch.object(
            module.ClassicTransport, "connect", AsyncMock(side_effect=P21ConnectionError("x"))
        ),
        patch.object(module.BleTransport, "connect", ble),
        pytest.raises(P21ConnectionError),
    ):
        await module.async_connect(hass, ADDRESS, "classic")
    ble.assert_not_called()


async def test_client_disconnects_after_an_error(hass):
    transport = AsyncMock()
    with (
        patch.object(module, "async_connect", AsyncMock(return_value=transport)),
        pytest.raises(RuntimeError),
    ):
        async with module.async_client(hass, ADDRESS):
            raise RuntimeError
    transport.close.assert_awaited_once()
