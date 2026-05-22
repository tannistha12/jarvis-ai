import speech_recognition as sr
import ollama
import time
import os
import asyncio
import edge_tts
import pygame
from ddgs import DDGS

recognizer = sr.Recognizer()
pygame.mixer.init()

def speak(text):
    text = text.replace("*", "").replace("\n", " ")
    print(f"Jarvis: {text}")

    async def _generate():
        communicate = edge_tts.Communicate(text, voice="en-GB-RyanNeural")
        await communicate.save("jarvis_response.mp3")

    try:
        asyncio.run(_generate())

        pygame.mixer.music.load("jarvis_response.mp3")
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            time.sleep(0.1)

        pygame.mixer.music.unload()
        os.remove("jarvis_response.mp3")

    except Exception as e:
        print(f"[TTS Error]: {e}")

def listen():
    with sr.Microphone() as source:
        print("Waiting for wake word...")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
    try:
        command = recognizer.recognize_google(audio)
        print(f"You: {command}")
        return command.lower()
    except:
        return ""

def search_web(query):
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
            if results:
                summary = " ".join([r['body'] for r in results])
                return summary
    except Exception as e:
        print(f"[Search Error]: {e}")
    return None

speak("Jarvis online. How can I assist you?")

while True:
    try:
        wake_command = listen()
    except:
        continue

    if "jarvis" in wake_command:
        speak("Yes?")
        time.sleep(0.3)

        try:
            with sr.Microphone() as source:
                print("Listening for command...")
                recognizer.adjust_for_ambient_noise(source, duration=1)
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)

            user_command = recognizer.recognize_google(audio)
            print(f"You: {user_command}")

            if "shutdown" in user_command or "exit" in user_command:
                speak("Shutting down. Goodbye.")
                break

            # Check if question needs real time info
            search_keywords = [
                "today", "now", "current", "latest", "news",
                "weather", "price", "score", "who is", "what is",
                "when is", "how much", "stock", "update", "recently"
            ]
            needs_search = any(word in user_command.lower() for word in search_keywords)

            if needs_search:
                print("[Searching web...]")
                search_result = search_web(user_command)
            else:
                search_result = None

            # Build messages
            messages = [
                {
                    'role': 'system',
                    'content': (
                        "You are JARVIS, an intelligent AI assistant created by Tony Stark. "
                        "Reply in short, confident, conversational sentences. "
                        "Be helpful, witty, and precise. "
                        "If real time data is provided to you, use it to answer accurately."
                    )
                }
            ]

            if search_result:
                messages.append({
                    'role': 'system',
                    'content': f"Here is real time information from the web to help answer the user: {search_result}"
                })

            messages.append({
                'role': 'user',
                'content': user_command
            })

            print("[Thinking...]")
            response = ollama.chat(model='llama3', messages=messages)
            reply = response['message']['content']

            speak(reply)
            time.sleep(0.3)

        except Exception as e:
            print(f"[Error]: {e}")
            speak("I didn't catch that. Could you repeat?")