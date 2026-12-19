# app.py
import os
import sys
from dotenv import load_dotenv
from rag.generator import answer
from voice.stt import listen
from voice.tts import speak, tts_playing
from config import TOPIC_NAME, GREETING, GOODBYE

load_dotenv()

WAKE_MESSAGE = f"""
╔══════════════════════════════════════════╗
║       Voice Assistant — {TOPIC_NAME:<15}  ║
║                                          ║
║  Ask me anything about {TOPIC_NAME + '!':<17} ║
║  Say 'exit' or 'quit' to stop.          ║
║  Say 'reset' to clear conversation.     ║
╚══════════════════════════════════════════╝
"""


def run():
    print(WAKE_MESSAGE)
    speak(GREETING)

    chat_history = []

    while True:
        print("\n" + "─" * 45)

        try:
            if tts_playing.is_set():
                print("⏳ Waiting for response to finish...")
                tts_playing.wait()

            user_text = listen()

            if not user_text:
                print("⚠ Didn't catch that. Please try again.")
                speak("I didn't catch that. Could you please repeat?")
                continue

            print(f"\n🧑 You: {user_text}")

            lower = user_text.lower().strip()

            if any(word in lower for word in ["exit", "quit", "goodbye", "bye"]):
                speak(GOODBYE)
                print("👋 Goodbye!")
                break

            if "reset" in lower:
                chat_history = []
                speak(f"Conversation reset. What would you like to know about {TOPIC_NAME}?")
                print("🔄 Conversation history cleared.")
                continue

            print("🤔 Thinking...")
            reply, chat_history = answer(user_text, chat_history)
            print(f"\n🤖 Assistant: {reply}")

            speak(reply)

        except KeyboardInterrupt:
            print(f"\n\n👋 Interrupted. {GOODBYE}")
            speak(GOODBYE)
            sys.exit(0)

        except Exception as e:
            print(f"⚠ Error: {e}")
            speak("Sorry, something went wrong. Please try again.")
            continue


if __name__ == "__main__":
    run()
