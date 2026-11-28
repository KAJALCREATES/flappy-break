import io
import math
import struct
import wave

import pygame

from settings import SOUND_ENABLED, SOUND_VOLUME

SAMPLE_RATE = 22050


def _make_sound(notes, volume):
    """notes is a list of (start_hz, end_hz, seconds); the pitch glides between them."""
    frames = bytearray()
    phase = 0.0
    for start_hz, end_hz, seconds in notes:
        count = int(SAMPLE_RATE * seconds)
        for i in range(count):
            t = i / count
            hz = start_hz + (end_hz - start_hz) * t
            phase += 2 * math.pi * hz / SAMPLE_RATE
            fade = 1.0 - t          # fade out so the sound doesn't click at the end
            value = int(32767 * volume * fade * math.sin(phase))
            frames += struct.pack("<h", value)

    # Wrap the samples as a WAV in memory; pygame converts it to its own format
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(bytes(frames))
    buffer.seek(0)
    return pygame.mixer.Sound(file=buffer)


class Sounds:
    def __init__(self):
        self.muted = False
        self.sounds = {}
        if not SOUND_ENABLED:
            return
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self.sounds = {
                "flap": _make_sound([(420, 650, 0.08)], 0.5),
                "score": _make_sound([(660, 660, 0.06), (880, 880, 0.10)], 0.5),
                "hit": _make_sound([(300, 80, 0.30)], 0.7),
            }
            for sound in self.sounds.values():
                sound.set_volume(SOUND_VOLUME)
        except pygame.error:
            # No audio device? Run silently instead of crashing.
            self.sounds = {}

    def play(self, name):
        if self.muted:
            return
        sound = self.sounds.get(name)
        if sound:
            sound.play()

    def toggle(self):
        self.muted = not self.muted