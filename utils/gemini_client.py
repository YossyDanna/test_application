import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

_client = None


def get_client():
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY が設定されていません。"
                "プロジェクト直下の .env ファイルに API キーを設定してください。"
            )
        _client = genai.Client(api_key=api_key)
    return _client


def _build_config(system_instruction, temperature):
    return types.GenerateContentConfig(
        temperature=temperature,
        system_instruction=system_instruction,
    )


def generate(prompt, model="gemini-2.5-flash", system_instruction=None, temperature=0.7):
    client = get_client()
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=_build_config(system_instruction, temperature),
    )
    return response.text


def generate_stream(prompt, model="gemini-2.5-flash", system_instruction=None, temperature=0.7):
    client = get_client()
    stream = client.models.generate_content_stream(
        model=model,
        contents=prompt,
        config=_build_config(system_instruction, temperature),
    )
    for chunk in stream:
        if chunk.text:
            yield chunk.text
