from __future__ import annotations

import argparse
import csv
import math
import wave
from dataclasses import dataclass
from pathlib import Path

import numpy as np


SR = 48_000
RNG = np.random.default_rng(20261005)


@dataclass
class CatalogItem:
    relative_path: str
    category: str
    loop: bool
    volume_db: float
    spatial_blend: float
    trigger: str


CATALOG: list[CatalogItem] = []


def seconds(count: int) -> float:
    return count / SR


def midi(note: float) -> float:
    return 440.0 * (2.0 ** ((note - 69.0) / 12.0))


def stereo(mono: np.ndarray, pan: float = 0.0) -> np.ndarray:
    pan = float(np.clip(pan, -1.0, 1.0))
    left = math.sqrt((1.0 - pan) * 0.5)
    right = math.sqrt((1.0 + pan) * 0.5)
    return np.column_stack((mono * left, mono * right))


def env_adsr(n: int, attack: float, decay: float, sustain: float, release: float) -> np.ndarray:
    a = min(n, max(1, int(attack * SR)))
    d = min(n - a, max(0, int(decay * SR)))
    r = min(n - a - d, max(1, int(release * SR)))
    s = max(0, n - a - d - r)
    parts = [np.linspace(0.0, 1.0, a, endpoint=False)]
    if d:
        parts.append(np.linspace(1.0, sustain, d, endpoint=False))
    if s:
        parts.append(np.full(s, sustain))
    parts.append(np.linspace(sustain, 0.0, r, endpoint=True))
    out = np.concatenate(parts)
    if len(out) < n:
        out = np.pad(out, (0, n - len(out)))
    return out[:n]


