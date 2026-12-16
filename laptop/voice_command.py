import whisper
import sounddevice as sd

model = whisper.load_model("tiny.en")


def transcibe_audio(audio):
    """Take audio input, transcribes audio, searches for specified color"""
    # Speech to Text
    recording = model.transcribe(audio.flatten(), fp16=False)

    text = recording["text"].lower()
    print("Detected: ", text)

    # Option to have wake word
    # if "charlie" not in text:
    #     return None, None

    # Find requested position
    position = "closest"

    if "far" in text or "farthest" in text or "furthest" in text:
        position = "farthest"
    elif "near" in text or "closer" in text or "closest" in text:
        position = "closest"
    elif "left" in text:
        position = "left"
    elif "right" in text:
        position = "right"

    for color in ["red", "green", "blue"]:
        if color in text:
            print("The robot will pick up: ", color, position)
            return color, position

    return None, None


def listen_for_command():
    """
    Takes in and transcribes voice commands
    For a given sentence, outputs the color of the block that should be picked up

    Arguments:
        None

    Returns:
        transcribe_audio(audio): string of transcribed user command
    """
    # Record
    audio = sd.rec(4 * 16000, samplerate=16000, channels=1)
    sd.wait()

    return transcibe_audio(audio)
