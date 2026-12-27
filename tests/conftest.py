"""Fixtures with a simulated printer."""

import re
from unittest.mock import patch

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.nelko_p21.const import DOMAIN
from custom_components.nelko_p21.protocol import Transport, crc16

ADDRESS = "AA:BB:CC:DD:EE:FF"
ROLL = bytes.fromhex("0c011203000301121215280f0e")
JOB = re.compile(
    rb"\r\nSIZE (\d+) mm,(\d+) mm\r\nGAP (\d+) mm,0 mm\r\nDIRECTION 1,1\r\nDENSITY (\d+)\r\n"
    rb"CLS\r\nBITMAP 0,0,(\d+),(\d+),1,(.*)\r\nPRINT (\d+)\r\n",
    re.DOTALL,
)


class FakePrinter(Transport):
    """Answer like the printer in the recorded Bluetooth session."""

    def __init__(self) -> None:
        self.status = 0
        self.status_after_job: list[int] = []
        self.roll = ROLL
        self.timer = 1
        self.beep = 1
        self.jobs: list[tuple] = []
        self.closed = 0
        self._out: list[bytes] = []

    def _reply(self, data: bytes) -> None:
        self._out += [data[i : i + 20] for i in range(0, len(data), 20)]

    async def write(self, data: bytes) -> None:
        if data == b"\x1b!o\r\n":
            status = self.status
            if self.jobs and self.status_after_job:
                status = self.status_after_job.pop(0)
            block = bytes([status]) + self.roll
            self._reply(block + crc16(block))
        elif data == b"CONFIG?\r\n":
            settings = bytes([self.timer, self.beep])
            self._reply(b"CONFIG " + bytes.fromhex("00cb000003040204") + settings + b"\r\n")
        elif data == b"BATTERY?\r\n":
            self._reply(b"BATTERY \x87\x00\r\n")
        elif data.startswith(b"BEEP "):
            self.beep = data[5]
        elif data.startswith(b"TIMER "):
            self.timer = data[6]
        elif match := JOB.fullmatch(data):
            self.jobs.append(match.groups())
        elif data == b"SELFTEST\r\n":
            self.jobs.append(("selftest",))
        else:
            raise AssertionError(data)

    async def read(self, timeout: float) -> bytes:
        return self._out.pop(0) if self._out else b""

    async def close(self) -> None:
        self.closed += 1


@pytest.fixture(autouse=True)
def _environment(enable_custom_integrations, enable_bluetooth):
    with patch("custom_components.nelko_p21.protocol.asyncio.sleep"):
        yield


@pytest.fixture
def printer():
    fake = FakePrinter()

    async def connect(*args):
        return fake

    with (
        patch("custom_components.nelko_p21.coordinator.async_connect", connect),
        patch("custom_components.nelko_p21.config_flow.async_connect", connect),
    ):
        yield fake


@pytest.fixture
async def entry(hass, printer):
    config_entry = MockConfigEntry(
        domain=DOMAIN, title="Nelko P21", unique_id=ADDRESS, data={"address": ADDRESS}
    )
    config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    return config_entry
