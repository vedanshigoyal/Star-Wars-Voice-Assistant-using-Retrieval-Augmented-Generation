# voice/stt.py
import os
import pyaudio
import wave
import tempfile
from deepgram import DeepgramClient, PrerecordedOptions
from dotenv import load_dotenv

load_dotenv()

DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")

# Audio recording settings
CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000


def record_audio(duration: int = 5) -> str:
    """Record audio from mic for given seconds, save to temp file, return path."""
    p = pyaudio.PyAudio()

    print(f"🎙 Listening for {duration} seconds... Speak now!")

    stream = p.open(
        format=FORMAT,
        channels=CHANNELS,
        rate=RATE,
        input=True,
        frames_per_buffer=CHUNK
    )

    frames = []
    for _ in range(0, int(RATE / CHUNK * duration)):
        data = stream.read(CHUNK, exception_on_overflow=False)
        frames.append(data)

    stream.stop_stream()
    stream.close()
    p.terminate()

    print("✅ Recording done. Transcribing...")

    # Save to temp WAV file
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    wf = wave.open(tmp.name, 'wb')
    wf.setnchannels(CHANNELS)
    wf.setsampwidth(p.get_sample_size(FORMAT))
    wf.setframerate(RATE)
    wf.writeframes(b''.join(frames))
    wf.close()

    return tmp.name


def transcribe(audio_path: str) -> str:
    """Send audio file to Deepgram and return transcribed text."""
    client = DeepgramClient(DEEPGRAM_API_KEY)

    with open(audio_path, "rb") as audio_file:
        buffer_data = audio_file.read()

    options = PrerecordedOptions(
        model="nova-2",
        language="en",
        smart_format=True,
        punctuate=True,
    )

    response = client.listen.rest.v("1").transcribe_file(
        {"buffer": buffer_data, "mimetype": "audio/wav"},
        options
    )

    transcript = response.results.channels[0].alternatives[0].transcript
    return transcript.strip()


def listen(duration: int = 5) -> str:
    """Full pipeline: record mic → transcribe → return text."""
    audio_path = record_audio(duration)
    transcript = transcribe(audio_path)

    # Clean up temp file
    os.unlink(audio_path)

    return transcript


if __name__ == "__main__":
    print("=== Deepgram STT Test ===")
    print("Say something about Star Wars...\n")
    text = listen(duration=5)
    print(f"\n📝 Transcribed: '{text}'")