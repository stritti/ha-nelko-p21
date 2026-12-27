"""Bluetooth connections to the printer.

The printer offers the same protocol over Bluetooth Classic (RFCOMM) and over
Bluetooth LE. Classic needs an adapter on the Home Assistant host. LE also works
through proxies that can hold connections, such as ESPHome.
"""

import asyncio
import errno
import logging
import socket

from bleak.backends.characteristic import BleakGATTCharacteristic
from bleak.backends.device import BLEDevice
from bleak.exc import BleakError
from bleak_retry_connector import BleakClientWithServiceCache, establish_connection
from habluetooth import BaseHaRemoteScanner

from homeassistant.components import bluetooth
from homeassistant.core import HomeAssistant

from .const import CONNECTION_AUTO, CONNECTION_BLE, CONNECTION_CLASSIC
from .protocol import P21ConnectionError, P21Error, Transport

_LOGGER = logging.getLogger(__name__)

UUID_NOTIFY = "0000ff01-0000-1000-8000-00805f9b34fb"
UUID_WRITE = "0000ff02-0000-1000-8000-00805f9b34fb"
UUID_CREDITS = "0000ff03-0000-1000-8000-00805f9b34fb"

# The printer has an MTU of 23. Paced writes do not need its flow control.
BLE_CHUNK = 20
BLE_CHUNK_DELAY = 0.015

RFCOMM_CHANNEL = 1
CONNECT_TIMEOUT = 15
WRITE_TIMEOUT = 20


class NoRouteError(P21ConnectionError):
    """Home Assistant has no Bluetooth hardware that can reach the printer."""


class BleTransport(Transport):
    """Connection over Bluetooth LE."""

    def __init__(self, client: BleakClientWithServiceCache) -> None:
        """Use a connected client."""
        self._client = client
        self._received: asyncio.Queue[bytes] = asyncio.Queue()

    @classmethod
    async def connect(cls, device: BLEDevice) -> BleTransport:
        """Connect and subscribe to replies."""
        try:
            client = await establish_connection(
                BleakClientWithServiceCache, device, device.name or device.address
            )
        except (BleakError, TimeoutError) as err:
            raise P21ConnectionError(f"Bluetooth LE: {str(err) or type(err).__name__}") from err
        transport = cls(client)
        try:
            await client.start_notify(UUID_NOTIFY, transport._on_notify)
            await client.start_notify(UUID_CREDITS, lambda _char, _data: None)
        except (BleakError, TimeoutError) as err:
            await transport.close()
            raise P21ConnectionError(f"Bluetooth LE: {str(err) or type(err).__name__}") from err
        except BaseException:
            await transport.close()
            raise
        return transport

    def _on_notify(self, _char: BleakGATTCharacteristic, data: bytearray) -> None:
        self._received.put_nowait(bytes(data))

    async def write(self, data: bytes) -> None:
        """Send bytes in paced chunks."""
        try:
            for start in range(0, len(data), BLE_CHUNK):
                await self._client.write_gatt_char(
                    UUID_WRITE, data[start : start + BLE_CHUNK], response=False
                )
                await asyncio.sleep(BLE_CHUNK_DELAY)
        except (BleakError, TimeoutError) as err:
            raise P21ConnectionError(f"Bluetooth LE: {str(err) or type(err).__name__}") from err

    async def read(self, timeout: float) -> bytes:
        """Return the next notification."""
        if not self._received.empty():
            return self._received.get_nowait()
        if not self._client.is_connected:
            raise P21ConnectionError("Bluetooth LE: the printer disconnected")
        if timeout <= 0:
            return b""
        try:
            async with asyncio.timeout(timeout):
                return await self._received.get()
        except TimeoutError:
            return b""

    async def close(self) -> None:
        """Disconnect."""
        try:
            await self._client.disconnect()
        except (BleakError, TimeoutError) as err:
            _LOGGER.debug("Error while disconnecting: %s", err)


