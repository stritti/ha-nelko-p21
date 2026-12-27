"""Protocol tests with bytes from the recorded session."""

from unittest.mock import patch

import pytest

from custom_components.nelko_p21 import protocol
from custom_components.nelko_p21.protocol import (
    Label,
    P21Client,
    P21ConnectionError,
    P21Error,
    Status,
    build_job,
    parse_battery,
    parse_config,
    parse_roll,
)

from .conftest import FakePrinter

BLOCK = bytes.fromhex("000c011203000301121215280f0eed03")


def test_roll():
    roll = parse_roll(BLOCK)
    assert roll.status is Status.READY
    assert roll.label == Label(14, 40, 5)
    assert (roll.color, roll.paper_type) == ("white", "gapped")
    assert roll.paper_code == "011203000301121215280F0E"


def test_roll_busy_and_leading_noise():
    block = bytes.fromhex("200c011203000301121215280f0e0d22")
    assert parse_roll(b"\r\n" + BLOCK + block).status is Status.BUSY


def test_roll_rejects_bad_checksum_and_short_data():
    assert parse_roll(BLOCK[:-1] + b"\x00") is None
    assert parse_roll(BLOCK[:10]) is None


def test_config():
    config = parse_config(bytes.fromhex("434f4e4649472000cb00000304020402010d0a"))
    assert (config.dpi, config.hardware_version, config.firmware_version) == (203, "0.0.3", "4.2.4")
    assert (config.timer, config.beep) == (2, True)


def test_config_with_line_break_bytes_in_payload():
    reply = b"CONFIG \x00\xcb\x00\x00\x03\x04\x0d\x0a\x01\x01\r\n"
    assert parse_config(reply[:-1]) is None
    assert parse_config(reply).firmware_version == "4.13.10"


def test_battery():
    assert parse_battery(b"BATTERY \x99\x00\r\n").percent == 99
    assert parse_battery(b"BATTERY \x0d\x0a") is None


def test_label_is_clipped_to_the_head():
    assert Label(14, 40).dots(203) == (96, 320)


def test_job_requires_matching_bitmap():
    with pytest.raises(ValueError):
        build_job(Label(14, 40), 203, b"\xff", 15, 1)


class SilentPrinter(FakePrinter):
    """Accept everything and never answer."""

    async def write(self, data):
        self.jobs.append(data)


@pytest.fixture
def clock():
    """Let every look at the clock take a second."""
    with patch.object(protocol.time, "monotonic", side_effect=range(10_000)):
        yield


async def test_missing_reply_is_an_error(clock):
    with pytest.raises(P21Error, match="received nothing"):
        await P21Client(SilentPrinter()).get_config()


async def test_silence_after_a_job_is_not_an_error(clock, caplog):
    await P21Client(SilentPrinter()).wait_until_done(1)
    assert "did not confirm" in caplog.text


async def test_lost_connection_after_a_job_is_an_error(clock):
    printer = SilentPrinter()
    with (
        patch.object(printer, "read", side_effect=P21ConnectionError("lost")),
        pytest.raises(P21ConnectionError),
    ):
        await P21Client(printer).wait_until_done(1)


async def test_late_replies_are_dropped():
    printer = FakePrinter()
    await printer.write(b"BATTERY?\r\n")
    assert (await P21Client(printer).get_config()).dpi == 203
