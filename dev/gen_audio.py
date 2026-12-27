# -*- coding: utf-8 -*-
"""程序化合成游戏音效与 BGM（numpy 纯合成，输出 16bit PCM WAV 到 assets/audio/）。
v3.1：BGM 改为低沉阴暗的战争氛围（慢速、低音持续音、远鼓、低号角，去甜腻）；音效整体柔化，
       并新增各塔开火音效（fire_*）。运行： python dev/gen_audio.py
"""
import os
import wave

import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "audio")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(20261226)


def t_axis(dur, sr=SR):
    return np.arange(int(dur * sr)) / sr


def env_ad(t, attack=0.005, decay=6.0):
    a = np.clip(t / max(attack, 1e-4), 0.0, 1.0)
    return a * np.exp(-t * decay)


def sine(freq, t, phase=0.0):
    return np.sin(2 * np.pi * freq * t + phase)


def saw(freq, t):
    return 2.0 * ((freq * t) % 1.0) - 1.0


def noise(t):
    return rng.uniform(-1.0, 1.0, len(t))


def lowpass(x, k=32):
    if k <= 1:
        return x
    return np.convolve(x, np.ones(k) / k, mode="same")


def normalize(x, peak=0.8):
    m = np.max(np.abs(x))
    return x if m < 1e-9 else x * (peak / m)


def write_wav(name, samples, sr=SR):
    path = os.path.join(OUT, name)
    data = np.clip(samples, -1.0, 1.0)
    pcm = (data * 32767.0).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1 if pcm.ndim == 1 else pcm.shape[1])
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    print("  %-22s %5.2fs %6.1f KB" % (name, len(data) / sr, os.path.getsize(path) / 1024))


def mix(dur, *parts, sr=SR):
    buf = np.zeros(int(dur * sr))
    for start, arr in parts:
        i = int(start * sr)
        j = min(i + len(arr), len(buf))
        if j > i:
            buf[i:j] += arr[: j - i]
    return buf


# ============================================================ SFX（柔和版）

def sfx_build():
    t = t_axis(0.4)
    thud = sine(90 * np.exp(-t * 5.0) + 48, t) * env_ad(t, 0.004, 16) * 0.9
    clink = (sine(660, t) + 0.4 * sine(990, t)) * env_ad(t, 0.004, 14) * 0.16
    tap = lowpass(noise(t) * env_ad(t, 0.002, 55), 10) * 0.25
    return mix(0.42, (0.0, thud), (0.05, clink), (0.0, tap))


def sfx_upgrade():
    notes = [(392.0, 0.0), (523.25, 0.1), (659.25, 0.2), (783.99, 0.3)]
    parts = []
    for f, st in notes:
        t = t_axis(0.55)
        tone = (sine(f, t) + 0.25 * sine(f * 2, t)) * env_ad(t, 0.02, 6.5)
        parts.append((st, tone * 0.5))
    return mix(0.95, *parts)


def sfx_sell():
    parts = []
    for st, f in [(0.0, 1318.5), (0.08, 1760.0), (0.17, 1318.5)]:
        t = t_axis(0.25)
        parts.append((st, sine(f, t) * env_ad(t, 0.002, 18) * 0.35))
    return mix(0.45, *parts)


def sfx_kill():
    t = t_axis(0.16)
    body = sine(170 * np.exp(-t * 9) + 60, t) * env_ad(t, 0.002, 22) * 0.7
    puff = lowpass(noise(t) * env_ad(t, 0.002, 40), 14) * 0.35
    return mix(0.16, (0.0, body), (0.0, puff))


def sfx_leak():
    t = t_axis(0.6)
    thud = sine(62 * np.exp(-t * 2.2) + 38, t) * env_ad(t, 0.004, 5.5)
    parts = [(0.0, thud)]
    for i, f in enumerate([196.0, 164.8]):
        tt = t_axis(0.16)
        parts.append((0.2 + i * 0.17, sine(f, tt) * env_ad(tt, 0.02, 6.0) * 0.4))
    return mix(0.62, *parts)


def sfx_wave_horn():
    t = t_axis(1.7)
    vib = 1.0 + 0.004 * np.sin(2 * np.pi * 4.2 * t)
    f = 82.41 * vib
    horn = np.zeros_like(t)
    for k, amp in [(1, 0.55), (2, 0.42), (3, 0.28), (4, 0.14), (5, 0.06)]:
        horn += amp * np.sin(2 * np.pi * f * k * t + k * 0.3)
    swell = np.clip(t / 0.35, 0, 1) * np.clip((1.7 - t) / 0.5, 0, 1)
    horn = lowpass(horn * swell, 3)
    return normalize(horn, 0.72)


