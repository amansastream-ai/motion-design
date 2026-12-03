"""Master audio teaser 30 s « CAF Awards » — voix ca-1 (hook bombe) + bed + stinger.
Run: pytools/bin/python tools/ca_teaser_audio.py
"""
import os
import numpy as np
import imageio_ffmpeg
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
SR = 48000


def load_mp3(path):
    raw = subprocess.run([FFMPEG, '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1',
                          '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def sine_bed(dur, freqs, amp=0.072, attack=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n, np.float32)
    for f, a in zip(freqs, [1.0, 0.55, 0.35, 0.22]):
        out += (a * np.sin(2 * np.pi * f * t)).astype(np.float32)
    env = np.ones(n, np.float32)
    na = int(attack * SR)
    env[:na] *= np.linspace(0, 1, na)
    return out / max(1e-6, np.max(np.abs(out))) * amp * env


def stinger(dur=8.0, amp=0.17):
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n, np.float32)
    for f, a, dcy in [(147, 1.0, 0.45), (220, 0.6, 0.6), (294, 0.42, 0.8), (440, 0.22, 1.0)]:
        out += (a * np.sin(2 * np.pi * f * t) * np.exp(-t * dcy)).astype(np.float32)
    return out / max(1e-6, np.max(np.abs(out))) * amp


def impact(amp=0.24):
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    f = 84 * np.exp(-t * 2.4)
    ph = np.cumsum(2 * np.pi * f / SR)
    body = np.sin(ph) * np.exp(-t * 2.6)
    rng = np.random.RandomState(23)
    click = rng.randn(n).astype(np.float32) * np.exp(-t * 26) * 0.35
    out = (body + click).astype(np.float32)
    return out / max(1e-6, np.max(np.abs(out))) * amp


n = int(30.0 * SR)
master = np.zeros(n + SR, np.float32)


def put(sig, t0):
    i0 = int(t0 * SR)
    master[i0:i0 + len(sig)] += sig[:len(master) - i0]


data = load_mp3(os.path.join(ROOT, 'audio', 'ca-1.mp3'))
put(data, 0.12)
print(f'ca-1 @ 0.12 ({len(data)/SR:.2f}s)')
put(sine_bed(30.0, [110, 165, 220, 275]), 0.0)
put(impact(0.24), 22.0)
put(stinger(8.0), 22.1)

master = master[:n]
master = np.tanh(master * 1.22) * 0.92
pcm = (master * 32767).astype(np.int16)
import wave as wavmod
with wavmod.open(os.path.join(ROOT, 'audio', 'ca-teaser-master.wav'), 'wb') as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print('wrote audio/ca-teaser-master.wav 30.00s')
