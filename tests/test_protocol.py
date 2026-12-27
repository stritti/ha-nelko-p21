"""Protocol tests with bytes from the recorded session."""

import pytest

from custom_components.nelko_p21.protocol import (
    Label,
    Status,
    build_job,
    parse_battery,
    parse_config,
    parse_roll,
)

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
