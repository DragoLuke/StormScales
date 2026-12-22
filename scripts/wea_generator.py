#!/usr/bin/env python3

"""

Generate the WEA common audio attention signal specified in 47 CFR 10.520.

This script implements the signal as defined in the rule: the frequencies,
the cadence, and the durations below are the regulatory ones, not
approximations.

    cadence   2 s tone, 0.5 s, 1 s tone, 0.5 s, 1 s tone; the sequence
              repeated twice with 0.5 s between repetitions -- 10.5 s
    poly      853 Hz and 960 Hz sounded simultaneously, 0.45 each
    mono      960 Hz only

"""

from __future__ import annotations

import math
import os
import struct
import sys
import wave

SR = 44100
OUT = "wea_attention_tone.wav"


def tone(dur, freqs, amp=0.45, sr=SR, fade=0.005):
    """One tone: equal-amplitude sine sum, short linear fades at both ends."""
    n = int(round(dur * sr))
    nf = min(n // 2, max(1, int(fade * sr)))   # never overlap the two ramps
    out = []
    for i in range(n):
        t = i / sr
        v = amp * sum(math.sin(2 * math.pi * f * t) for f in freqs)
        if i < nf:
            v *= i / nf
        elif i >= n - nf:
            v *= (n - 1 - i) / nf
        out.append(v)
    return out


def gap(dur=0.5, sr=SR):
    """Silence between tones."""
    return [0.0] * int(round(dur * sr))


def wea(monophonic=False, amp=0.45):
    """Return one full 10.5 s attention signal as float samples."""
    f = [960.0] if monophonic else [853.0, 960.0]
    one = tone(2.0, f, amp) + gap() + tone(1.0, f, amp) + gap() + tone(1.0, f, amp)
    return one + gap() + one


def write_wav(path, samples, sr=SR):
    data = b"".join(
        struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767)) for s in samples
    )
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(data)


def main(monophonic=False, out=OUT):
    name = "monophonic (960 Hz)" if monophonic else "polyphonic (853 Hz + 960 Hz)"
    print("[+] WEA common audio attention signal -- 47 CFR 10.520")
    print(f"    tones     {name}")
    print("    cadence   2.0 s + 0.5 s + 1.0 s + 0.5 s + 1.0 s, repeated twice")
    print("    format    44.1 kHz, 16-bit PCM, mono")

    samples = wea(monophonic=monophonic)
    print(f"[*] synthesizing {len(samples):,} samples ...")
    write_wav(out, samples)

    size = os.path.getsize(out)
    print(f"[+] rendered {len(samples) / SR:.2f} s of audio")
    print(f"[+] wrote {out} -- {size:,} bytes ({size / 1024:.1f} KiB)")
    print("[+] done")


if __name__ == "__main__":
    main(monophonic="--mono" in sys.argv, out=sys.argv[-1] if sys.argv[-1].endswith(".wav") else OUT)
