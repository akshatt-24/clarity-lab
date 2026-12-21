from backend.app.services.llm_service import pick_groq_model


def test_picks_a_chat_model_not_audio_or_guard():
    ids = ["whisper-large-v3", "llama-guard-4-12b", "playai-tts", "llama-3.1-8b-instant", "llama-3.3-70b-versatile"]
    assert pick_groq_model(ids) == "llama-3.3-70b-versatile"
    assert pick_groq_model(["whisper-large-v3", "meta-llama/llama-4-scout-17b"]) == "meta-llama/llama-4-scout-17b"
    assert pick_groq_model(["whisper-large-v3"]) is None
