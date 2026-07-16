import os
import tempfile
import speech_recognition as sr
from pydub import AudioSegment


SUPPORTED_FORMATS = {
    ".wav",
    ".mp3",
    ".ogg",
    ".opus",
    ".m4a",
    ".flac"
}


# -------------------------------------------------------
# Validate Audio
# -------------------------------------------------------

def validate_audio(audio_path):

    if not os.path.exists(audio_path):
        raise FileNotFoundError("Audio file not found.")

    ext = os.path.splitext(audio_path)[1].lower()

    if ext not in SUPPORTED_FORMATS:
        raise ValueError("Unsupported audio format.")


# -------------------------------------------------------
# Convert Audio to WAV
# -------------------------------------------------------

def convert_to_wav(audio_path):

    validate_audio(audio_path)

    if audio_path.lower().endswith(".wav"):
        return audio_path

    audio = AudioSegment.from_file(audio_path)

    fd, tmp_path = tempfile.mkstemp(suffix=".wav")

    os.close(fd)

    audio.export(
        tmp_path,
        format="wav"
    )

    return tmp_path


# -------------------------------------------------------
# Speech Recognition
# -------------------------------------------------------

def speech_to_text(
    audio_path,
    language="ur-PK"
):

    recognizer = sr.Recognizer()

    wav_path = None

    generated = False

    try:

        wav_path = convert_to_wav(audio_path)

        if wav_path != audio_path:
            generated = True

        with sr.AudioFile(wav_path) as source:

            recognizer.adjust_for_ambient_noise(
                source,
                duration=0.5
            )

            audio = recognizer.record(source)

        try:

            return recognizer.recognize_google(
                audio,
                language=language
            )

        except sr.UnknownValueError:

            if language != "en-US":

                return recognizer.recognize_google(
                    audio,
                    language="en-US"
                )

            return "[STT] Speech could not be understood."

    except sr.RequestError as e:

        return f"[STT] Google API Error: {e}"

    except Exception as e:

        return f"[STT] {e}"

    finally:

        if generated and wav_path:

            if os.path.exists(wav_path):

                os.remove(wav_path)