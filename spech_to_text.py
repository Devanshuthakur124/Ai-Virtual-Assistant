import speech_recognition as sr
import speak


def spech_to_text():
    """Listen from the default microphone and return recognized text, or None on error."""
    r = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            audio = r.listen(source)
    except OSError:
        speak.speak("No microphone detected")
        return None

    try:
        voice_data = r.recognize_google(audio)
        return voice_data
    except sr.UnknownValueError:
        speak.speak("sorry")
    except sr.RequestError:
        speak.speak('No internet connect please turn on you internet')
    return None