def sfx_victory():
    seq = [(293.66, 0.0, 0.5), (369.99, 0.3, 0.5), (440.0, 0.6, 0.5), (587.33, 0.9, 1.3)]
    parts = []
    for f, st, d in seq:
        t = t_axis(d)
        tone = (sine(f, t) + 0.35 * sine(f * 2, t) + 0.2 * sine(f * 3, t)) * env_ad(t, 0.04, 2.4)
        parts.append((st, tone * 0.5))
    return normalize(mix(2.2, *parts), 0.75)


def sfx_defeat():
    seq = [(220.0, 0.0, 0.55), (185.0, 0.45, 0.55), (146.83, 0.9, 0.65), (110.0, 1.4, 1.2)]
    parts = []
    for f, st, d in seq:
        t = t_axis(d)
        tone = (sine(f, t) + 0.3 * saw(f, t)) * env_ad(t, 0.05, 2.2)
        parts.append((st, lowpass(tone, 2) * 0.5))
    return normalize(mix(2.6, *parts), 0.7)


def sfx_freeze():
    t = t_axis(0.7)
    parts = [(0.0, lowpass(noise(t), 4) * env_ad(t, 0.2, 4.0) * 0.22)]
    for i, f in enumerate([1568.0, 1396.9, 1244.5, 1046.5]):
        tt = t_axis(0.25)
        parts.append((0.04 + i * 0.11, sine(f, tt) * env_ad(tt, 0.01, 12) * 0.22))
    return mix(0.75, *parts)


def sfx_ready():
    parts = []
    for st, f in [(0.0, 587.33), (0.16, 783.99)]:
        t = t_axis(0.8)
        bell = (sine(f, t) + 0.2 * sine(f * 2, t)) * env_ad(t, 0.006, 4.0)
        parts.append((st, bell * 0.45))
    return mix(1.0, *parts)


def sfx_beam():
    t = t_axis(0.6)
    sweep = 480 * np.exp(-t * 3.5) + 160
    tone = sine(1.0, np.cumsum(sweep) / SR) * env_ad(t, 0.02, 6.0) * 0.7
    rumble = sine(58, t) * env_ad(t, 0.03, 4.0) * 0.6
    air = lowpass(noise(t), 8) * env_ad(t, 0.01, 10.0) * 0.25
    return normalize(mix(0.62, (0.0, tone), (0.0, rumble), (0.0, air)), 0.8)


def sfx_awakening():
    dur = 3.4
    t = t_axis(dur)
    swell_f = 110 + 180 * np.clip(t / 1.1, 0, 1) ** 2
    swell = saw(1.0, np.cumsum(swell_f) / SR)
    swell = lowpass(swell, 6) * np.clip(t / 1.0, 0, 1) * np.exp(-np.maximum(t - 1.1, 0) * 2.0) * 0.35
    boom_t = t_axis(1.8)
    boom = (sine(46 * np.exp(-boom_t * 1.0) + 30, boom_t) + 0.5 * lowpass(noise(boom_t), 40)) * env_ad(boom_t, 0.004, 2.0)
    choir = np.zeros_like(t)
    for f in [73.42, 110.0, 146.83, 174.61, 220.0, 293.66]:
        choir += np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) / 6.0
    choir *= np.clip((t - 0.5) / 0.8, 0, 1) * np.clip((dur - t) / 1.3, 0, 1) * 0.5
    return normalize(mix(dur, (0.0, swell), (0.95, boom), (0.0, choir)), 0.85)


# ---- 塔开火音效（各自可辨识但都轻柔短促）

def fire_bolter():
    t = t_axis(0.12)
    pop = sine(210 * np.exp(-t * 16) + 80, t) * env_ad(t, 0.002, 34) * 0.8
    click = lowpass(noise(t), 10) * env_ad(t, 0.001, 90) * 0.25
    return normalize(mix(0.12, (0.0, pop), (0.0, click)), 0.55)


