# voice/tts.py
import os
import time
import tempfile
import threading
import pygame
from elevenlabs.client import ElevenLabs
from elevenlabs import VoiceSettings
from dotenv import load_dotenv

load_dotenv()

client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))

# Voice ID — "Adam" is a clean, natural male voice (free tier)
VOICE_ID = "pNInz6obpgDQGcFmaJgB"

# Global flag — set while TTS is playing so the listen loop can wait
tts_playing = threading.Event()


def speak(text: str):
    """Convert text to speech and play it. Blocks until playback finishes."""
    print(f"🔊 Speaking: {text[:60]}...")

    # Signal that TTS is active BEFORE any audio starts
    tts_playing.set()

    try:
        # Generate audio from ElevenLabs
        audio = client.text_to_speech.convert(
            voice_id=VOICE_ID,
            text=text,
            model_id="eleven_turbo_v2",
            voice_settings=VoiceSettings(
                stability=0.5,
                similarity_boost=0.75,
                style=0.3,
                use_speaker_boost=True
            )
        )

        # Write all chunks to a temp file
        tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
        for chunk in audio:
            if chunk:  # ElevenLabs can yield empty chunks
                tmp.write(chunk)
        tmp.close()

        # Play via pygame and block until done
        pygame.mixer.init()
        pygame.mixer.music.load(tmp.name)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)

        pygame.mixer.quit()
        os.unlink(tmp.name)

    finally:
        # Always clear the flag — even if something throws
        # Small cooldown so speaker reverb doesn't get picked up as speech
        time.sleep(0.4)
        tts_playing.clear()


def generate_audio(text: str, output_path: str):
    """Generate TTS and save to file (for server use)."""
    audio = client.text_to_speech.convert(
        voice_id=VOICE_ID,
        text=text,
        model_id="eleven_turbo_v2",
        voice_settings=VoiceSettings(stability=0.5, similarity_boost=0.75)
    )
    with open(output_path, "wb") as f:
        for chunk in audio:
            if chunk:
                f.write(chunk)


if __name__ == "__main__":
    print("=== ElevenLabs TTS Test ===\n")
    speak("The Force is an energy field created by all living things. It surrounds us, penetrates us, and binds the galaxy together.")