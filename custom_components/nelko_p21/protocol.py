"""Command protocol of the Nelko P21/P22, independent of Home Assistant.

Derived from https://github.com/merlinschumacher/nelko-p21-print (p21_print.py
and README.md), AGPL-3.0. Changed in December 2026: asynchronous, transport
independent, CRC-checked, and it waits for the end of a print job.
"""

from abc import ABC, abstractmethod
import asyncio
from collections.abc import Callable
from dataclasses import dataclass
from enum import IntEnum
import logging
import time

_LOGGER = logging.getLogger(__name__)

HEAD_WIDTH_MM = 12
DEFAULT_DPI = 203
DEFAULT_GAP_MM = 5
REPLY_TIMEOUT = 3.0
LABEL_BLOCK_LENGTH = 16

# Index is the raw value of the TIMER command, value is the delay in minutes.
TIMER_MINUTES = (0, 15, 30, 60)


class Status(IntEnum):
    """Printer status byte."""

    READY = 0x00
    LID_OPEN = 0x01
    FEEDING = 0x02
    PAPER_ERROR = 0x03
    NO_PAPER = 0x04
    PAUSED = 0x10
    BUSY = 0x20
    OUT_OF_PAPER = 0x24
    LOW_BATTERY = 0x30
    OVERHEATED = 0x80
    NO_POWER = 0x90
    UNKNOWN = 0xFF

    @classmethod
    def _missing_(cls, value: object) -> Status:
        return cls.UNKNOWN


WORKING = (Status.BUSY, Status.FEEDING)

COLORS = {2: "transparent", 3: "white", 4: "pink", 5: "blue", 6: "yellow"}
PAPER_TYPES = {0: "continuous", 1: "gapped", 2: "black_mark"}


class P21Error(Exception):
    """Communication with the printer failed."""


class P21ConnectionError(P21Error):
    """No connection to the printer could be made, so nothing was sent."""


class P21StatusError(P21Error):
    """The printer reports a state in which it cannot print."""

    def __init__(self, status: Status) -> None:
        """Keep the reported status."""
        super().__init__(f"printer reports {status.name.lower()}")
        self.status = status


@dataclass(frozen=True)
class Config:
    """Decoded reply to CONFIG?."""

    dpi: int
    hardware_version: str
    firmware_version: str
    timer: int
    beep: bool


@dataclass(frozen=True)
class Battery:
    """Decoded reply to BATTERY?."""

    percent: int
    charging: bool


@dataclass(frozen=True)
class Label:
    """Size of a label in millimetres."""

    width_mm: int
    length_mm: int
    gap_mm: int = DEFAULT_GAP_MM

    def dots(self, dpi: int) -> tuple[int, int]:
        """Return the printable width and length in dots."""
        width = round(min(self.width_mm, HEAD_WIDTH_MM) / 25.4 * dpi / 8) * 8
        return width, round(self.length_mm / 25.4 * dpi)


@dataclass(frozen=True)
class Roll:
    """Decoded label block: printer status and the tag of the loaded roll."""

    status: Status
    label: Label | None
    color: str | None
    paper_type: str | None
    paper_code: str | None


@dataclass(frozen=True)
class PrinterState:
    """Everything that can be read from the printer."""

    config: Config
    battery: Battery
    roll: Roll