def fire_plasma():
    t = t_axis(0.32)
    sweep = 240 * np.exp(-t * 6.0) + 62
    tone = sine(1.0, np.cumsum(sweep) / SR) * env_ad(t, 0.02, 7.0)
    fizz = lowpass(noise(t), 6) * env_ad(t, 0.03, 9.0) * 0.4
    return normalize(mix(0.32, (0.0, tone), (0.0, fizz)), 0.62)


def fire_nova():
    t = t_axis(0.42)
    tone = (sine(98, t) + 0.4 * sine(147, t) + 0.2 * sine(294, t)) * env_ad(t, 0.04, 6.0)
    air = lowpass(noise(t), 12) * env_ad(t, 0.05, 10.0) * 0.3
    return normalize(mix(0.42, (0.0, tone), (0.0, air)), 0.6)


def fire_frost():
    t = t_axis(0.4)
    tone = (sine(1174.7, t) + 0.6 * sine(1568.0, t) + 0.35 * sine(1760.0, t)) * env_ad(t, 0.05, 8.0)
    shimmer = lowpass(noise(t), 3) * env_ad(t, 0.08, 9.0) * 0.25
    return normalize(mix(0.4, (0.0, tone * 0.5), (0.0, shimmer)), 0.5)


def fire_flame():
    t = t_axis(0.32)
    whoosh = lowpass(noise(t), 9) * (np.clip(t / 0.05, 0, 1) * np.exp(-t * 7.0))
    rumble = lowpass(noise(t), 40) * env_ad(t, 0.03, 7.0) * 0.6
    return normalize(mix(0.32, (0.0, whoosh * 0.6), (0.0, rumble)), 0.58)


# ============================================================ BGM（阴暗、缓慢、战争氛围）

