# app.py
import os
import sys
from dotenv import load_dotenv
from rag.generator import answer
from voice.stt import listen
from voice.tts import speak, tts_playing

load_dotenv()

WAKE_MESSAGE = """
╔══════════════════════════════════════════╗
║     🌌 Star Wars Voice Assistant 🌌      ║
║                                          ║
║  Ask me anything about Star Wars!        ║
║  Say 'exit' or 'quit' to stop.          ║
║  Say 'reset' to clear conversation.     ║
╚══════════════════════════════════════════╝
"""


def run():
    print(WAKE_MESSAGE)
    speak("Hello! I am your Star Wars assistant. Ask me anything about the galaxy far far away.")

    chat_history = []

    while True:
        print("\n" + "─" * 45)

        try:
            # Wait for any ongoing TTS playback to finish before listening
            if tts_playing.is_set():
                print("⏳ Waiting for response to finish...")
                tts_playing.wait()

            # Step 1: Listen
            user_text = listen()

            if not user_text:
                print("⚠ Didn't catch that. Please try again.")
                speak("I didn't catch that. Could you please repeat?")
                continue

            print(f"\n🧑 You: {user_text}")

            # Step 2: Check for exit/reset commands
            lower = user_text.lower().strip()

            if any(word in lower for word in ["exit", "quit", "goodbye", "bye"]):
                speak("Goodbye! May the Force be with you!")
                print("👋 Goodbye!")
                break

            if "reset" in lower:
                chat_history = []
                speak("Conversation reset. What would you like to know about Star Wars?")
                print("🔄 Conversation history cleared.")
                continue

            # Step 3: Get RAG answer
            print("🤔 Thinking...")
            reply, chat_history = answer(user_text, chat_history)
            print(f"\n🤖 Assistant: {reply}")

            # Step 4: Speak the answer
            speak(reply)

        except KeyboardInterrupt:
            print("\n\n👋 Interrupted. May the Force be with you!")
            speak("May the Force be with you!")
            sys.exit(0)

        except Exception as e:
            print(f"⚠ Error: {e}")
            speak("Sorry, something went wrong. Please try again.")
            continue


if __name__ == "__main__":
    run()