def crc16(data: bytes) -> bytes:
    """Return the big-endian CRC16/MODBUS of the data."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc.to_bytes(2, "big")


def _find_payload(buffer: bytes, prefix: bytes, lengths: tuple[int, ...]) -> bytes | None:
    """Return the payload of a text reply once it is complete.

    The payload is binary and may contain CR or LF, so the end is located by
    length and not by searching for the first line break.
    """
    if (start := buffer.find(prefix)) < 0:
        return None
    start += len(prefix)
    for length in lengths:
        if buffer[start + length : start + length + 2] == b"\r\n":
            return buffer[start : start + length]
    return None


def parse_config(buffer: bytes) -> Config | None:
    """Decode the reply to CONFIG?, or return None while it is incomplete."""
    if (data := _find_payload(buffer, b"CONFIG ", (10, 20))) is None:
        return None
    return Config(
        dpi=int.from_bytes(data[:2], "big") or DEFAULT_DPI,
        hardware_version=".".join(map(str, data[2:5])),
        firmware_version=".".join(map(str, data[5:8])),
        timer=data[8],
        beep=bool(data[9]),
    )


def parse_battery(buffer: bytes) -> Battery | None:
    """Decode the reply to BATTERY?, or return None while it is incomplete."""
    if (data := _find_payload(buffer, b"BATTERY ", (2,))) is None:
        return None
    return Battery(percent=(data[0] >> 4) * 10 + (data[0] & 0x0F), charging=bool(data[1]))


def parse_roll(buffer: bytes) -> Roll | None:
    """Decode the newest valid label block in the buffer, if there is one."""
    for start in range(len(buffer) - LABEL_BLOCK_LENGTH, -1, -1):
        block = buffer[start : start + LABEL_BLOCK_LENGTH]
        if crc16(block[:14]) == block[14:]:
            break
    else:
        return None

    status = Status(block[0])
    tag = block[2:14]
    if not any(tag):
        return Roll(status, None, None, None, None)
    tag_format = block[3] >> 4
    paper_type = block[7] & 0x0F if tag_format >= 2 else block[7]
    gap = block[8] if tag_format >= 2 and block[8] else DEFAULT_GAP_MM
    return Roll(
        status=status,
        label=Label(block[13], block[11], gap) if block[13] and block[11] else None,
        color=COLORS.get(block[4]),
        paper_type=PAPER_TYPES.get(paper_type),
        paper_code=tag.hex().upper(),
    )


def build_job(label: Label, dpi: int, bitmap: bytes, density: int, copies: int) -> bytes:
    """Build the byte sequence that prints a bitmap."""
    width, height = label.dots(dpi)
    if len(bitmap) != width // 8 * height:
        raise ValueError("bitmap does not match the label size")
    header = (
        f"\r\nSIZE {label.width_mm} mm,{label.length_mm} mm\r\n"
        f"GAP {label.gap_mm} mm,0 mm\r\n"
        "DIRECTION 1,1\r\n"
        f"DENSITY {density}\r\n"
        "CLS\r\n"
        f"BITMAP 0,0,{width // 8},{height},1,"
    )
    return header.encode() + bitmap + f"\r\nPRINT {copies}\r\n".encode()


class Transport(ABC):
    """An open connection to the printer."""

    @abstractmethod
    async def write(self, data: bytes) -> None:
        """Send bytes."""

    @abstractmethod
    async def read(self, timeout: float) -> bytes:
        """Return the bytes received next, or nothing after the timeout."""

    @abstractmethod
    async def close(self) -> None:
        """Close the connection."""


class P21Client:
    """Talk to the printer over an open transport, one command at a time."""

    def __init__(self, transport: Transport) -> None:
        """Use an open transport."""
        self._transport = transport

    async def _query[T](self, command: bytes, parse: Callable[[bytes], T | None]) -> T:
        while await self._transport.read(0):
            pass  # drop late replies to earlier commands
        await self._transport.write(command)
        buffer = b""
        deadline = time.monotonic() + REPLY_TIMEOUT
        while (remaining := deadline - time.monotonic()) > 0:
            buffer += await self._transport.read(remaining)
            if (result := parse(buffer)) is not None:
                return result
        raise P21Error(f"no valid reply to {command!r}, received {buffer.hex() or 'nothing'}")

    async def get_roll(self) -> Roll:
        """Read printer status and loaded roll."""
        return await self._query(b"\x1b!o\r\n", parse_roll)

    async def get_config(self) -> Config:
        """Read versions and settings."""
        return await self._query(b"CONFIG?\r\n", parse_config)

    async def get_battery(self) -> Battery:
        """Read the battery level."""
        return await self._query(b"BATTERY?\r\n", parse_battery)

    async def get_state(self) -> PrinterState:
        """Read everything."""
        roll = await self.get_roll()
        return PrinterState(
            config=await self.get_config(), battery=await self.get_battery(), roll=roll
        )

    async def set_beep(self, enabled: bool) -> None:
        """Turn the beep on or off."""
        await self._transport.write(b"BEEP " + bytes([enabled]) + b"\r\n")

    async def set_timer(self, value: int) -> None:
        """Set the auto power-off to an index of TIMER_MINUTES."""
        await self._transport.write(b"TIMER " + bytes([value]) + b"\r\n")

    async def self_test(self) -> None:
        """Print the built-in test page."""
        await self._transport.write(b"SELFTEST\r\n")
        await self.wait_until_done(1)

    async def print_bitmap(
        self, label: Label, dpi: int, bitmap: bytes, density: int, copies: int
    ) -> None:
        """Print a bitmap and wait until the printer is done."""
        await self._transport.write(build_job(label, dpi, bitmap, density, copies))
        await self.wait_until_done(copies)

    async def wait_until_done(self, copies: int) -> None:
        """Keep the connection open until the printer is ready again.

        The job itself is not acknowledged. Silence therefore is not an error,
        but a reported fault such as an empty roll is.
        """
        deadline = time.monotonic() + 10 + 5 * copies
        await asyncio.sleep(1)
        while time.monotonic() < deadline:
            try:
                roll = await self.get_roll()
            except P21ConnectionError:
                raise
            except P21Error:
                continue
            if roll.status is Status.READY:
                return
            if roll.status not in WORKING:
                raise P21StatusError(roll.status)
            await asyncio.sleep(0.5)
        _LOGGER.warning("The printer did not confirm the end of the print job")
