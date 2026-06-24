## Voice layer ##

import sounddevice as sd
from scipy.io.wavfile import write


def record_audio(filename="input.wav", duration=7, samplerate=16000):
    """
    Records audio from microphone and saves it as a WAV file. 
    """

    print("\n Speak now...")

    recording = sd.rec(
        int(duration * samplerate),
        samplerate=samplerate,
        channels=1,
        dtype="int16"
    )

    sd.wait()

    write(filename, samplerate, recording)

    print(f"Audio saved as {filename}")

    return filename
