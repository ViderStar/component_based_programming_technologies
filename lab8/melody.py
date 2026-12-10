"""The music file for the Media Player component: a short melody synthesized with the `wave` module."""

from __future__ import annotations

import math
import struct
import wave
from pathlib import Path

from configs.cfg import ARTIFACTS_DIR

OUT_DIR = ARTIFACTS_DIR / "lab8"
MELODY_PATH = OUT_DIR / "melody.wav"
SAMPLE_RATE = 22050
# "Ode to Joy" (Beethoven), the first two bars of each phrase: (frequency Hz, beats)
NOTES = [
    (329.63, 1), (329.63, 1), (349.23, 1), (392.00, 1), (392.00, 1), (349.23, 1), (329.63, 1), (293.66, 1),
    (261.63, 1), (261.63, 1), (293.66, 1), (329.63, 1), (329.63, 1.5), (293.66, 0.5), (293.66, 2),
]
BEAT = 0.3  # seconds


def _tone(frequency: float, seconds: float) -> list[int]:
    """Sine + 2nd and 3rd harmonics with a short attack and a linear release (no clicks)."""
    count = int(SAMPLE_RATE * seconds)
    attack = int(0.01 * SAMPLE_RATE)
    release = int(0.08 * SAMPLE_RATE)
    samples = []
    for i in range(count):
        phase = 2 * math.pi * frequency * i / SAMPLE_RATE
        value = math.sin(phase) + 0.3 * math.sin(2 * phase) + 0.1 * math.sin(3 * phase)
        envelope = min(1.0, i / attack, (count - i) / release)
        samples.append(int(9000 * value * envelope))
    return samples


def write_melody(path: Path = MELODY_PATH) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        for frequency, beats in NOTES:
            samples = _tone(frequency, beats * BEAT * 0.95) + [0] * int(SAMPLE_RATE * beats * BEAT * 0.05)
            wav.writeframes(struct.pack(f"<{len(samples)}h", *samples))
    return path


def ensure_melody(path: Path = MELODY_PATH) -> Path:
    return path if path.exists() else write_melody(path)


def describe(path: Path) -> dict[str, float | int]:
    with wave.open(str(path), "rb") as wav:
        frames = wav.getnframes()
        return {
            "channels": wav.getnchannels(),
            "sample_width": wav.getsampwidth(),
            "rate": wav.getframerate(),
            "frames": frames,
            "seconds": frames / wav.getframerate(),
        }
