"""The two things we ask ElevenLabs for: a spoken line with the time of every letter, and a sound effect.

The key is yours: put ELEVENLABS_API_KEY=... in a file called .env in this folder (it is never committed)."""

import base64
import json
import os
import urllib.error
import urllib.request

from engine.project import ROOT

URL = "https://api.elevenlabs.io/v1/"


def key():
    if os.environ.get("ELEVENLABS_API_KEY"):
        return os.environ["ELEVENLABS_API_KEY"]
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            name, _, value = line.partition("=")
            if name.strip().removeprefix("export ") == "ELEVENLABS_API_KEY":
                return value.strip().strip("\"'")
    return None


def _ask(path, body):
    request = urllib.request.Request(
        URL + path, json.dumps(body).encode(), {"xi-api-key": key(), "Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(request, timeout=180) as answer:
            return answer.read()
    except urllib.error.HTTPError as e:
        raise SystemExit(f"ElevenLabs said no ({e.code}): {e.read().decode(errors='replace')[:400]}") from None


def speak(text, voice):
    """voice: a [voices.X] table of film.toml. Returns (mp3, letters, start times, end times)."""
    body = {
        "text": text,
        "model_id": voice.get("model", "eleven_v4"),
        "voice_settings": {"stability": voice.get("stability", 0.5), "similarity_boost": voice.get("similarity", 0.75)},
    }
    if "seed" in voice:
        body["seed"] = voice["seed"]
    answer = json.loads(_ask(f"text-to-speech/{voice['id']}/with-timestamps?output_format=mp3_44100_128", body))
    a = answer["alignment"]
    return (
        base64.b64decode(answer["audio_base64"]),
        a["characters"],
        a["character_start_times_seconds"],
        a["character_end_times_seconds"],
    )


def effect(text, seconds):
    """A sound effect as mp3."""
    return _ask("sound-generation", {"text": text, "duration_seconds": seconds, "prompt_influence": 0.45})
