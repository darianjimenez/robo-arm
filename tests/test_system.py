import robot.block_detector as block_detector
import laptop.voice_command as voice_command
import robot.table_map as table_map
import numpy as np
import librosa
import cv2
import pytest

EXPECTED = {
    "red": (400, 300),
    "green": (260, 320),
    "blue": (390, 400),
}

AUDIO_FILES = {
    "blue": "testing_data/audio/blue_block.m4a",
    "red": "testing_data/audio/red_block.m4a",
    "green": "testing_data/audio/green_block.m4a",
    None: "testing_data/audio/no_block.m4a",
}


@pytest.mark.parametrize("color", ["red", "green", "blue", None])
def test_voice_command(color):
    audio, _ = librosa.load(AUDIO_FILES[color], sr=16000)

    audio = audio.astype(np.float32)

    assert voice_command.transcibe_audio(audio) == color


def test_no_colors():
    frame = np.zeros((480, 640, 3), dtype=np.uint8)

    assert block_detector.find_coordinates("blue", frame) is None


@pytest.mark.parametrize("color", ["red", "green", "blue"])
def test_find_center(color):
    frame = cv2.imread("testing_data/images/blocks_test.jpeg")

    # get centers for red, green, and blue block
    cx, cy = block_detector.find_coordinates(color, frame)

    exp_x, exp_y = EXPECTED[color]
    assert cx == pytest.approx(exp_x, abs=15)
    assert cy == pytest.approx(exp_y, abs=15)


@pytest.mark.parametrize(
    "pixel, expected", list(zip(table_map.PIXELS, table_map.TABLE))
)
def test_homography_calibration_points(pixel, expected):
    H = table_map.load_homography()

    forward, side = table_map.pixel_to_table(H, pixel)

    # within 1.5 cm of the measured position
    assert forward == pytest.approx(float(expected[0]), abs=1.5)
    assert side == pytest.approx(float(expected[1]), abs=1.5)
