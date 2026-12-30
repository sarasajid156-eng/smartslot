"""
voice.py - turns a recording into text for the assistant.
"""
import re

import speech_recognition as sr

NUMBERS = {"one": "1", "won": "1", "two": "2", "to": "2", "too": "2"}


def fix_buildings(text):
    """Speech often writes A1 as 'a 1' or 'a one'. The assistant needs 'a1'."""
    text = re.sub(r"\b([abc])[\s-]*([12])\b", r"\1\2", text, flags=re.IGNORECASE)
    return re.sub(r"\b([bc])[\s-]+(one|won|two|to|too)\b",  # not 'a': "a one hour break"
                  lambda m: m[1] + NUMBERS[m[2].lower()], text, flags=re.IGNORECASE)


def listen(recording):
    """Returns (text, problem). One of the two is always None."""
    recognizer = sr.Recognizer()
    recognizer.operation_timeout = 15
    try:
        with sr.AudioFile(recording) as source:
            audio = recognizer.record(source)
        text = recognizer.recognize_google(audio, language="en-US")
    except sr.UnknownValueError:
        return None, "I could not understand that. Please speak clearly and try again."
    except (sr.RequestError, TimeoutError):
        return None, "The speech service did not answer. Check the internet, or type your question."
    except ValueError:
        return None, "That recording could not be read. Please record again."
    return fix_buildings(text), None