class ClassicTransport(Transport):
    """Connection over Bluetooth Classic, using a blocking socket in a thread."""

    def __init__(self, sock: socket.socket) -> None:
        """Use a connected socket."""
        self._sock = sock

    @classmethod
    async def connect(cls, address: str) -> ClassicTransport:
        """Open RFCOMM channel 1."""
        if not hasattr(socket, "AF_BLUETOOTH"):
            raise NoRouteError("Bluetooth Classic: not supported by this Python build")
        try:
            return cls(await asyncio.to_thread(cls._open, address))
        except OSError as err:
            if err.errno in (errno.EAFNOSUPPORT, errno.EPROTONOSUPPORT, errno.ENODEV):
                raise NoRouteError(f"Bluetooth Classic: {err}") from err
            raise P21ConnectionError(f"Bluetooth Classic: {err}") from err

    @staticmethod
    def _open(address: str) -> socket.socket:
        sock = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
        try:
            sock.settimeout(CONNECT_TIMEOUT)
            sock.connect((address, RFCOMM_CHANNEL))
        except BaseException:
            sock.close()
            raise
        return sock

    async def write(self, data: bytes) -> None:
        """Send bytes."""

        def _write() -> None:
            self._sock.settimeout(WRITE_TIMEOUT)
            self._sock.sendall(data)

        try:
            await asyncio.to_thread(_write)
        except OSError as err:
            raise P21ConnectionError(f"Bluetooth Classic: {err}") from err

    async def read(self, timeout: float) -> bytes:
        """Return the bytes received next."""

        def _read() -> bytes | None:
            self._sock.settimeout(max(timeout, 0))
            try:
                return self._sock.recv(1024)
            except TimeoutError, BlockingIOError:
                return None

        try:
            data = await asyncio.to_thread(_read)
        except OSError as err:
            raise P21ConnectionError(f"Bluetooth Classic: {err}") from err
        if data == b"":
            raise P21ConnectionError("Bluetooth Classic: the printer disconnected")
        return data or b""

    async def close(self) -> None:
        """Close the socket."""
        self._sock.close()


def _has_local_adapter(hass: HomeAssistant) -> bool:
    return any(
        not isinstance(scanner, BaseHaRemoteScanner)
        for scanner in bluetooth.async_current_scanners(hass)
    )


def _is_seen_by_proxy(hass: HomeAssistant, address: str) -> bool:
    info = bluetooth.async_last_service_info(hass, address, connectable=True)
    return info is not None and isinstance(
        bluetooth.async_scanner_by_source(hass, info.source), BaseHaRemoteScanner
    )


async def async_connect(hass: HomeAssistant, address: str, connection: str) -> Transport:
    """Connect to the printer.

    In automatic mode a printer that is best received by a proxy is contacted
    over LE first, any other over Classic. The remaining way is the fallback.
    """
    if connection == CONNECTION_AUTO:
        order = [CONNECTION_BLE]
        if _has_local_adapter(hass):
            position = 1 if _is_seen_by_proxy(hass, address) else 0
            order.insert(position, CONNECTION_CLASSIC)
    else:
        order = [connection]

    errors: list[P21Error] = []
    for kind in order:
        try:
            if kind == CONNECTION_CLASSIC:
                return await ClassicTransport.connect(address)
            device = bluetooth.async_ble_device_from_address(hass, address, connectable=True)
            if device is None:
                raise NoRouteError(
                    "Bluetooth LE: not in range of an adapter or proxy that supports connections"
                )
            return await BleTransport.connect(device)
        except P21ConnectionError as err:
            _LOGGER.debug("Connecting to %s failed: %s", address, err)
            errors.append(err)

    message = "; ".join(map(str, errors))
    if all(isinstance(err, NoRouteError) for err in errors):
        raise NoRouteError(message)
    raise P21ConnectionError(message)
