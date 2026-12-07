#!/usr/bin/env python3
"""
BoltCraft: Screw Master — 100% Original Procedural Audio Synthesizer (WAV).
Generates crisp metallic screw-turn, pneumatic pop, plate clank, toolbox latch,
hammer smash, UI tap, victory fanfare, lose thud, and seamless calm workshop BGM.
Zero third-party audio samples.
"""
import math
import random
import struct
import wave
from pathlib import Path

SR = 44100


def write_wav(path: Path, samples: list[float]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        frames = bytearray()
        for s in samples:
            clamped = max(-0.98, min(0.98, s))
            frames.extend(struct.pack("<h", int(clamped * 32767)))
        wf.writeframes(bytes(frames))
    print(f"[AUDIO] Generated {path} ({len(samples)/SR:.2f}s)")


def synth_screw_turn() -> list[float]:
    dur = 0.19
    n = int(SR * dur)
    out = []
    for i in range(n):
        t = i / SR
        env = math.sin(math.pi * (t / dur)) ** 0.7
        freq = 1150.0 + 720.0 * (t / dur)
        mod = 90.0 * math.sin(2 * math.pi * 64.0 * t)
        click = 0.45 if (i % int(SR * 0.048) < 90) else 0.0
        val = (0.38 * math.sin(2 * math.pi * (freq + mod) * t) + 0.22 * math.sin(2 * math.pi * freq * 2.1 * t) + click * math.sin(2 * math.pi * 3400 * t)) * env
        out.append(val * 0.75)
    return out


def synth_screw_pop() -> list[float]:
    dur = 0.095
    n = int(SR * dur)
    return [0.7 * math.sin(2 * math.pi * (420.0 + 560.0 * ((i / SR) / dur)) * (i / SR)) * math.exp(-(i / SR) * 32.0) for i in range(n)]


def synth_plate_clank() -> list[float]:
    dur = 0.28
    n = int(SR * dur)
    rng = random.Random(42)
    out = []
    for i in range(n):
        t = i / SR
        env = math.exp(-t * 14.0)
        sig = (
            0.42 * math.sin(2 * math.pi * 310.0 * t)
            + 0.30 * math.sin(2 * math.pi * 685.0 * t)
            + 0.18 * math.sin(2 * math.pi * 1240.0 * t)
            + 0.15 * rng.uniform(-1, 1) * math.exp(-t * 45.0)
        )
        out.append(sig * env * 0.85)
    return out


def synth_box_latch() -> list[float]:
    dur = 0.36
    n = int(SR * dur)
    out = []
    notes = [523.25, 659.25, 783.99, 1046.5]
    for i in range(n):
        t = i / SR
        latch = 0.5 * math.sin(2 * math.pi * 190 * t) * math.exp(-t * 50.0)
        chime = 0.0
        for idx, f in enumerate(notes):
            nt = t - idx * 0.055
            if nt >= 0:
                chime += 0.24 * math.sin(2 * math.pi * f * nt) * math.exp(-nt * 11.0)
        out.append((latch + chime) * 0.8)
    return out


def synth_hammer_smash() -> list[float]:
    dur = 0.32
    n = int(SR * dur)
    rng = random.Random(99)
    out = []
    for i in range(n):
        t = i / SR
        thump = 0.6 * math.sin(2 * math.pi * (140.0 * math.exp(-t * 12.0)) * t) * math.exp(-t * 15.0)
        shatter = 0.45 * rng.uniform(-1, 1) * math.exp(-t * 18.0) * (0.5 + 0.5 * math.sin(2 * math.pi * 2400 * t))
        out.append((thump + shatter) * 0.85)
    return out


def synth_ui_tap() -> list[float]:
    dur = 0.055
    n = int(SR * dur)
    return [0.55 * math.sin(2 * math.pi * 880.0 * (i / SR)) * math.exp(-(i / SR) * 65.0) for i in range(n)]


def synth_win_fanfare() -> list[float]:
    dur = 1.35
    n = int(SR * dur)
    chord = [(0.0, 523.25), (0.12, 659.25), (0.24, 783.99), (0.38, 1046.50), (0.55, 1318.51)]
    out = [0.0] * n
    for start, freq in chord:
        s_idx = int(start * SR)
        for i in range(s_idx, n):
            nt = (i - s_idx) / SR
            env = math.exp(-nt * 3.8) * min(1.0, nt * 80.0)
            out[i] += (0.26 * math.sin(2 * math.pi * freq * nt) + 0.1 * math.sin(2 * math.pi * freq * 2.0 * nt)) * env
    return [x * 0.75 for x in out]


def synth_lose_thud() -> list[float]:
    dur = 0.55
    n = int(SR * dur)
    out = []
    for i in range(n):
        t = i / SR
        f = 330.0 - 160.0 * (t / dur)
        env = math.exp(-t * 5.2)
        out.append(0.55 * (math.sin(2 * math.pi * f * t) + 0.3 * math.sin(2 * math.pi * f * 0.5 * t)) * env)
    return out


def synth_bgm_loop() -> list[float]:
    dur = 16.0
    n = int(SR * dur)
    out = [0.0] * n
    prog = [
        [261.63, 329.63, 392.00, 493.88],
        [220.00, 261.63, 329.63, 392.00],
        [174.61, 220.00, 261.63, 392.00],
        [196.00, 246.94, 293.66, 329.63],
    ]
    melody = [523.25, 659.25, 587.33, 493.88, 440.0, 523.25, 659.25, 783.99,
              659.25, 523.25, 440.0, 523.25, 587.33, 493.88, 392.0, 440.0]
    for i in range(n):
        t = i / SR
        bar = int(t // 4.0) % 4
        bt = t % 4.0
        pad_env = math.sin(math.pi * (bt / 4.0)) ** 0.5
        pad = sum(math.sin(2 * math.pi * f * t) for f in prog[bar]) * 0.045 * pad_env
        step = int(t // 1.0) % len(melody)
        st = t % 1.0
        kalimba = math.sin(2 * math.pi * melody[step] * st) * math.exp(-st * 4.5) * 0.11
        out[i] = pad + kalimba
    return out


def main():
    base = Path("game/assets/audio")
    write_wav(base / "sfx_screw_turn.wav", synth_screw_turn())
    write_wav(base / "sfx_screw_pop.wav", synth_screw_pop())
    write_wav(base / "sfx_plate_clank.wav", synth_plate_clank())
    write_wav(base / "sfx_box_latch.wav", synth_box_latch())
    write_wav(base / "sfx_hammer_smash.wav", synth_hammer_smash())
    write_wav(base / "sfx_ui_tap.wav", synth_ui_tap())
    write_wav(base / "sfx_win_fanfare.wav", synth_win_fanfare())
    write_wav(base / "sfx_lose_thud.wav", synth_lose_thud())
    write_wav(base / "bgm_workshop_calm.wav", synth_bgm_loop())


if __name__ == "__main__":
    main()
