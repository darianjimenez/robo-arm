# Listen for a spoken command and return the requested block color.

import whisper
import sounddevice as sd

class VoiceCommandListener:
    """Listen for spoken color commands using a reusable Whisper model."""
    def __init__(self):
        self.model = whisper.load_model("tiny")

    def listen_for_color(self):
        """Record and transcribe three seconds of microphone audio.
        Return the first matching color in the order red, green, blue,
        or None if the transcript contains no supported color.
        """
        # Record
        audio = sd.rec(3 * 16000, samplerate=16000, channels=1)
        sd.wait()
        # Speech to Text
        recording = self.model.transcribe(audio.flatten())
        text = recording["text"].lower()
        # Choose a color to output based on what color shows up in the transcript
        for color in ["red", "green", "blue"]:
            if color in text:
                return color
        return None

if __name__ == "__main__":
    listener = VoiceCommandListener()
    print("Say a color.")
    color = listener.listen_for_color()
    print("Selected color:", color)
    
