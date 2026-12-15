import whisper
import sounddevice as sd

model = whisper.load_model("tiny.en")


def transcibe_audio(audio):
    """Take audio input, transcribes audio, searches for specified color"""
    # Speech to Text
    recording = model.transcribe(audio.flatten(), fp16=False)
    text = recording["text"].lower()
    print("Detected: ", text)

    for color in ["red", "green", "blue"]:
        if color in text:
            print("The robot will pick up: ", color)
            return color

    return None


def listen_for_color():
    """
    Takes in and transcribes voice commands
    For a given sentence, outputs the color of the block that should be picked up
    """
    # Record
    audio = sd.rec(3 * 16000, samplerate=16000, channels=1)
    sd.wait()

    return transcibe_audio(audio)
