"""Transport tests."""

import socket
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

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


async def test_timeout_is_named_in_the_error():
    device = SimpleNamespace(name="P21", address=ADDRESS)
    with (
        patch.object(module, "establish_connection", AsyncMock(side_effect=TimeoutError())),
        pytest.raises(P21ConnectionError, match="TimeoutError"),
    ):
        await module.BleTransport.connect(device)
