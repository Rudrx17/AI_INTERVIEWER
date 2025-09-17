import whisper

def speech_to_text(audio_file):
    # This is where the speech-to-text logic will go
    model = whisper.load_model("base")
    result = model.transcribe(audio_file)
    return result["text"]
