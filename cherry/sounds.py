"""Build-time only: make Cherry's soft event sounds (original, generated here)."""
import math
import struct
import wave
from pathlib import Path

RATE = 44100
# name: (notes in Hz, seconds per note, volume)
SOUNDS = {
    "login": ((523, 659, 784), 0.14, 0.25),
    "notification": ((784, 1047), 0.09, 0.2),
    "plug": ((440, 660), 0.07, 0.18),
    "unplug": ((660, 440), 0.07, 0.18),
    "window": ((600,), 0.05, 0.08),
}


def tone(notes, seconds, volume):
    frames = bytearray()
    for note in notes:
        count = int(RATE * seconds)
        for i in range(count):
            fade = min(1.0, i / (RATE * 0.008)) * (1 - i / count) ** 2
            value = volume * fade * math.sin(2 * math.pi * note * i / RATE)
            frames += struct.pack("<h", int(value * 32767))
    return bytes(frames)


def make(folder=Path("/usr/share/sounds/cherry")):
    folder.mkdir(parents=True, exist_ok=True)
    for name, spec in SOUNDS.items():
        with wave.open(str(folder / (name + ".wav")), "wb") as out:
            out.setnchannels(1)
            out.setsampwidth(2)
            out.setframerate(RATE)
            out.writeframes(tone(*spec))


if __name__ == "__main__":
    make()
