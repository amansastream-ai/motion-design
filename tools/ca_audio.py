"""Master audio « CAF Awards 2026 — le Sénégal lésé ? » (wav 48 kHz mono).
Hook bombe dès 0,15 s · LONG 3:00 (10 clips) · SHORT 1:45 (6 clips).
Run: pytools/bin/python tools/ca_audio.py [short]
"""
import os
import sys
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


def sine_bed(dur, freqs, amp=0.068, attack=1.3):
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n, np.float32)
    for f, a in zip(freqs, [1.0, 0.55, 0.35, 0.22]):
        out += (a * np.sin(2 * np.pi * f * t)).astype(np.float32)
    env = np.ones(n, np.float32)
    na = int(attack * SR)
    if na:
        env[:na] *= np.linspace(0, 1, na)
    return out / max(1e-6, np.max(np.abs(out))) * amp * env


def whoosh(dur=0.7, amp=0.08, reverse=False):
    n = int(dur * SR)
    rng = np.random.RandomState(21)
    noise = rng.randn(n).astype(np.float32)
    t = np.arange(n) / SR
    lfo = np.sin(2 * np.pi * 2.1 * t) * 0.5 + 0.5
    s = noise * (0.4 + 0.6 * lfo)
    env = np.linspace(0, 1, n) ** 2.0 if reverse else np.linspace(1, 0, n) ** 1.6
    return (s * env).astype(np.float32) * amp


def impact(amp=0.22):
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    f = 84 * np.exp(-t * 2.4)
    ph = np.cumsum(2 * np.pi * f / SR)
    body = np.sin(ph) * np.exp(-t * 2.6)
    rng = np.random.RandomState(23)
    click = rng.randn(n).astype(np.float32) * np.exp(-t * 26) * 0.35
    out = (body + click).astype(np.float32)
    return out / max(1e-6, np.max(np.abs(out))) * amp


def stinger(dur=5.5, amp=0.16):
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n, np.float32)
    for f, a, dcy in [(147, 1.0, 0.55), (220, 0.6, 0.75), (294, 0.42, 0.95), (440, 0.22, 1.25)]:
        out += (a * np.sin(2 * np.pi * f * t) * np.exp(-t * dcy)).astype(np.float32)
    return out / max(1e-6, np.max(np.abs(out))) * amp


def main():
    short = 'short' in sys.argv
    if short:
        placements = [(1, 0.15), (4, 21.45), (3, 37.65), (6, 55.45), (7, 71.15), (10, 88.15)]
        bounds = [21.3, 37.5, 55.3, 71.0, 88.0, 99.6]
        dur, outro_start, out_name = 105.0, 99.6, 'audio/ca-short-master.wav'
    else:
        placements = [(1, 0.15), (2, 21.65), (3, 36.95), (4, 55.05), (5, 71.55),
                      (6, 83.25), (7, 99.3), (8, 116.75), (9, 132.45), (10, 143.95)]
        bounds = [21.5, 36.8, 54.9, 71.4, 83.1, 99.15, 116.6, 132.3, 143.8, 168.0]
        dur, outro_start, out_name = 180.0, 168.0, 'audio/ca-master.wav'

    n = int(dur * SR)
    master = np.zeros(n + SR * 2, np.float32)

    def put(sig, t0):
        i0 = int(t0 * SR)
        master[i0:i0 + len(sig)] += sig[:len(master) - i0]

    for k, t0 in placements:
        data = load_mp3(os.path.join(ROOT, f'audio/ca-{k}.mp3'))
        put(data, t0)
        print(f'ca-{k} @ {t0:.2f} ({len(data)/SR:.2f}s)')

    put(sine_bed(dur, [110, 165, 220, 275], amp=0.068, attack=1.3), 0.0)
    for tb in bounds[:-1]:
        put(whoosh(0.7, amp=0.08), tb - 0.2)
        put(whoosh(0.55, amp=0.06, reverse=True), tb)
    put(impact(0.22), outro_start)
    put(stinger(5.5), outro_start + 0.1)

    master = master[:n]
    master = np.tanh(master * 1.22) * 0.92
    pcm = (master * 32767).astype(np.int16)
    import wave as wavmod
    with wavmod.open(os.path.join(ROOT, out_name), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print('wrote', out_name, f'{dur:.2f}s')


if __name__ == '__main__':
    main()
