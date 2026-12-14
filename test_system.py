import laptop.voice_command as voice_command
import numpy as np
import librosa

# import robot.block_detector as block_detector


def test_voice_command():
    blue_audio, _ = librosa.load("testing_data/audio/blue_block.m4a")
    red_audio, _ = librosa.load("testing_data/audio/red_block.m4a")
    green_audio, _ = librosa.load("testing_data/audio/green_block.m4a")

    blue_audio = blue_audio.astype(np.float32)
    red_audio = red_audio.astype(np.float32)
    green_audio = green_audio.astype(np.float32)

    assert "blue" == voice_command.transcibe_audio(blue_audio)
    assert "red" == voice_command.transcibe_audio(red_audio)
    assert "green" == voice_command.transcibe_audio(green_audio)


def test_detect_block():
    pass


def test_homography():
    pass
