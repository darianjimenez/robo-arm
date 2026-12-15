import robot.block_detector as block_detector
import laptop.voice_command as voice_command
import robot.table_map as table_map
import numpy as np
import librosa
import cv2


def test_voice_command():
    blue_audio, _ = librosa.load("testing_data/audio/blue_block.m4a")
    red_audio, _ = librosa.load("testing_data/audio/red_block.m4a")
    green_audio, _ = librosa.load("testing_data/audio/green_block.m4a")
    no_block, _ = librosa.load("testing_data/audio/no_block.m4a")

    blue_audio = blue_audio.astype(np.float32)
    red_audio = red_audio.astype(np.float32)
    green_audio = green_audio.astype(np.float32)
    no_block = no_block.astype(np.float32)

    assert voice_command.transcibe_audio(blue_audio) == "blue"
    assert voice_command.transcibe_audio(red_audio) == "red"
    assert voice_command.transcibe_audio(green_audio) == "green"
    assert voice_command.transcibe_audio(no_block) is None


def test_no_colors():
    frame = np.zeros((480, 640, 3), dtype=np.uint8)

    assert block_detector.find_coordinates("blue", frame) is None


def test_find_center():
    frame = cv2.imread("testing_data/images/blocks_test.jpeg")

    # get centers for red, green, and blue block
    red_x, red_y = block_detector.find_coordinates("red", frame)
    green_x, green_y = block_detector.find_coordinates("green", frame)
    blue_x, blue_y = block_detector.find_coordinates("blue", frame)


def test_homography():
    pass