def bgm():
    sr = 32000
    bpm = 66.0
    beat = 60.0 / bpm
    bars = 12
    dur = bars * 4 * beat  # 约 43.6s，循环
    n = int(dur * sr)
    L = np.zeros(n)
    R = np.zeros(n)

    def add(start_s, sig, pan=0.5):
        i = int(start_s * sr)
        j = min(i + len(sig), n)
        if j <= i:
            return
        seg = sig[: j - i]
        L[i:j] += seg * (1.0 - pan)
        R[i:j] += seg * pan

    def lp(x, k):
        return lowpass(x, k) if k > 1 else x

    # --- 低音持续音（drone）：全曲铺底 D1/D2，缓慢起伏 ---
    tt = np.arange(n) / sr
    lfo = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * tt / (dur * 1.0) - 1.2)) ** 1.6
    drone = (np.sin(2 * np.pi * 36.71 * tt) * 0.55 + np.sin(2 * np.pi * 73.42 * tt) * 0.45 +
             np.sin(2 * np.pi * 73.42 * 1.003 * tt) * 0.3)
    drone = drone * lfo * 0.16
    L += drone * 0.55
    R += drone * 0.55

    # --- 和弦铺底（暗色小调：Dm -> Bb -> Gm，各 4 小节，每 4 小节一次长铺底） ---
    chords = [
        (73.42, 87.31, 110.0, 146.83, 174.61),    # Dm
        (58.27, 87.31, 116.54, 146.83, 174.61),   # Bb
        (49.00, 98.00, 116.54, 146.83, 196.00),   # Gm
    ]
    for ci, chord in enumerate(chords):
        for bi in range(1):
            start = (ci * 4) * 4 * beat
            length = 16 * beat * 1.0
            tl = np.arange(int(length * sr)) / sr
            env = np.clip(tl / 1.2, 0, 1) * np.clip((length - tl) / 1.5, 0, 1) * 0.12
            for ni, f in enumerate(chord):
                det = 1.0 + 0.0015 * (ni - 2)
                sig = (np.sin(2 * np.pi * f * tl) + 0.3 * lp(saw(f * det, tl), 6) + 0.22 * np.sin(2 * np.pi * f * 2.0 * tl)) * env
                pan = 0.36 + 0.07 * ni
                add(start, sig, pan)

    # --- 远号角动机：每 4 小节一声长号（D3 → A2） ---
    horn_notes = [(0.0, 146.83, 3.4), (4 * 4 * beat, 110.0, 3.8), (8 * 4 * beat, 146.83, 3.4)]
    for st, f, d in horn_notes:
        tl = np.arange(int(d * sr)) / sr
        vib = 1.0 + 0.004 * np.sin(2 * np.pi * 3.5 * tl)
        sig = np.zeros_like(tl)
        for k, amp in [(1, 0.5), (2, 0.32), (3, 0.18), (4, 0.08)]:
            sig += amp * np.sin(2 * np.pi * f * k * vib * tl + k * 0.4)
        env = np.clip(tl / 0.7, 0, 1) * np.clip((d - tl) / 1.0, 0, 1) * 0.11
        add(st, lp(sig * env, 3), 0.62)

    # --- 战鼓：每 4 拍一记低鼓 + 轻 tom 走动，每 2 小节一记重鼓 ---
    for bar in range(bars):
        base = bar * 4 * beat
        # 主鼓 pattern: 1 3 拍（第二个略轻）
        for b, g in [(0, 0.62), (2.5, 0.4)]:
            tl = np.arange(int(0.5 * sr)) / sr
            kick = np.sin(2 * np.pi * (46 * np.exp(-tl * 11) + 30) * tl) * env_ad(tl, 0.003, 9.0) * g
            kick += lp(noise(tl), 30) * env_ad(tl, 0.002, 16.0) * 0.25 * g
            add(base + b * beat, lp(kick, 2), 0.5)
        # 每 4 小节一次滚奏蓄势（第 4 小节末）
        if bar % 4 == 3:
            for k in range(6):
                st = base + (3.0 + k * 0.16) * beat
                tl = np.arange(int(0.22 * sr)) / sr
                roll = np.sin(2 * np.pi * 78 * tl) * env_ad(tl, 0.004, 16) * (0.16 + 0.05 * k)
                add(st, lp(roll, 4), 0.48)
        # 低音 tom 在每小节 4 拍
        tl = np.arange(int(0.35 * sr)) / sr
        tom = np.sin(2 * np.pi * 66 * np.exp(-tl * 2.5) * tl + 0.0) * env_ad(tl, 0.004, 12) * 0.22
        add(base + 3.0 * beat, lp(tom, 4), 0.42)

    # --- 风噪微粒（极轻的暗色空气感） ---
    wind = lp(rng.uniform(-1, 1, n), 220) * 0.05 * (0.5 + 0.5 * np.sin(2 * np.pi * tt / dur * 2 + 1.0))
    L += wind
    R += wind * 0.8

    L = lowpass(L, 2)
    R = lowpass(R, 2)
    stereo = np.stack([L, R], axis=1)
    stereo = normalize(stereo, 0.62)
    fade = int(0.02 * sr)
    stereo[:fade] *= np.linspace(0, 1, fade)[:, None]
    stereo[-fade:] *= np.linspace(1, 0, fade)[:, None]
    path = os.path.join(OUT, "bgm_prospero.wav")
    pcm = (np.clip(stereo, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    print("  %-22s %5.2fs %6.1f KB" % ("bgm_prospero.wav", dur, os.path.getsize(path) / 1024))


def main():
    print("生成音效：")
    for name, fn, peak in [
        ("sfx_build.wav", sfx_build, 0.8),
        ("sfx_upgrade.wav", sfx_upgrade, 0.72),
        ("sfx_sell.wav", sfx_sell, 0.6),
        ("sfx_kill.wav", sfx_kill, 0.55),
        ("sfx_leak.wav", sfx_leak, 0.8),
        ("sfx_wave_horn.wav", sfx_wave_horn, 0.72),
        ("sfx_victory.wav", sfx_victory, 0.75),
        ("sfx_defeat.wav", sfx_defeat, 0.7),
        ("sfx_freeze.wav", sfx_freeze, 0.6),
        ("sfx_ready.wav", sfx_ready, 0.55),
        ("sfx_beam.wav", sfx_beam, 0.8),
        ("sfx_awakening.wav", sfx_awakening, 0.85),
    ]:
        write_wav(name, normalize(fn(), peak))
    print("生成塔开火音效：")
    for name, fn, peak in [
        ("sfx_fire_bolter.wav", fire_bolter, 0.55),
        ("sfx_fire_plasma.wav", fire_plasma, 0.62),
        ("sfx_fire_nova.wav", fire_nova, 0.6),
        ("sfx_fire_frost.wav", fire_frost, 0.5),
        ("sfx_fire_flame.wav", fire_flame, 0.58),
    ]:
        write_wav(name, normalize(fn(), peak))
    print("生成 BGM：")
    bgm()


if __name__ == "__main__":
    main()