def tone(freq: float, dur: float, kind: str = "sine", vibrato: float = 0.0) -> np.ndarray:
    n = max(1, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    phase = 2.0 * np.pi * freq * t
    if vibrato:
        phase += vibrato * np.sin(2.0 * np.pi * 5.2 * t)
    if kind == "triangle":
        return (2.0 / np.pi) * np.arcsin(np.sin(phase))
    if kind == "square":
        return np.sign(np.sin(phase))
    return np.sin(phase)


def smooth_noise(dur: float, smooth_ms: float = 5.0) -> np.ndarray:
    n = max(1, int(dur * SR))
    raw = RNG.standard_normal(n + 1)
    window = max(1, int(smooth_ms * 0.001 * SR))
    if window == 1:
        return raw[:n]
    padded = np.pad(raw, (window, 0), mode="wrap")
    csum = np.cumsum(np.insert(padded, 0, 0.0))
    filtered = (csum[window:] - csum[:-window]) / window
    return filtered[:n]


def high_noise(dur: float) -> np.ndarray:
    n = max(1, int(dur * SR))
    raw = RNG.standard_normal(n + 1)
    return np.diff(raw)[:n] * 0.5


def pluck(note: float, dur: float, brightness: float = 0.7) -> np.ndarray:
    freq = midi(note)
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for harmonic, amount in ((1, 1.0), (2, 0.34), (3, 0.18), (5, 0.08)):
        out += amount * np.sin(2 * np.pi * freq * harmonic * t)
    out *= np.exp(-t * (3.0 + 2.0 * brightness))
    out += high_noise(dur) * 0.015 * np.exp(-t * 18.0)
    out *= env_adsr(n, 0.006, 0.08, 0.38, min(0.18, dur * 0.3))
    return out * 0.45


def celesta(note: float, dur: float) -> np.ndarray:
    freq = midi(note)
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = (
        np.sin(2 * np.pi * freq * t)
        + 0.55 * np.sin(2 * np.pi * freq * 2.01 * t)
        + 0.28 * np.sin(2 * np.pi * freq * 3.98 * t)
    )
    out *= np.exp(-t * 2.2)
    out *= env_adsr(n, 0.008, 0.08, 0.45, min(0.3, dur * 0.35))
    return out * 0.34


def pad(note: float, dur: float) -> np.ndarray:
    freq = midi(note)
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for detune, amount in ((0.997, 0.33), (1.0, 0.42), (1.004, 0.33)):
        out += amount * np.sin(2 * np.pi * freq * detune * t)
        out += amount * 0.16 * np.sin(2 * np.pi * freq * 2 * detune * t)
    out *= env_adsr(n, 0.35, 0.3, 0.72, min(0.65, dur * 0.25))
    return out * 0.22


def flute(note: float, dur: float) -> np.ndarray:
    freq = midi(note)
    n = int(dur * SR)
    t = np.arange(n) / SR
    phase = 2 * np.pi * freq * t + 0.035 * np.sin(2 * np.pi * 5.1 * t)
    out = np.sin(phase) + 0.13 * np.sin(2 * phase)
    out += smooth_noise(dur, 1.8) * 0.035
    out *= env_adsr(n, 0.06, 0.12, 0.82, min(0.22, dur * 0.28))
    return out * 0.26


def bass(note: float, dur: float) -> np.ndarray:
    freq = midi(note)
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.sin(2 * np.pi * freq * t) + 0.22 * np.sin(2 * np.pi * freq * 2 * t)
    out *= env_adsr(n, 0.015, 0.12, 0.58, min(0.18, dur * 0.25))
    return out * 0.3


def add(buf: np.ndarray, sound: np.ndarray, start: float, gain: float = 1.0, pan: float = 0.0, wrap: bool = False):
    snd = stereo(sound, pan) if sound.ndim == 1 else sound
    snd = snd * gain
    index = int(start * SR)
    if not wrap:
        if index >= len(buf):
            return
        end = min(len(buf), index + len(snd))
        buf[index:end] += snd[: end - index]
        return
    indices = np.arange(len(snd)) + index
    indices %= len(buf)
    np.add.at(buf[:, 0], indices, snd[:, 0])
    np.add.at(buf[:, 1], indices, snd[:, 1])


def echo(sound: np.ndarray, delay: float = 0.16, amount: float = 0.22, repeats: int = 2) -> np.ndarray:
    mono = sound.copy()
    for count in range(1, repeats + 1):
        shift = int(delay * SR * count)
        if shift < len(sound):
            mono[shift:] += sound[:-shift] * (amount ** count)
    return mono


def one_shot(sound: np.ndarray, peak: float = 0.86) -> np.ndarray:
    if sound.ndim == 1:
        sound = stereo(sound)
    n = len(sound)
    fade_in = min(n, int(0.004 * SR))
    fade_out = min(n, int(0.03 * SR))
    if fade_in:
        sound[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
    if fade_out:
        sound[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
    max_abs = float(np.max(np.abs(sound)))
    if max_abs > 0:
        sound *= peak / max_abs
    return sound


def mix_sounds(*layers: tuple[np.ndarray, float]) -> np.ndarray:
    """Mix stereo layers with different durations without truncating their tails."""
    length = max(len(sound) for sound, _ in layers)
    out = np.zeros((length, 2))
    for sound, gain in layers:
        if sound.ndim == 1:
            sound = stereo(sound)
        out[: len(sound)] += sound * gain
    return out


def seamless(sound: np.ndarray, crossfade: float = 0.25, peak: float = 0.72) -> np.ndarray:
    if sound.ndim == 1:
        sound = stereo(sound)
    n = min(int(crossfade * SR), len(sound) // 4)
    if n > 1:
        a = np.linspace(0.0, 1.0, n)[:, None]
        start = sound[:n].copy()
        end = sound[-n:].copy()
        merged = start * a + end * (1.0 - a)
        sound[:n] = merged
        sound[-n:] = merged
    # A very short zero crossing prevents a residual click at the exact wrap
    # point while remaining inaudible inside multi-second ambience/music loops.
    seam = min(256, len(sound) // 8)
    if seam > 1:
        sound[:seam] *= np.linspace(0.0, 1.0, seam)[:, None]
        sound[-seam:] *= np.linspace(1.0, 0.0, seam)[:, None]
    max_abs = float(np.max(np.abs(sound)))
    if max_abs > 0:
        sound *= peak / max_abs
    return sound


def write_wav(root: Path, rel: str, sound: np.ndarray, category: str, loop: bool,
              volume_db: float, spatial_blend: float, trigger: str):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    sound = np.nan_to_num(sound)
    sound = np.clip(sound, -1.0, 1.0)
    pcm = (sound * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(SR)
        wav.writeframes(pcm.tobytes())
    CATALOG.append(CatalogItem(rel.replace("\\", "/"), category, loop, volume_db, spatial_blend, trigger))


def tonal_sfx(notes: list[float], step: float = 0.09, dur: float = 0.55,
              instrument=celesta, descending=False) -> np.ndarray:
    total = dur + step * max(0, len(notes) - 1)
    buf = np.zeros((int(total * SR), 2))
    seq = list(reversed(notes)) if descending else notes
    for i, note in enumerate(seq):
        add(buf, echo(instrument(note, dur), 0.11, 0.15, 2), i * step, 1.0, pan=-0.16 + 0.1 * i)
    return one_shot(buf)


def impact(dur: float = 0.35, pitch: float = 90.0, metallic: float = 0.5) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    low = np.sin(2 * np.pi * pitch * t) * np.exp(-t * 11.0)
    ring = np.sin(2 * np.pi * (430 + 170 * metallic) * t) * np.exp(-t * 8.0)
    noise = high_noise(dur) * np.exp(-t * 18.0)
    return one_shot(stereo(low * 0.55 + ring * 0.26 + noise * (0.26 + metallic * 0.2)), 0.9)


def wind_loop(dur: float, strength: float, airy: float = 0.6) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    body = smooth_noise(dur, 7.0 - 4.0 * strength)
    air = high_noise(dur) * airy
    pulse = 0.72 + 0.18 * np.sin(2 * np.pi * 0.37 * t) + 0.1 * np.sin(2 * np.pi * 0.11 * t + 1.2)
    mono = (body * 1.4 + air * 0.13) * pulse * (0.25 + 0.35 * strength)
    left = mono + smooth_noise(dur, 11.0) * 0.035
    right = mono + smooth_noise(dur, 9.0) * 0.035
    return seamless(np.column_stack((left, right)), 0.4, 0.65)


def mechanical_loop(dur: float, speed: float, hum_note: float = 43.0) -> np.ndarray:
    n = int(dur * SR)
    buf = np.zeros((n, 2))
    t = np.arange(n) / SR
    hum = 0.08 * np.sin(2 * np.pi * midi(hum_note) * t)
    buf += stereo(hum)
    interval = 1.0 / speed
    count = int(dur / interval)
    for i in range(count):
        click_dur = 0.07
        tt = np.arange(int(click_dur * SR)) / SR
        click = (np.sin(2 * np.pi * (520 + (i % 3) * 80) * tt) + high_noise(click_dur) * 0.4) * np.exp(-tt * 38)
        add(buf, click, i * interval, 0.22, pan=-0.35 if i % 2 == 0 else 0.35)
    return seamless(buf, 0.25, 0.6)


def make_menu_bgm() -> np.ndarray:
    bpm = 80.0
    eighth = 60.0 / bpm / 2.0
    bar = eighth * 6.0
    bars = 16
    dur = bar * bars
    buf = np.zeros((int(dur * SR), 2))
    chords = [[50, 54, 57], [47, 50, 54], [43, 47, 50], [45, 49, 52]] * 4
    roots = [38, 35, 31, 33] * 4
    melody = [
        [62, 66, 69, 66, 64, 62], [59, 62, 66, 69, 66, 62],
        [67, 66, 62, 59, 62, 64], [61, 64, 69, 67, 66, 64],
        [62, 64, 66, 69, 71, 69], [66, 62, 59, 62, 66, 69],
        [67, 71, 69, 67, 66, 62], [64, 61, 64, 66, 69, 73],
    ] * 2
    for b in range(bars):
        start = b * bar
        for i, note in enumerate(chords[b]):
            add(buf, pad(note, bar + 0.25), start, 0.9, pan=(i - 1) * 0.25, wrap=True)
        add(buf, bass(roots[b], bar * 0.95), start, 0.8, pan=-0.05, wrap=True)
        for e, note in enumerate(melody[b]):
            if e in (1, 4) and b % 4 == 2:
                continue
            add(buf, echo(celesta(note, eighth * 1.7), 0.15, 0.16, 2), start + e * eighth, 0.95,
                pan=-0.22 + 0.09 * e, wrap=True)
        for e in range(6):
            tick = impact(0.045, 920, 0.15)[:, 0]
            add(buf, tick, start + e * eighth, 0.035 if e not in (0, 3) else 0.06,
                pan=-0.5 if e % 2 == 0 else 0.5, wrap=True)
    return seamless(buf, 0.4, 0.72)


def make_level_bgm() -> np.ndarray:
    bpm = 105.0
    beat = 60.0 / bpm
    bar = beat * 4.0
    bars = 16
    dur = bar * bars
    buf = np.zeros((int(dur * SR), 2))
    chords = [[50, 54, 57], [54, 57, 61], [47, 50, 54], [45, 49, 52]] * 4
    roots = [38, 42, 35, 33] * 4
    phrase = [62, 66, 69, 71, 69, 66, 64, 62, 64, 66, 69, 73, 71, 69, 66, 64]
    for b in range(bars):
        start = b * bar
        for i, note in enumerate(chords[b]):
            add(buf, pad(note, bar + 0.18), start, 0.48, pan=(i - 1) * 0.32, wrap=True)
        add(buf, bass(roots[b], beat * 0.82), start, 0.9, pan=-0.1, wrap=True)
        add(buf, bass(roots[b] + 7, beat * 0.7), start + beat * 2, 0.65, pan=0.1, wrap=True)
        arp = [chords[b][0] + 12, chords[b][1] + 12, chords[b][2] + 12, chords[b][1] + 12] * 2
        for i, note in enumerate(arp):
            add(buf, pluck(note, beat * 0.72), start + i * beat * 0.5, 0.78,
                pan=-0.35 + (i % 4) * 0.22, wrap=True)
        if b % 2 == 0:
            note = phrase[b]
            add(buf, echo(flute(note, beat * 2.7), 0.18, 0.12, 2), start + beat * 0.5, 0.82, pan=0.18, wrap=True)
        for q in range(4):
            click = impact(0.055, 210 if q in (0, 2) else 330, 0.22)[:, 0]
            add(buf, click, start + q * beat, 0.055 if q in (0, 2) else 0.035,
                pan=-0.45 if q % 2 == 0 else 0.45, wrap=True)
    return seamless(buf, 0.4, 0.74)


def make_all(root: Path):
    # BGM and musical stingers
    write_wav(root, "BGM/BGM_Menu_StarlitDeparture_Loop.wav", make_menu_bgm(), "BGM", True, -10, 0.0, "StartMenu场景循环")
    write_wav(root, "BGM/BGM_Level_CloudwayCourier_Loop.wav", make_level_bgm(), "BGM", True, -11, 0.0, "SampleScene关卡探索循环")
    write_wav(root, "BGM/MUS_Stinger_DeliveryComplete.wav", tonal_sfx([62, 66, 69, 74], 0.12, 0.9), "BGM", False, -4, 0.0, "邮箱进入Delivered时")
    write_wav(root, "BGM/MUS_Stinger_GameOver.wav", tonal_sfx([62, 59, 55, 50], 0.16, 1.1, descending=False), "BGM", False, -5, 0.0, "PlayerHealth触发Died时")

    # UI
    ui_items = [
        ("SFX_UI_Hover_01.wav", [76], 0.0, "按钮Highlighted/Selected"),
        ("SFX_UI_Confirm_01.wav", [69, 76], 0.07, "Button.OnClick确认"),
        ("SFX_UI_Back_01.wav", [67, 62], 0.08, "返回按钮或Cancel"),
        ("SFX_UI_SettingsOpen_01.wav", [62, 66, 69], 0.055, "打开SettingsPanel"),
        ("SFX_UI_SettingsClose_01.wav", [69, 66, 62], 0.055, "关闭SettingsPanel"),
        ("SFX_UI_SliderTick_01.wav", [81], 0.0, "Slider跨越刻度时"),
        ("SFX_UI_DropdownOpen_01.wav", [64, 69], 0.055, "展开ResolutionDropdown"),
        ("SFX_UI_Pause_01.wav", [66, 62], 0.12, "PauseGame"),
        ("SFX_UI_Resume_01.wav", [62, 66], 0.12, "ResumeGame"),
        ("SFX_UI_Invalid_01.wav", [48, 47], 0.08, "无效操作"),
    ]
    for name, notes, step, trigger in ui_items:
        snd = tonal_sfx(notes, step, 0.32 if len(notes) == 1 else 0.42)
        write_wav(root, f"SFX/UI/{name}", snd, "UI", False, -7, 0.0, trigger)

    # Player movement
    for i in range(4):
        dur = 0.16
        n = int(dur * SR)
        t = np.arange(n) / SR
        thump = np.sin(2 * np.pi * (105 + i * 7) * t) * np.exp(-t * 28)
        cloth = smooth_noise(dur, 2.5) * np.exp(-t * 24)
        snd = one_shot(stereo(thump * 0.5 + cloth * 0.34), 0.72)
        write_wav(root, f"SFX/Player/SFX_Player_Footstep_Wood_{i+1:02d}.wav", snd, "Player", False, -10, 0.1, "Player移动脚步随机播放")
    jump = tonal_sfx([57, 62, 66], 0.045, 0.36, instrument=pluck)
    write_wav(root, "SFX/Player/SFX_Player_Jump_01.wav", jump, "Player", False, -6, 0.05, "StartJump")
    write_wav(root, "SFX/Player/SFX_Player_LandLight_01.wav", impact(0.24, 105, 0.15), "Player", False, -8, 0.1, "轻落地")
    write_wav(root, "SFX/Player/SFX_Player_LandHeavy_01.wav", impact(0.42, 72, 0.3), "Player", False, -5, 0.1, "高速落地")

    glide_start = tonal_sfx([62, 69], 0.09, 0.5, instrument=flute)
    write_wav(root, "SFX/Player/SFX_Player_GlideStart_01.wav", glide_start, "Player", False, -6, 0.05, "GlideStateChanged为true")
    write_wav(root, "SFX/Player/SFX_Player_Glide_Loop.wav", wind_loop(5.0, 0.42, 0.78), "Player", True, -14, 0.1, "滑翔持续期间循环")
    write_wav(root, "SFX/Player/SFX_Player_GlideEnd_01.wav", tonal_sfx([69, 62], 0.08, 0.45, instrument=flute), "Player", False, -8, 0.05, "主动结束或落地结束滑翔")
    empty = mix_sounds(
        (tonal_sfx([64, 59, 52], 0.08, 0.5, instrument=celesta), 1.0),
        (impact(0.5, 68, 0.12), 0.22),
    )
    write_wav(root, "SFX/Player/SFX_Player_GlideEnergyEmpty_01.wav", one_shot(empty), "Player", False, -5, 0.05, "滑翔能量耗尽")
    write_wav(root, "SFX/Player/SFX_Player_Hurt_01.wav", impact(0.38, 92, 0.58), "Player", False, -3, 0.05, "TakeDamage成功")
    write_wav(root, "SFX/Player/SFX_Player_Hurt_02.wav", impact(0.34, 108, 0.48), "Player", False, -3, 0.05, "TakeDamage随机变体")
    death = mix_sounds(
        (impact(0.85, 58, 0.62), 1.0),
        (tonal_sfx([57, 52, 45], 0.13, 0.65), 0.42),
    )
    write_wav(root, "SFX/Player/SFX_Player_Death_01.wav", one_shot(death), "Player", False, -2, 0.0, "PlayerHealth.Died")

    # Collectible and interaction
    for i, root_note in enumerate((74, 76, 78, 81), 1):
        collect = tonal_sfx([root_note, root_note + 4, root_note + 7], 0.055, 0.48)
        write_wav(root, f"SFX/Collectible/SFX_EnergyShard_Collect_{i:02d}.wav", collect, "Collectible", False, -5, 0.1, "EnergyShard收集，连续收集按序播放")
    write_wav(root, "SFX/Interaction/SFX_Interact_Available_01.wav", tonal_sfx([72], 0.0, 0.35), "Interaction", False, -10, 0.0, "CurrentTarget由空变为有效对象")
    write_wav(root, "SFX/Interaction/SFX_Guide_Greet_01.wav", tonal_sfx([55, 59, 62], 0.1, 0.55, instrument=flute), "Interaction", False, -6, 0.35, "Guide播放Greet")
    for i, notes in enumerate(([50, 55], [52, 57], [48, 53], [55, 59]), 1):
        write_wav(root, f"SFX/Interaction/SFX_Guide_Speak_{i:02d}.wav", tonal_sfx(list(notes), 0.08, 0.42, instrument=flute), "Interaction", False, -9, 0.35, "Guide每句对话随机播放")
    write_wav(root, "SFX/Interaction/SFX_Mailbox_DeliverStart_01.wav", impact(0.35, 150, 0.32), "Interaction", False, -7, 0.45, "Player触发Deliver")
    write_wav(root, "SFX/Interaction/SFX_Mailbox_Mechanism_01.wav", impact(0.65, 85, 0.82), "Interaction", False, -5, 0.55, "Mailbox进入Delivering")
    paper = smooth_noise(0.45, 1.2) * np.sin(np.linspace(0, np.pi, int(0.45 * SR)))
    write_wav(root, "SFX/Interaction/SFX_Mailbox_LetterInsert_01.wav", one_shot(stereo(paper), 0.7), "Interaction", False, -8, 0.45, "信件投入动画中段")
    complete = tonal_sfx([62, 66, 69, 74], 0.09, 0.72)
    write_wav(root, "SFX/Interaction/SFX_Mailbox_Complete_01.wav", complete, "Interaction", False, -3, 0.35, "Mailbox进入Delivered")

    # Automaton Bird
    write_wav(root, "SFX/Enemy/SFX_AutomatonBird_Patrol_Loop.wav", mechanical_loop(4.0, 5.0, 45), "Enemy", True, -15, 0.8, "Patrol状态循环")
    alert = mix_sounds(
        (tonal_sfx([76, 83], 0.075, 0.55), 1.0),
        (impact(0.55, 240, 0.85), 0.28),
    )
    write_wav(root, "SFX/Enemy/SFX_AutomatonBird_Alert_01.wav", one_shot(alert), "Enemy", False, -2, 0.75, "进入Alert状态")
    write_wav(root, "SFX/Enemy/SFX_AutomatonBird_Chase_Loop.wav", mechanical_loop(3.0, 8.0, 43), "Enemy", True, -11, 0.8, "Chase状态循环")
    charge = tonal_sfx([50, 57, 62, 69], 0.07, 0.55, instrument=pluck)
    write_wav(root, "SFX/Enemy/SFX_AutomatonBird_AttackCharge_01.wav", charge, "Enemy", False, -4, 0.8, "进入Attack并锁定位置")
    dash = wind_loop(0.7, 0.95, 0.9)
    dash *= np.linspace(0, 1, len(dash))[:, None] * np.linspace(1, 0, len(dash))[:, None] * 3.0
    write_wav(root, "SFX/Enemy/SFX_AutomatonBird_AttackDash_01.wav", one_shot(dash, 0.9), "Enemy", False, -3, 0.8, "Attack直线位移")
    write_wav(root, "SFX/Enemy/SFX_AutomatonBird_AttackHit_01.wav", impact(0.4, 72, 0.95), "Enemy", False, -1, 0.8, "Attack Collider开启")
    write_wav(root, "SFX/Enemy/SFX_AutomatonBird_Cooldown_01.wav", tonal_sfx([57, 52], 0.1, 0.45, instrument=pluck), "Enemy", False, -9, 0.7, "攻击结束进入冷却")

    # Hazards: Spike, Vent, BlowMachine, Fan
    write_wav(root, "SFX/Hazards/Spike/SFX_Spike_Extend_01.wav", impact(0.38, 130, 0.9), "Hazards", False, -3, 0.75, "Spike Extend")
    write_wav(root, "SFX/Hazards/Spike/SFX_Spike_Active_Loop.wav", mechanical_loop(2.0, 3.0, 38), "Hazards", True, -17, 0.75, "Spike Active持续")
    write_wav(root, "SFX/Hazards/Spike/SFX_Spike_Retract_01.wav", impact(0.46, 95, 0.72), "Hazards", False, -6, 0.75, "Spike Retract")
    write_wav(root, "SFX/Hazards/Vent/SFX_Vent_Extend_01.wav", one_shot(wind_loop(0.55, 0.7), 0.82), "Hazards", False, -5, 0.85, "Vent Extend")
    write_wav(root, "SFX/Hazards/Vent/SFX_Vent_Active_Loop.wav", wind_loop(3.0, 0.86), "Hazards", True, -9, 0.85, "Vent Active循环")
    retract_wind = wind_loop(0.65, 0.65)
    retract_wind *= np.linspace(1, 0, len(retract_wind))[:, None]
    write_wav(root, "SFX/Hazards/Vent/SFX_Vent_Retract_01.wav", one_shot(retract_wind, 0.78), "Hazards", False, -7, 0.85, "Vent Retract")
    write_wav(root, "SFX/Hazards/BlowMachine/SFX_BlowMachine_WeakWind_Loop.wav", wind_loop(4.0, 0.48), "Hazards", True, -13, 0.85, "小风状态循环")
    write_wav(root, "SFX/Hazards/BlowMachine/SFX_BlowMachine_ShiftToHeavy_01.wav", tonal_sfx([45, 52, 57], 0.09, 0.65, instrument=pluck), "Hazards", False, -4, 0.75, "切换到大风")
    write_wav(root, "SFX/Hazards/BlowMachine/SFX_BlowMachine_HeavyWind_Loop.wav", wind_loop(4.0, 1.0), "Hazards", True, -8, 0.9, "大风状态循环")
    lift = tonal_sfx([57, 64, 69], 0.045, 0.4, instrument=flute)
    write_wav(root, "SFX/Hazards/BlowMachine/SFX_BlowMachine_PlayerLift_01.wav", lift, "Hazards", False, -7, 0.15, "玩家进入大风区域")
    write_wav(root, "SFX/Hazards/Fan/SFX_Fan_Start_01.wav", tonal_sfx([45, 52], 0.1, 0.55, instrument=pluck), "Hazards", False, -10, 0.75, "Fan开始转动")
    write_wav(root, "SFX/Hazards/Fan/SFX_Fan_Active_Loop.wav", mechanical_loop(3.0, 6.0, 40), "Hazards", True, -17, 0.75, "Fan Active背景循环")
    write_wav(root, "SFX/Hazards/Fan/SFX_Fan_Stop_01.wav", tonal_sfx([52, 45], 0.1, 0.55, instrument=pluck), "Hazards", False, -12, 0.75, "Fan停止")

    # Environment ambience
    write_wav(root, "SFX/Environment/AMB_WindHighAltitude_Loop.wav", wind_loop(12.0, 0.36, 0.92), "Environment", True, -22, 0.0, "关卡全局高空风环境")
    write_wav(root, "SFX/Environment/AMB_DistantMachinery_Loop.wav", mechanical_loop(10.0, 1.4, 33), "Environment", True, -24, 0.65, "远处机械区域")
    crystal = np.zeros((int(10.0 * SR), 2))
    for i, note in enumerate((81, 86, 88, 93, 83, 90)):
        add(crystal, echo(celesta(note, 1.4), 0.22, 0.22, 3), i * 1.55, 0.34, pan=-0.6 + i * 0.24, wrap=True)
    write_wav(root, "SFX/Environment/AMB_CrystalField_Loop.wav", seamless(crystal, 0.35, 0.55), "Environment", True, -20, 0.65, "EnergyShard密集区域")
    town = mechanical_loop(10.0, 2.2, 36) * 0.7
    for start, note in ((1.2, 62), (4.8, 67), (8.1, 64)):
        add(town, echo(celesta(note, 1.0), 0.18, 0.16, 2), start, 0.25, pan=0.25, wrap=True)
    write_wav(root, "SFX/Environment/AMB_TownWorkshop_Loop.wav", seamless(town, 0.35, 0.58), "Environment", True, -22, 0.55, "城镇工坊背景")

    # Catalog and naming notes
    catalog_path = root / "Audio_Catalog.csv"
    with catalog_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["File", "Category", "Loop", "RecommendedVolumeDb", "SpatialBlend", "SuggestedTrigger"])
        for item in CATALOG:
            writer.writerow([
                item.relative_path,
                item.category,
                "Yes" if item.loop else "No",
                item.volume_db,
                item.spatial_blend,
                item.trigger,
            ])

    readme = """# 《星跃邮差》音频资源命名与导入说明

采样规格：48 kHz、16-bit PCM、Stereo WAV。

命名规则：
- `BGM_`：可循环背景音乐。
- `MUS_Stinger_`：非循环音乐短句。
- `SFX_`：一次性或循环音效。
- `AMB_`：环境循环音。
- `_Loop`：必须在 Unity AudioSource 中勾选 Loop。
- `_01`、`_02`：同类随机变体，不表示播放顺序。

Unity导入建议：
- BGM/环境循环：Load Type 使用 Streaming 或 Compressed In Memory；勾选 Loop 的是 AudioSource，不是导入器。
- 短音效：Load Type 使用 Decompress On Load。
- UI、BGM、玩家关键反馈使用 Spatial Blend=0；场景机关与敌人按目录清单设置空间混合。
- 表格中的 RecommendedVolumeDb 是 AudioMixer 起始参考值，需要在实际场景中复听后微调。
- 本资源包为程序化原创合成素材，未使用第三方录音或受版权限制的音乐片段。
"""
    (root / "README_AudioNaming.md").write_text(readme, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(args.output)
    root.mkdir(parents=True, exist_ok=True)
    make_all(root)
    print(f"generated={len(CATALOG)} root={root}")


if __name__ == "__main__":
    main()
