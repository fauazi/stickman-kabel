#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Stickman Kabel — versi Python (pygame)
=======================================
Port desktop dari game Stickman Kabel (versi web/APK).
Terbang pakai kabel seperti Fanny: bidik pakai mouse, tahan klik kiri,
lepas untuk menembak kabel ke gedung/titik jangkar. Rantai sampai
3 kabel sekaligus, tebas monster, lawan bos, kumpulkan gold & fragment,
beli skin/kabel/perlengkapan di toko.

Cara main:
    pip install pygame
    python stickman_kabel.py

Kontrol:
    Mouse          : membidik
    Tahan klik kiri: garis bidik kabel muncul
    Lepas klik     : tembak kabel
    R              : ulang permainan
    M              : mute / unmute suara
    ESC            : kembali ke menu / keluar
    1-5, Q/W       : pilih mode & kesulitan di menu
    T              : buka toko (di menu)

Game ini fan-made, tidak berafiliasi dengan Mobile Legends / Moonton.
Lisensi MIT.
"""

import json
import math
import os
import random
import struct
import sys

try:
    import pygame
except ImportError:
    print("pygame belum terpasang. Jalankan:  pip install pygame")
    sys.exit(1)

# ----------------------------------------------------------------------------
# Konstanta
# ----------------------------------------------------------------------------
W, H = 960, 540
FPS = 60
GRAVITY = 1500.0
GROUND_Y = H - 56
SAVE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "stickman_kabel_save.json")

# Warna
BG_TOP = (10, 14, 34)
BG_BOT = (24, 16, 48)
BUILDING = (22, 28, 52)
BUILDING_EDGE = (44, 58, 96)
WINDOW_ON = (255, 214, 120)
TEAL = (45, 226, 200)
CORAL = (255, 107, 107)
GOLD = (255, 200, 60)
WHITE = (245, 248, 255)
GRAY = (150, 160, 185)
DARK = (12, 14, 26)
RED = (255, 70, 70)
GREEN = (90, 230, 140)
PURPLE = (190, 110, 255)
ORANGE = (255, 150, 60)

MODES = [
    ("timer",    "Timer 60 Detik",   "Skor tertinggi sebelum waktu habis"),
    ("endless",  "Tanpa Henti",      "3 nyawa, bertahan selama mungkin"),
    ("combo",    "Tantangan Combo",  "Capai target combo tanpa jatuh"),
    ("tower",    "Menara",           "Naik lantai, bos tiap lantai 5"),
    ("practice", "Latihan Bebas",    "Energi tak terbatas, monster jinak"),
]

DIFFS = [
    ("mudah",  "Mudah",  dict(time=75, mon_speed=0.6, mon_dmg=8,  energy_cost=0.75,
                              regen=1.4, score_mul=0.75, combo_target=6,  shoot=False)),
    ("normal", "Normal", dict(time=60, mon_speed=1.0, mon_dmg=12, energy_cost=1.0,
                              regen=1.0, score_mul=1.0,  combo_target=8,  shoot=True)),
    ("sulit",  "Sulit",  dict(time=60, mon_speed=1.6, mon_dmg=16, energy_cost=1.2,
                              regen=0.8, score_mul=1.5,  combo_target=10, shoot=True)),
    ("pro",    "Pro",    dict(time=45, mon_speed=2.2, mon_dmg=20, energy_cost=1.4,
                              regen=0.65, score_mul=2.5, combo_target=12, shoot=True)),
]

SKINS = [
    # id, nama, harga gold, warna badan, warna syal, warna pedang, aksesori
    ("klasik", "Klasik",      0,   WHITE,          CORAL,  (200, 215, 235), None),
    ("ninja",  "Ninja",       100, (60, 64, 84),   RED,    (220, 230, 245), "ikat"),
    ("es",     "Es",          200, (170, 230, 255), WHITE, (190, 240, 255), "tanduk"),
    ("api",    "Api",         350, (255, 170, 90),  RED,    ORANGE,          "api"),
    ("neon",   "Neon Cyber",  500, TEAL,           PURPLE, TEAL,            "visor"),
    ("emas",   "Emas",        800, GOLD,           (255, 240, 190), GOLD,     "mahkota"),
]

CABLES = [
    # id, nama, harga, biaya energi x, tarikan x, jangkauan, warna, efek
    ("standar", "Kabel Standar", 0,   1.0,  1.0,  520, WHITE,  None),
    ("hemat",   "Kabel Hemat",   120, 0.55, 0.9,  520, GREEN,  None),
    ("cepat",   "Kabel Cepat",   250, 1.25, 1.38, 520, TEAL,   None),
    ("panjang", "Kabel Panjang", 350, 1.1,  1.0,  640, (140, 190, 255), None),
    ("listrik", "Kabel Listrik", 500, 1.15, 1.05, 540, (255, 240, 120), "listrik"),
    ("api",     "Kabel Api",     650, 1.15, 1.05, 540, ORANGE, "api"),
]

EQUIPMENT = {
    # slot: [(nama, harga, stat...)]
    "helm":  [("Helm Kulit", 100, 15), ("Helm Besi", 300, 35), ("Helm Emas", 700, 70)],
    "cape":  [("Jubah Kain", 100, 0.15), ("Jubah Sutra", 300, 0.30), ("Jubah Raja", 700, 0.55)],
    "armor": [("Armor Kulit", 100, 0.10), ("Armor Besi", 300, 0.20), ("Armor Emas", 700, 0.35)],
}
SLOT_LABEL = {"helm": "Helm (+HP)", "cape": "Jubah (+regen & tarikan)",
              "armor": "Armor (kurangi damage)"}
FRAG_NEED = {"helm": 5, "cape": 5, "armor": 5, "skin": 8, "kabel": 8}
FRAG_COLOR = {"helm": (255, 180, 90), "cape": PURPLE, "armor": (160, 200, 255),
              "skin": CORAL, "kabel": TEAL}

UPGRADES = [
    ("hp",     "HP Maks +20",        80),
    ("energi", "Energi Maks +15",    80),
    ("pedang", "Pedang +0,5 damage", 100),
    ("irit",   "Kabel lebih irit",   100),
    ("magnet", "Magnet gold",        90),
]
UPGRADE_MAX = 5


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


# ----------------------------------------------------------------------------
# Suara prosedural (tone sederhana, aman kalau audio tidak ada)
# ----------------------------------------------------------------------------
class SoundBank:
    def __init__(self):
        self.ok = False
        self.muted = False
        self.sounds = {}
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.ok = True
            self.sounds = {
                "cable": self._tone(880, 0.08, 0.25, slide=1400),
                "miss": self._tone(220, 0.10, 0.20, slide=140),
                "slash": self._tone(1200, 0.07, 0.30, slide=500),
                "hurt": self._tone(160, 0.18, 0.40, slide=80),
                "gold": self._tone(1560, 0.06, 0.18, slide=2100),
                "level": self._tone(660, 0.22, 0.30, slide=1320),
                "boss": self._tone(110, 0.45, 0.45, slide=70),
                "win": self._tone(784, 0.35, 0.30, slide=1175),
                "lose": self._tone(392, 0.40, 0.30, slide=196),
            }
        except Exception:
            self.ok = False

    def _tone(self, freq, dur, vol, slide=None):
        rate = 22050
        n = int(rate * dur)
        frames = bytearray()
        for i in range(n):
            t = i / rate
            f = freq if slide is None else freq + (slide - freq) * (i / max(1, n))
            env = 1.0 - (i / n)
            val = int(32767 * vol * env * math.sin(2 * math.pi * f * t))
            frames += struct.pack("<h", clamp(val, -32767, 32767))
        return pygame.mixer.Sound(buffer=bytes(frames))

    def play(self, name):
        if self.ok and not self.muted and name in self.sounds:
            try:
                self.sounds[name].play()
            except Exception:
                pass


# ----------------------------------------------------------------------------
# Data simpan (gold, skin, toko, rekor)
# ----------------------------------------------------------------------------
def default_save():
    return {
        "gold": 0,
        "skins": ["klasik"],
        "skin": "klasik",
        "cables": ["standar"],
        "cable": "standar",
        "equipment": {"helm": 0, "cape": 0, "armor": 0},   # tier terpasang 0..3
        "equipment_owned": {"helm": 0, "cape": 0, "armor": 0},
        "upgrades": {u[0]: 0 for u in UPGRADES},
        "fragments": {k: 0 for k in FRAG_NEED},
        "best_tower": 0,
        "best_score": 0,
        "muted": False,
    }


def load_save():
    data = default_save()
    try:
        with open(SAVE_PATH, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        for k, v in loaded.items():
            if isinstance(v, dict) and isinstance(data.get(k), dict):
                data[k].update(v)
            else:
                data[k] = v
    except Exception:
        pass
    return data


def store_save(data):
    try:
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
    except Exception:
        pass


def skin_by_id(sid):
    for s in SKINS:
        if s[0] == sid:
            return s
    return SKINS[0]


def cable_by_id(cid):
    for c in CABLES:
        if c[0] == cid:
            return c
    return CABLES[0]


# ----------------------------------------------------------------------------
# Entitas
# ----------------------------------------------------------------------------
class Cable:
    __slots__ = ("x", "y", "ttl", "color")

    def __init__(self, x, y, color):
        self.x, self.y = x, y
        self.ttl = 1.1
        self.color = color


class Monster:
    __slots__ = ("x", "y", "vx", "vy", "kind", "hp", "max_hp", "r", "t",
                 "state", "state_t", "shoot_t", "flash", "boss", "name")

    def __init__(self, x, y, kind, hp, speed_mul, boss=False):
        self.x, self.y = x, y
        self.kind = kind                # normal | dasher | shooter | boss
        self.boss = boss
        self.name = "RAJA ROOFTOP" if boss else ""
        self.hp = self.max_hp = hp
        self.r = 46 if boss else 22
        self.vx = random.choice([-1, 1]) * random.uniform(30, 70) * speed_mul
        self.vy = random.uniform(-30, 30) * speed_mul
        self.t = random.uniform(0, 6.28)
        self.state = "idle"             # idle | telegraph | dash
        self.state_t = random.uniform(1.2, 2.6)
        self.shoot_t = random.uniform(1.4, 2.6)
        self.flash = 0.0


class Projectile:
    __slots__ = ("x", "y", "vx", "vy", "r")

    def __init__(self, x, y, vx, vy):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.r = 6


class Pickup:
    __slots__ = ("x", "y", "vx", "vy", "kind", "amount", "t")

    def __init__(self, x, y, kind, amount=1):
        self.x, self.y = x, y
        self.vx = random.uniform(-60, 60)
        self.vy = random.uniform(-140, -60)
        self.kind = kind                # gold | fragment:<slot>
        self.amount = amount
        self.t = 0.0


class Particle:
    __slots__ = ("x", "y", "vx", "vy", "ttl", "color", "size")

    def __init__(self, x, y, color, speed=180, ttl=0.45, size=3):
        ang = random.uniform(0, 6.283)
        sp = random.uniform(speed * 0.3, speed)
        self.x, self.y = x, y
        self.vx, self.vy = math.cos(ang) * sp, math.sin(ang) * sp
        self.ttl = ttl
        self.color = color
        self.size = size


class FloatText:
    __slots__ = ("x", "y", "text", "color", "ttl")

    def __init__(self, x, y, text, color):
        self.x, self.y, self.text, self.color = x, y, text, color
        self.ttl = 1.0


# ----------------------------------------------------------------------------
# Game utama
# ----------------------------------------------------------------------------
class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.save = load_save()
        self.sound = SoundBank()
        self.sound.muted = bool(self.save.get("muted"))
        self.font_big = pygame.font.SysFont("arial", 44, bold=True)
        self.font_med = pygame.font.SysFont("arial", 24, bold=True)
        self.font_small = pygame.font.SysFont("arial", 17)
        self.font_tiny = pygame.font.SysFont("arial", 14)
        self.state = "menu"             # menu | shop | play | over
        self.mode_idx = 0
        self.diff_idx = 1
        self.shop_tab = "skin"
        self.message = ""
        self.message_t = 0.0
        self.buildings = self._make_buildings()
        self.anchors = self._make_anchors()
        self.reset_run()

    # -- arena ---------------------------------------------------------------
    def _make_buildings(self):
        rng = random.Random(42)
        out, x = [], -20
        while x < W + 40:
            w = rng.randint(90, 150)
            h = rng.randint(120, 300)
            wins = [(rng.randint(8, max(9, w - 18)), rng.randint(12, max(13, h - 24)))
                    for _ in range(rng.randint(6, 14))]
            out.append((x, GROUND_Y - h, w, h, wins))
            x += w + rng.randint(14, 40)
        return out

    def _make_anchors(self):
        pts = []
        for (x, y, w, h, _wins) in self.buildings:
            pts.append((x + w / 2, y - 6))
            pts.append((x + 8, y + 26))
            pts.append((x + w - 8, y + 26))
        for i in range(5):
            pts.append((110 + i * 185, 78 + (i % 2) * 46))
        return pts

    # -- statistik turunan -----------------------------------------------------
    def max_hp(self):
        helm_tier = self.save["equipment"]["helm"]
        helm_bonus = EQUIPMENT["helm"][helm_tier - 1][2] if helm_tier else 0
        return 100 + 20 * self.save["upgrades"]["hp"] + helm_bonus + (self.level - 1) * 12

    def max_energy(self):
        return 100 + 15 * self.save["upgrades"]["energi"] + (self.level - 1) * 6

    def sword_damage(self):
        return 1.0 + 0.5 * self.save["upgrades"]["pedang"] + (self.level - 1) * 0.15

    def damage_reduction(self):
        tier = self.save["equipment"]["armor"]
        return EQUIPMENT["armor"][tier - 1][2] if tier else 0.0

    def cape_bonus(self):
        tier = self.save["equipment"]["cape"]
        return EQUIPMENT["cape"][tier - 1][2] if tier else 0.0

    # -- mulai run -------------------------------------------------------------
    def reset_run(self):
        self.px, self.py = W / 2, GROUND_Y - 30
        self.vx = self.vy = 0.0
        self.on_ground = True
        self.level = 1
        self.xp = 0
        self.xp_next = 60
        self.hp = self.max_hp()
        self.energy = self.max_energy()
        self.score = 0
        self.combo = 0
        self.best_combo = 0
        self.kills = 0
        self.gold_run = 0
        self.lives = 3
        self.floor = 1
        self.floor_kills = 0
        self.floor_target = 6
        self.wave = 1
        self.time_left = DIFFS[self.diff_idx][2]["time"]
        self.elapsed = 0.0
        self.cables = []
        self.monsters = []
        self.projectiles = []
        self.pickups = []
        self.particles = []
        self.floats = []
        self.aiming = False
        self.invuln = 0.0
        self.shake = 0.0
        self.hurt_flash = 0.0
        self.banner = ""
        self.banner_t = 0.0
        self.boss = None
        self.boss_spawned_at = -999
        self.spawn_t = 0.0
        self.over_title = ""
        self.over_lines = []
        self.won = False

    def start_run(self):
        self.reset_run()
        self.state = "play"
        for _ in range(3):
            self.spawn_monster()
        if self.mode() == "tower":
            self.show_banner("MENARA LANTAI 1")
        elif self.mode() == "combo":
            target = DIFFS[self.diff_idx][2]["combo_target"]
            self.show_banner("CAPAI COMBO x%d!" % target)

    def mode(self):
        return MODES[self.mode_idx][0]

    def diff(self):
        return DIFFS[self.diff_idx][2]

    def show_banner(self, text, dur=2.0):
        self.banner, self.banner_t = text, dur

    def flash_message(self, text):
        self.message, self.message_t = text, 2.2

    # -- spawn -----------------------------------------------------------------
    def monster_hp(self, kind):
        base = {"normal": 1, "dasher": 2, "shooter": 2}[kind]
        scale = 1 + (self.wave - 1) * 0.35 + (self.floor - 1) * 0.3
        if self.diff_idx >= 2:
            scale *= 1.3
        return max(1, round(base * scale))

    def spawn_monster(self, kind=None):
        if kind is None:
            r = random.random()
            if r < 0.55:
                kind = "normal"
            elif r < 0.8:
                kind = "dasher"
            else:
                kind = "shooter" if self.diff()["shoot"] else "normal"
        x = random.uniform(70, W - 70)
        y = random.uniform(90, 300)
        if dist((x, y), (self.px, self.py)) < 170:
            x = W - x
        self.monsters.append(Monster(x, y, kind, self.monster_hp(kind),
                                     self.diff()["mon_speed"]))

    def spawn_boss(self):
        hp = round((26 + self.floor * 4 + self.wave * 3) *
                   (1.0 + self.diff_idx * 0.35))
        boss = Monster(W / 2, 130, "boss", hp, self.diff()["mon_speed"] * 0.7,
                       boss=True)
        self.monsters.append(boss)
        self.boss = boss
        self.show_banner("⚠ BOS: RAJA ROOFTOP ⚠", 2.6)
        self.sound.play("boss")

    def maybe_spawn_boss(self):
        if self.boss is not None or self.mode() == "practice":
            return
        if self.mode() == "tower":
            if self.floor % 5 == 0 and self.boss_spawned_at != self.floor:
                self.boss_spawned_at = self.floor
                self.spawn_boss()
        elif self.kills > 0 and self.kills % 15 == 0 and \
                self.boss_spawned_at != self.kills:
            self.boss_spawned_at = self.kills
            self.spawn_boss()

    # -- kabel -------------------------------------------------------------------
    def aim_target(self, mx, my):
        """Titik nempel kabel terdekat searah bidikan mouse."""
        cable = cable_by_id(self.save["cable"])
        reach = cable[5]
        ang = math.atan2(my - self.py, mx - self.px)
        best, best_score = None, 1e9
        for (ax, ay) in self.anchors:
            d = dist((self.px, self.py), (ax, ay))
            if d > reach or d < 30:
                continue
            a2 = math.atan2(ay - self.py, ax - self.px)
            diff = abs((a2 - ang + math.pi) % (2 * math.pi) - math.pi)
            if diff > 0.62:
                continue
            score = diff * 400 + d * 0.25
            if score < best_score:
                best, best_score = (ax, ay), score
        return best

    def fire_cable(self, mx, my):
        target = self.aim_target(mx, my)
        cable = cable_by_id(self.save["cable"])
        practice = self.mode() == "practice"
        if target is None:
            if not practice:
                self.energy = max(0, self.energy - 5)
            self.sound.play("miss")
            self.floats.append(FloatText(self.px, self.py - 44, "meleset!", RED))
            return
        chained = len(self.cables) > 0 or not self.on_ground
        base = 12 if chained else 17
        cost = base * cable[3] * self.diff()["energy_cost"]
        cost *= 1.0 - 0.08 * self.save["upgrades"]["irit"]
        if not practice:
            if self.energy < cost * 0.5:
                self.floats.append(FloatText(self.px, self.py - 44,
                                             "energi habis!", RED))
                self.sound.play("miss")
                return
            self.energy = max(0, self.energy - cost)
        if len(self.cables) >= 3:
            self.cables.pop(0)
        self.cables.append(Cable(target[0], target[1], cable[6]))
        self.on_ground = False
        self.sound.play("cable")

    # -- pertarungan -------------------------------------------------------------
    def hurt_player(self, dmg, src_x):
        if self.invuln > 0 or self.mode() == "practice" or self.state != "play":
            return
        dmg = dmg * (1.0 - self.damage_reduction())
        self.hp -= dmg
        self.invuln = 0.9
        self.shake = 0.35
        self.hurt_flash = 0.35
        self.combo = 0
        self.vx += 320 if self.px >= src_x else -320
        self.vy = min(self.vy, -260)
        self.sound.play("hurt")
        self.floats.append(FloatText(self.px, self.py - 48,
                                     "-%d HP" % round(dmg), RED))
        if self.hp <= 0:
            self.hp = 0
            self.end_run(False, "KAMU TUMBANG!")

    def gain_xp(self, amount):
        self.xp += amount
        while self.xp >= self.xp_next:
            self.xp -= self.xp_next
            self.level += 1
            self.xp_next = int(self.xp_next * 1.45) + 20
            self.hp = min(self.max_hp(), self.hp + self.max_hp() * 0.3)
            self.energy = self.max_energy()
            self.show_banner("LEVEL UP! Lv %d" % self.level, 1.8)
            self.sound.play("level")
            for _ in range(26):
                self.particles.append(Particle(self.px, self.py, GOLD, 240, 0.7, 4))

    def kill_monster(self, m):
        self.kills += 1
        self.floor_kills += 1
        if not self.on_ground:
            self.combo += 1
            self.best_combo = max(self.best_combo, self.combo)
        mul = self.diff()["score_mul"]
        if m.boss:
            points, gold, xp = 1500, 150, 120
            self.boss = None
            self.hp = min(self.max_hp(), self.hp + self.max_hp() * 0.35)
            self.show_banner("BOS KALAH! +150 GOLD", 2.4)
            for i in range(5):
                slot = random.choice(list(FRAG_NEED.keys()))
                self.pickups.append(Pickup(m.x, m.y, "fragment:" + slot))
        else:
            points = 100 + 50 * max(0, self.combo - 1)
            gold = random.randint(6, 14) + (10 if m.kind != "normal" else 0)
            xp = 14 + (8 if m.kind != "normal" else 0)
            drop_chance = 0.42 if m.kind != "normal" else 0.25
            if random.random() < drop_chance:
                slot = random.choice(list(FRAG_NEED.keys()))
                self.pickups.append(Pickup(m.x, m.y, "fragment:" + slot))
        self.score += int(points * mul)
        self.energy = min(self.max_energy(), self.energy + 26)
        self.hp = min(self.max_hp(), self.hp + (6 if not m.boss else 0))
        self.pickups.append(Pickup(m.x, m.y, "gold", gold))
        self.floats.append(FloatText(m.x, m.y - 30, "+%d" % int(points * mul), GOLD))
        if self.combo >= 3:
            self.floats.append(FloatText(self.px, self.py - 56,
                                         "COMBO x%d" % self.combo, CORAL))
        for _ in range(18 if not m.boss else 46):
            self.particles.append(Particle(m.x, m.y,
                                           GOLD if m.boss else CORAL, 260, 0.55, 4))
        self.sound.play("slash")
        self.gain_xp(xp)
        self.maybe_spawn_boss()
        if self.mode() == "combo" and \
                self.best_combo >= self.diff()["combo_target"]:
            self.end_run(True, "COMBO TARGET TERCAPAI!")
        elif self.mode() == "tower":
            self.check_floor_clear()

    def check_floor_clear(self):
        if self.floor_kills < self.floor_target:
            return
        if self.floor % 5 == 0 and self.boss is not None:
            return
        reward = 30 + self.floor * 10
        self.save["gold"] += reward
        self.gold_run += reward
        self.floor += 1
        self.floor_kills = 0
        self.floor_target = 6 + self.floor
        self.hp = min(self.max_hp(), self.hp + self.max_hp() * 0.4)
        self.save["best_tower"] = max(self.save["best_tower"], self.floor)
        store_save(self.save)
        self.show_banner("LANTAI %d  (+%d gold)" % (self.floor, reward), 2.2)
        self.gain_xp(30)
        self.maybe_spawn_boss()

    def end_run(self, won, title):
        if self.state != "play":
            return
        self.won = won
        self.state = "over"
        self.over_title = title
        bonus = 0
        if won:
            bonus = 50
            self.save["gold"] += bonus
        self.save["best_score"] = max(self.save["best_score"], self.score)
        store_save(self.save)
        self.over_lines = [
            "Skor: %d   (terbaik: %d)" % (self.score, self.save["best_score"]),
            "Monster dibunuh: %d    Combo terbaik: x%d" % (self.kills, self.best_combo),
            "Level tercapai: %d    Gold didapat: %d%s" %
            (self.level, self.gold_run, "  (+50 bonus menang)" if bonus else ""),
        ]
        if self.mode() == "tower":
            self.over_lines.append("Lantai tertinggi: %d (rekor: %d)" %
                                   (self.floor, self.save["best_tower"]))
        self.sound.play("win" if won else "lose")

    # -- update ------------------------------------------------------------------
    def update(self, dt):
        if self.message_t > 0:
            self.message_t -= dt
        if self.state != "play":
            return
        self.elapsed += dt
        mode = self.mode()
        diff = self.diff()
        if self.banner_t > 0:
            self.banner_t -= dt
        self.invuln = max(0, self.invuln - dt)
        self.shake = max(0, self.shake - dt)
        self.hurt_flash = max(0, self.hurt_flash - dt)

        # timer / gelombang
        if mode in ("timer", "combo"):
            self.time_left -= dt
            if self.time_left <= 0:
                self.time_left = 0
                if mode == "timer":
                    self.end_run(True, "WAKTU HABIS!")
                else:
                    self.end_run(False, "WAKTU HABIS, COMBO KURANG!")
                return
        new_wave = 1 + int(self.elapsed // 20)
        if new_wave != self.wave:
            self.wave = new_wave
            if mode == "endless":
                self.show_banner("GELOMBANG %d" % self.wave, 1.6)

        # spawn monster
        self.spawn_t -= dt
        want = min(3 + self.wave + (self.floor // 2 if mode == "tower" else 0), 9)
        alive = len([m for m in self.monsters if not m.boss])
        if self.spawn_t <= 0 and alive < want:
            self.spawn_monster()
            self.spawn_t = max(0.5, 1.6 - self.wave * 0.12)

        # fisika pemain + tarikan kabel
        cable = cable_by_id(self.save["cable"])
        pull = 2600 * cable[4] * (1.0 + self.cape_bonus() * 0.5)
        self.vy += GRAVITY * dt
        alive_cables = []
        for i, c in enumerate(self.cables):
            c.ttl -= dt
            dx, dy = c.x - self.px, c.y - self.py
            d = max(1.0, math.hypot(dx, dy))
            strength = pull * (1.0 if i == 0 else 0.85 if i == 1 else 0.7)
            self.vx += dx / d * strength * dt
            self.vy += dy / d * strength * dt
            # efek kabel listrik/api ke monster dekat garis kabel
            if cable[7] in ("listrik", "api"):
                for m in list(self.monsters):
                    if self._point_line_dist(m.x, m.y, self.px, self.py, c.x, c.y) < 34:
                        m.hp -= 1.6 * dt
                        m.flash = 0.1
                        if m.hp <= 0 and m in self.monsters:
                            self.monsters.remove(m)
                            self.kill_monster(m)
            if c.ttl > 0 and d > 26:
                alive_cables.append(c)
        self.cables = alive_cables
        self.vx *= (1 - 0.12 * dt)
        self.vy *= (1 - 0.05 * dt)
        speed = math.hypot(self.vx, self.vy)
        if speed > 980:
            self.vx, self.vy = self.vx / speed * 980, self.vy / speed * 980
        self.px += self.vx * dt
        self.py += self.vy * dt
        if self.px < 24:
            self.px, self.vx = 24, abs(self.vx) * 0.55
        if self.px > W - 24:
            self.px, self.vx = W - 24, -abs(self.vx) * 0.55
        if self.py < 30:
            self.py, self.vy = 30, abs(self.vy) * 0.4

        # mendarat
        was_air = not self.on_ground
        if self.py >= GROUND_Y - 28:
            self.py = GROUND_Y - 28
            if was_air and self.vy > 120:
                self.combo = 0
                if mode == "endless":
                    self.lives -= 1
                    self.floats.append(FloatText(self.px, self.py - 52,
                                                 "NYAWA -1 (%d)" % self.lives, RED))
                    self.sound.play("hurt")
                    if self.lives <= 0:
                        self.end_run(False, "NYAWA HABIS!")
                        return
            self.vy = 0
            self.vx *= (1 - 6 * dt)
            self.on_ground = True
            self.cables = []
        else:
            self.on_ground = False

        # energi
        if mode == "practice":
            self.energy = self.max_energy()
        else:
            regen = (26 if self.on_ground else 7) * diff["regen"] * \
                    (1.0 + self.cape_bonus())
            self.energy = min(self.max_energy(), self.energy + regen * dt)

        self._update_monsters(dt)
        if self.state != "play":
            return
        self._update_projectiles(dt)
        self._update_pickups(dt)
        for p in self.particles:
            p.ttl -= dt
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.vy += 500 * dt
        self.particles = [p for p in self.particles if p.ttl > 0]
        for f in self.floats:
            f.ttl -= dt
            f.y -= 42 * dt
        self.floats = [f for f in self.floats if f.ttl > 0]

    @staticmethod
    def _point_line_dist(px, py, x1, y1, x2, y2):
        dx, dy = x2 - x1, y2 - y1
        length2 = dx * dx + dy * dy
        if length2 == 0:
            return math.hypot(px - x1, py - y1)
        t = clamp(((px - x1) * dx + (py - y1) * dy) / length2, 0, 1)
        return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))

    def _update_monsters(self, dt):
        diff = self.diff()
        speed = math.hypot(self.vx, self.vy)
        for m in list(self.monsters):
            m.t += dt
            m.flash = max(0, m.flash - dt)
            dx, dy = self.px - m.x, self.py - m.y
            d = max(1.0, math.hypot(dx, dy))

            if m.state == "telegraph":
                m.state_t -= dt
                if m.state_t <= 0:
                    m.state = "dash"
                    m.state_t = 0.45
                    dash_speed = (560 if m.boss else 480) * (0.7 + diff["mon_speed"] * 0.4)
                    m.vx, m.vy = dx / d * dash_speed, dy / d * dash_speed
            elif m.state == "dash":
                m.state_t -= dt
                if m.state_t <= 0:
                    m.state = "idle"
                    m.state_t = random.uniform(1.4, 2.8) / max(0.5, diff["mon_speed"])
            else:
                # melayang mengejar perlahan + goyang
                chase = (46 if m.boss else 62) * diff["mon_speed"]
                m.vx += (dx / d * chase - m.vx) * min(1, 1.6 * dt)
                m.vy += (dy / d * chase + math.sin(m.t * 3) * 40 - m.vy) * min(1, 1.6 * dt)
                m.state_t -= dt
                if m.kind in ("dasher", "boss") and m.state_t <= 0 and d < 460:
                    m.state = "telegraph"
                    m.state_t = 0.55 if not m.boss else 0.7
            m.x += m.vx * dt
            m.y += m.vy * dt
            m.x = clamp(m.x, 30, W - 30)
            m.y = clamp(m.y, 46, GROUND_Y - 40)

            # menembak
            if m.kind in ("shooter", "boss") and diff["shoot"]:
                m.shoot_t -= dt
                if m.shoot_t <= 0 and d < 560:
                    m.shoot_t = (2.6 if m.boss else 2.2) / max(0.6, diff["mon_speed"])
                    base_ang = math.atan2(dy, dx)
                    spreads = [-0.35, -0.18, 0, 0.18, 0.35] if m.boss else [0]
                    for off in spreads:
                        ang = base_ang + off
                        sp = 300 + diff["mon_speed"] * 60
                        self.projectiles.append(
                            Projectile(m.x, m.y, math.cos(ang) * sp, math.sin(ang) * sp))
            if m.boss and random.random() < dt * 0.12 and \
                    len(self.monsters) < 8:
                self.spawn_monster(random.choice(["normal", "dasher"]))

            # tabrakan dengan pemain
            if d < m.r + 20:
                if speed > 340 and not self.on_ground:
                    m.hp -= self.sword_damage()
                    m.flash = 0.15
                    self.vx *= 0.82
                    self.vy *= 0.82
                    if m.hp <= 0:
                        self.monsters.remove(m)
                        self.kill_monster(m)
                        if self.state != "play":
                            return
                    else:
                        self.floats.append(FloatText(m.x, m.y - m.r - 8,
                                                     "kena! HP %d" % math.ceil(m.hp),
                                                     WHITE))
                        self.sound.play("slash")
                        m.x -= dx / d * 46
                        m.y -= dy / d * 46
                elif m.state == "dash" or speed <= 340:
                    self.hurt_player(diff["mon_dmg"] * (1.6 if m.boss else 1.0), m.x)
                    m.x -= dx / d * 60
                    m.y -= dy / d * 60
                    m.state = "idle"
                    m.state_t = 1.2
                    if self.state != "play":
                        return

    def _update_projectiles(self, dt):
        for p in list(self.projectiles):
            p.x += p.vx * dt
            p.y += p.vy * dt
            if not (-20 < p.x < W + 20 and -20 < p.y < H + 20):
                self.projectiles.remove(p)
                continue
            if dist((p.x, p.y), (self.px, self.py)) < p.r + 17:
                self.projectiles.remove(p)
                self.hurt_player(self.diff()["mon_dmg"] * 0.8, p.x)
                if self.state != "play":
                    return

    def _update_pickups(self, dt):
        magnet = 90 + 45 * self.save["upgrades"]["magnet"]
        for pk in list(self.pickups):
            pk.t += dt
            d = dist((pk.x, pk.y), (self.px, self.py))
            if d < magnet or pk.t > 1.6:
                pull = 620
                pk.vx += (self.px - pk.x) / max(1, d) * pull * dt * 3
                pk.vy += (self.py - pk.y) / max(1, d) * pull * dt * 3
            else:
                pk.vy += 420 * dt
                pk.vx *= (1 - 2 * dt)
            pk.x += pk.vx * dt
            pk.y += pk.vy * dt
            if d < 30:
                self.pickups.remove(pk)
                if pk.kind == "gold":
                    self.save["gold"] += pk.amount
                    self.gold_run += pk.amount
                    self.floats.append(FloatText(self.px, self.py - 40,
                                                 "+%d gold" % pk.amount, GOLD))
                    self.sound.play("gold")
                else:
                    slot = pk.kind.split(":", 1)[1]
                    self.save["fragments"][slot] += pk.amount
                    self.floats.append(FloatText(
                        self.px, self.py - 40,
                        "fragment %s (%d/%d)" % (slot, self.save["fragments"][slot],
                                                 FRAG_NEED[slot]),
                        FRAG_COLOR[slot]))
                store_save(self.save)

    # -- gambar ------------------------------------------------------------------
    def text(self, s, font, color, x, y, center=False):
        surf = font.render(s, True, color)
        rect = surf.get_rect()
        if center:
            rect.center = (x, y)
        else:
            rect.topleft = (x, y)
        self.screen.blit(surf, rect)
        return rect

    def bar(self, x, y, w, h, frac, color, label=""):
        pygame.draw.rect(self.screen, (30, 36, 58), (x, y, w, h), border_radius=5)
        fw = int(w * clamp(frac, 0, 1))
        if fw > 0:
            pygame.draw.rect(self.screen, color, (x, y, fw, h), border_radius=5)
        pygame.draw.rect(self.screen, (90, 105, 145), (x, y, w, h), 1, border_radius=5)
        if label:
            self.text(label, self.font_tiny, WHITE, x + 6, y + h / 2 - 8)

    def draw_background(self):
        for i in range(24):
            t = i / 23
            color = tuple(int(BG_TOP[j] + (BG_BOT[j] - BG_TOP[j]) * t) for j in range(3))
            pygame.draw.rect(self.screen, color, (0, i * H // 24, W, H // 24 + 1))
        # bulan + bintang
        pygame.draw.circle(self.screen, (240, 240, 210), (856, 74), 30)
        pygame.draw.circle(self.screen, BG_TOP, (842, 64), 26)
        rng = random.Random(7)
        for _ in range(70):
            pygame.draw.circle(self.screen, (200, 210, 240),
                               (rng.randint(0, W), rng.randint(0, 260)), 1)
        # gedung
        for (x, y, w, h, wins) in self.buildings:
            pygame.draw.rect(self.screen, BUILDING, (x, y, w, h))
            pygame.draw.rect(self.screen, BUILDING_EDGE, (x, y, w, 3))
            for (wx, wy) in wins:
                pygame.draw.rect(self.screen, WINDOW_ON, (x + wx, y + wy, 7, 9))
        # titik jangkar
        for (ax, ay) in self.anchors:
            pygame.draw.circle(self.screen, GOLD, (int(ax), int(ay)), 5)
            pygame.draw.circle(self.screen, WHITE, (int(ax), int(ay)), 2)
        # tanah
        pygame.draw.rect(self.screen, (16, 20, 38), (0, GROUND_Y, W, H - GROUND_Y))
        pygame.draw.rect(self.screen, TEAL, (0, GROUND_Y, W, 3))

    def draw_stickman(self, x, y, scale=1.0, preview=False):
        skin = skin_by_id(self.save["skin"])
        _sid, _name, _price, body, scarf, sword, accessory = skin
        if self.invuln > 0 and not preview and int(self.elapsed * 14) % 2 == 0:
            body = (120, 130, 155)
        s = scale
        speed = math.hypot(self.vx, self.vy) if not preview else 0
        lean = clamp(self.vx / 900, -0.5, 0.5) if not preview else 0
        hip = (x, y + 6 * s)
        shoulder = (x + lean * 16 * s, y - 14 * s)
        head = (shoulder[0] + lean * 6 * s, shoulder[1] - 13 * s)
        # jubah berkibar
        cape_tier = self.save["equipment"]["cape"]
        if cape_tier:
            cape_color = [(120, 80, 200), (170, 90, 255), (255, 190, 80)][cape_tier - 1]
            wave = math.sin(self.elapsed * 9) * 6 * s
            back = -1 if (preview or self.vx >= 0) else 1
            pts = [shoulder,
                   (shoulder[0] + back * (26 + speed / 60) * s, shoulder[1] + 16 * s + wave),
                   (hip[0] + back * 14 * s, hip[1] + 24 * s - wave)]
            pygame.draw.polygon(self.screen, cape_color, pts)
        # kaki
        swing = math.sin(self.elapsed * 10) * (8 if speed > 200 else 3) * s
        pygame.draw.line(self.screen, body, hip, (x - 11 * s + swing, y + 28 * s), max(2, int(4 * s)))
        pygame.draw.line(self.screen, body, hip, (x + 11 * s - swing, y + 28 * s), max(2, int(4 * s)))
        # badan + armor
        pygame.draw.line(self.screen, body, hip, shoulder, max(2, int(5 * s)))
        armor_tier = self.save["equipment"]["armor"]
        if armor_tier:
            armor_color = [(170, 120, 80), (190, 205, 225), GOLD][armor_tier - 1]
            pygame.draw.line(self.screen, armor_color, hip, shoulder, max(3, int(9 * s)))
        # lengan + pedang
        hand = (shoulder[0] + 17 * s, shoulder[1] + 9 * s)
        pygame.draw.line(self.screen, body, shoulder, hand, max(2, int(4 * s)))
        pygame.draw.line(self.screen, body, shoulder,
                         (shoulder[0] - 15 * s, shoulder[1] + 11 * s), max(2, int(4 * s)))
        blade_end = (hand[0] + 26 * s, hand[1] - 16 * s)
        pygame.draw.line(self.screen, sword, hand, blade_end, max(2, int(4 * s)))
        # syal
        pygame.draw.line(self.screen, scarf, shoulder,
                         (shoulder[0] - 20 * s, shoulder[1] + 6 * s +
                          math.sin(self.elapsed * 8) * 4 * s), max(2, int(5 * s)))
        # kepala
        pygame.draw.circle(self.screen, body, (int(head[0]), int(head[1])), int(11 * s), max(2, int(4 * s)))
        eye = (head[0] + 4 * s, head[1] - 2 * s)
        pygame.draw.circle(self.screen, body, (int(eye[0]), int(eye[1])), max(1, int(2 * s)))
        # aksesori skin
        if accessory == "ikat":
            pygame.draw.line(self.screen, RED, (head[0] - 11 * s, head[1] - 6 * s),
                             (head[0] + 11 * s, head[1] - 6 * s), max(2, int(5 * s)))
        elif accessory == "mahkota":
            pts = [(head[0] - 10 * s, head[1] - 9 * s), (head[0] - 10 * s, head[1] - 20 * s),
                   (head[0] - 3 * s, head[1] - 13 * s), (head[0], head[1] - 22 * s),
                   (head[0] + 4 * s, head[1] - 13 * s), (head[0] + 10 * s, head[1] - 20 * s),
                   (head[0] + 10 * s, head[1] - 9 * s)]
            pygame.draw.polygon(self.screen, GOLD, pts)
        elif accessory == "visor":
            pygame.draw.rect(self.screen, TEAL,
                             (head[0] - 10 * s, head[1] - 6 * s, 20 * s, 6 * s))
        elif accessory == "tanduk":
            pygame.draw.polygon(self.screen, (190, 240, 255),
                                [(head[0] - 8 * s, head[1] - 8 * s),
                                 (head[0] - 14 * s, head[1] - 22 * s),
                                 (head[0] - 2 * s, head[1] - 11 * s)])
            pygame.draw.polygon(self.screen, (190, 240, 255),
                                [(head[0] + 8 * s, head[1] - 8 * s),
                                 (head[0] + 14 * s, head[1] - 22 * s),
                                 (head[0] + 2 * s, head[1] - 11 * s)])
        elif accessory == "api":
            for i in range(3):
                fx = head[0] + (i - 1) * 7 * s
                pygame.draw.polygon(self.screen, ORANGE if i != 1 else GOLD,
                                    [(fx - 4 * s, head[1] - 8 * s),
                                     (fx, head[1] - (20 + i * 3) * s),
                                     (fx + 4 * s, head[1] - 8 * s)])
        # helm
        helm_tier = self.save["equipment"]["helm"]
        if helm_tier:
            helm_color = [(170, 120, 80), (190, 205, 225), GOLD][helm_tier - 1]
            pygame.draw.arc(self.screen, helm_color,
                            (head[0] - 13 * s, head[1] - 15 * s, 26 * s, 24 * s),
                            0, math.pi, max(3, int(6 * s)))

    def draw_monster(self, m):
        colors = {"normal": (120, 220, 120), "dasher": ORANGE,
                  "shooter": PURPLE, "boss": RED}
        color = colors[m.kind]
        if m.flash > 0:
            color = WHITE
        bob = math.sin(m.t * 4) * 4
        x, y = m.x, m.y + bob
        # sayap
        flap = math.sin(m.t * 12) * 10
        for side in (-1, 1):
            pts = [(x + side * m.r * 0.6, y),
                   (x + side * (m.r + 22), y - 16 - flap),
                   (x + side * (m.r + 6), y + 8)]
            pygame.draw.polygon(self.screen, tuple(c // 2 for c in color), pts)
        pygame.draw.circle(self.screen, color, (int(x), int(y)), m.r)
        pygame.draw.circle(self.screen, DARK, (int(x), int(y)), m.r, 3)
        # tanduk
        for side in (-1, 1):
            pygame.draw.polygon(self.screen, (240, 230, 200),
                                [(x + side * m.r * 0.55, y - m.r * 0.75),
                                 (x + side * m.r * 0.95, y - m.r * 1.35),
                                 (x + side * m.r * 0.2, y - m.r * 0.95)])
        # mata marah
        look = 1 if self.px >= x else -1
        for side in (-1, 1):
            ex = x + side * m.r * 0.38 + look * 3
            ey = y - m.r * 0.15
            pygame.draw.circle(self.screen, WHITE, (int(ex), int(ey)), max(3, m.r // 4))
            pygame.draw.circle(self.screen, RED, (int(ex + look * 2), int(ey)),
                               max(2, m.r // 7))
            pygame.draw.line(self.screen, DARK,
                             (ex - m.r * 0.25, ey - m.r * 0.42),
                             (ex + m.r * 0.25, ey - m.r * 0.22), 3)
        # mulut + taring
        pygame.draw.arc(self.screen, DARK,
                        (x - m.r * 0.45, y + m.r * 0.05, m.r * 0.9, m.r * 0.7),
                        math.pi, 2 * math.pi, 3)
        for side in (-1, 1):
            tx = x + side * m.r * 0.3
            pygame.draw.polygon(self.screen, WHITE,
                                [(tx - 4, y + m.r * 0.38), (tx + 4, y + m.r * 0.38),
                                 (tx, y + m.r * 0.68)])
        if m.state == "telegraph":
            if int(self.elapsed * 10) % 2 == 0:
                pygame.draw.circle(self.screen, (255, 240, 120),
                                   (int(x), int(y)), m.r + 8, 3)
            self.text("!", self.font_med, (255, 240, 120), x, y - m.r - 26, center=True)
        # bar HP monster
        if not m.boss and m.hp < m.max_hp:
            self.bar(x - 24, y - m.r - 16, 48, 7, m.hp / m.max_hp, RED)

    def draw_play(self, mouse):
        self.draw_background()
        # garis bidik
        if self.aiming:
            target = self.aim_target(*mouse)
            if target:
                self._dashed_line((self.px, self.py), target, TEAL)
                pygame.draw.circle(self.screen, TEAL,
                                   (int(target[0]), int(target[1])), 10, 3)
            else:
                ang = math.atan2(mouse[1] - self.py, mouse[0] - self.px)
                end = (self.px + math.cos(ang) * 180, self.py + math.sin(ang) * 180)
                self._dashed_line((self.px, self.py), end, RED)
        # kabel aktif
        cable = cable_by_id(self.save["cable"])
        for c in self.cables:
            if cable[7] == "listrik":
                self._zigzag((self.px, self.py), (c.x, c.y), c.color)
            else:
                pygame.draw.line(self.screen, c.color, (self.px, self.py),
                                 (c.x, c.y), 3)
            pygame.draw.circle(self.screen, c.color, (int(c.x), int(c.y)), 6)
        # pickup
        for pk in self.pickups:
            if pk.kind == "gold":
                pygame.draw.circle(self.screen, GOLD, (int(pk.x), int(pk.y)), 8)
                pygame.draw.circle(self.screen, (180, 130, 20),
                                   (int(pk.x), int(pk.y)), 8, 2)
                self.text("G", self.font_tiny, DARK, pk.x, pk.y, center=True)
            else:
                slot = pk.kind.split(":", 1)[1]
                color = FRAG_COLOR[slot]
                pts = [(pk.x, pk.y - 10), (pk.x + 8, pk.y), (pk.x, pk.y + 10),
                       (pk.x - 8, pk.y)]
                pygame.draw.polygon(self.screen, color, pts)
                pygame.draw.polygon(self.screen, WHITE, pts, 1)
        for p in self.projectiles:
            pygame.draw.circle(self.screen, PURPLE, (int(p.x), int(p.y)), p.r)
            pygame.draw.circle(self.screen, WHITE, (int(p.x), int(p.y)), 2)
        for m in self.monsters:
            self.draw_monster(m)
        self.draw_stickman(self.px, self.py)
        for p in self.particles:
            pygame.draw.circle(self.screen, p.color, (int(p.x), int(p.y)), p.size)
        for f in self.floats:
            self.text(f.text, self.font_small, f.color, f.x, f.y, center=True)
        if self.hurt_flash > 0:
            overlay = pygame.Surface((W, H), pygame.SRCALPHA)
            overlay.fill((255, 40, 40, int(90 * self.hurt_flash / 0.35)))
            self.screen.blit(overlay, (0, 0))
        self.draw_hud()
        if self.banner_t > 0:
            self.text(self.banner, self.font_big, GOLD, W / 2, 92, center=True)

    def _dashed_line(self, a, b, color):
        d = dist(a, b)
        steps = max(1, int(d // 14))
        for i in range(steps):
            if i % 2:
                continue
            t0, t1 = i / steps, min(1, (i + 1) / steps)
            pygame.draw.line(self.screen, color,
                             (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                             (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1), 2)

    def _zigzag(self, a, b, color):
        pts = [a]
        for i in range(1, 8):
            t = i / 8
            off = random.uniform(-9, 9)
            pts.append((a[0] + (b[0] - a[0]) * t + off,
                        a[1] + (b[1] - a[1]) * t + off))
        pts.append(b)
        pygame.draw.lines(self.screen, color, False, pts, 2)

    def draw_hud(self):
        mode = self.mode()
        self.bar(16, 14, 220, 18, self.hp / self.max_hp(), RED,
                 "HP %d/%d" % (math.ceil(self.hp), self.max_hp()))
        self.bar(16, 38, 220, 14, self.energy / self.max_energy(), TEAL,
                 "Energi %d" % int(self.energy))
        self.bar(16, 58, 220, 10, self.xp / self.xp_next, GOLD,
                 "Lv %d" % self.level)
        self.text("Skor %d" % self.score, self.font_med, WHITE, 16, 76)
        if self.combo >= 2:
            self.text("COMBO x%d" % self.combo, self.font_med, CORAL, 16, 106)
        self.text("🪙 %d" % self.save["gold"], self.font_med, GOLD, W - 150, 12)
        info = ""
        if mode in ("timer", "combo"):
            info = "⏱ %d dtk" % math.ceil(self.time_left)
            if mode == "combo":
                info += "  target x%d" % self.diff()["combo_target"]
        elif mode == "endless":
            info = "❤" * max(0, self.lives) + "  Gelombang %d" % self.wave
        elif mode == "tower":
            info = "🗼 Lantai %d  (%d/%d)" % (self.floor, self.floor_kills,
                                              self.floor_target)
        elif mode == "practice":
            info = "Latihan Bebas"
        self.text(info, self.font_med, WHITE, W / 2, 20, center=True)
        self.text("%s • %s" % (MODES[self.mode_idx][1], DIFFS[self.diff_idx][1]),
                  self.font_tiny, GRAY, W / 2, 48, center=True)
        # indikator kabel
        for i in range(3):
            color = TEAL if i < len(self.cables) else (60, 70, 95)
            pygame.draw.circle(self.screen, color, (W - 130 + i * 26, 52), 8)
        self.text("kabel", self.font_tiny, GRAY, W - 150, 66)
        if self.boss is not None and self.boss in self.monsters:
            self.text("👑 RAJA ROOFTOP", self.font_small, RED, W / 2, 72, center=True)
            self.bar(W / 2 - 220, 94, 440, 16,
                     self.boss.hp / self.boss.max_hp, RED)
        self.text("Tahan klik = bidik • Lepas = kabel • R ulang • M mute • ESC menu",
                  self.font_tiny, GRAY, 16, H - 24)

    # -- menu / toko / selesai -----------------------------------------------------
    def button(self, rect, label, active=False, color=None):
        bg = (38, 90, 96) if active else (30, 38, 64)
        pygame.draw.rect(self.screen, bg, rect, border_radius=10)
        pygame.draw.rect(self.screen, TEAL if active else BUILDING_EDGE,
                         rect, 2, border_radius=10)
        self.text(label, self.font_small, color or WHITE,
                  rect.centerx, rect.centery, center=True)
        return rect

    def menu_rects(self):
        rects = {}
        for i in range(len(MODES)):
            rects["mode%d" % i] = pygame.Rect(70, 196 + i * 52, 360, 44)
        for i in range(len(DIFFS)):
            rects["diff%d" % i] = pygame.Rect(480 + i * 112, 196, 104, 44)
        rects["play"] = pygame.Rect(480, 268, 428, 64)
        rects["shop"] = pygame.Rect(480, 346, 428, 52)
        return rects

    def draw_menu(self):
        self.draw_background()
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((6, 8, 20, 150))
        self.screen.blit(overlay, (0, 0))
        self.text("STICKMAN KABEL", self.font_big, TEAL, W / 2, 52, center=True)
        self.text("Terbang pakai kabel, tebas monster, lawan Raja Rooftop!",
                  self.font_small, GRAY, W / 2, 92, center=True)
        self.draw_stickman(150, 128, scale=1.15, preview=True)
        self.text("🪙 %d gold    Skor terbaik: %d    Rekor menara: lantai %d" %
                  (self.save["gold"], self.save["best_score"],
                   self.save["best_tower"]),
                  self.font_small, GOLD, W / 2, 128, center=True)
        self.text("PILIH MODE (klik / tombol 1-5)", self.font_small, WHITE, 70, 166)
        self.text("KESULITAN (Q/W)", self.font_small, WHITE, 480, 166)
        rects = self.menu_rects()
        for i, (_mid, name, desc) in enumerate(MODES):
            r = rects["mode%d" % i]
            self.button(r, "", active=(i == self.mode_idx))
            self.text("%d. %s" % (i + 1, name), self.font_small, WHITE, r.x + 14, r.y + 4)
            self.text(desc, self.font_tiny, GRAY, r.x + 14, r.y + 24)
        for i, (_did, name, _cfg) in enumerate(DIFFS):
            self.button(rects["diff%d" % i], name, active=(i == self.diff_idx))
        self.button(rects["play"], "▶  MULAI MAIN", active=True)
        self.button(rects["shop"], "🛒  TOKO  (skin • kabel • perlengkapan)  [T]")
        self.text("Kontrol: mouse membidik, tahan klik kiri lalu lepas = tembak kabel. "
                  "R ulang • M mute • ESC keluar",
                  self.font_tiny, GRAY, W / 2, H - 34, center=True)
        if self.message_t > 0:
            self.text(self.message, self.font_small, GOLD, W / 2, H - 62, center=True)

    def shop_items(self):
        """Daftar baris toko untuk tab aktif: (label, aksi, aktif/terpasang)."""
        rows = []
        if self.shop_tab == "skin":
            for skin in SKINS:
                owned = skin[0] in self.save["skins"]
                equipped = self.save["skin"] == skin[0]
                label = "%s — %s" % (skin[1], "TERPASANG" if equipped else
                                     "pakai" if owned else "%d gold" % skin[2])
                rows.append((label, ("skin", skin[0]), equipped))
        elif self.shop_tab == "kabel":
            for cable in CABLES:
                owned = cable[0] in self.save["cables"]
                equipped = self.save["cable"] == cable[0]
                label = "%s — %s" % (cable[1], "TERPASANG" if equipped else
                                     "pakai" if owned else "%d gold" % cable[2])
                rows.append((label, ("kabel", cable[0]), equipped))
        elif self.shop_tab == "equip":
            for slot in ("helm", "cape", "armor"):
                owned_tier = self.save["equipment_owned"][slot]
                equipped_tier = self.save["equipment"][slot]
                for tier, (name, price, _stat) in enumerate(EQUIPMENT[slot], start=1):
                    if tier <= owned_tier:
                        state = "TERPASANG" if tier == equipped_tier else "pakai"
                    elif tier == owned_tier + 1:
                        state = "%d gold" % price
                    else:
                        state = "terkunci"
                    rows.append(("%s: %s — %s" % (SLOT_LABEL[slot], name, state),
                                 ("equip", slot, tier), tier == equipped_tier))
        elif self.shop_tab == "upgrade":
            for uid, name, price in UPGRADES:
                lvl = self.save["upgrades"][uid]
                cost = price * (lvl + 1)
                label = "%s  Lv %d/%d — %s" % (name, lvl, UPGRADE_MAX,
                                               "MAX" if lvl >= UPGRADE_MAX
                                               else "%d gold" % cost)
                rows.append((label, ("upgrade", uid), lvl >= UPGRADE_MAX))
        elif self.shop_tab == "fragment":
            for slot, need in FRAG_NEED.items():
                have = self.save["fragments"][slot]
                label = "Fragment %s: %d/%d — %s" % (
                    slot, have, need,
                    "GABUNGKAN!" if have >= need else "kumpulkan dari monster")
                rows.append((label, ("fragment", slot), have >= need))
        return rows

    def draw_shop(self):
        self.draw_background()
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((6, 8, 20, 190))
        self.screen.blit(overlay, (0, 0))
        self.text("🛒 TOKO", self.font_big, GOLD, 70, 26)
        self.text("🪙 %d gold" % self.save["gold"], self.font_med, GOLD, W - 190, 36)
        self.draw_stickman(120, 150, scale=1.3, preview=True)
        tabs = [("skin", "Skin"), ("kabel", "Kabel"), ("equip", "Perlengkapan"),
                ("upgrade", "Upgrade"), ("fragment", "Fragment")]
        self._shop_tab_rects = {}
        for i, (tid, name) in enumerate(tabs):
            r = pygame.Rect(220 + i * 148, 92, 140, 40)
            self._shop_tab_rects[tid] = r
            self.button(r, name, active=(tid == self.shop_tab))
        rows = self.shop_items()
        self._shop_row_rects = []
        col_w = 690
        for i, (label, _action, active) in enumerate(rows):
            col, row = divmod(i, 7)
            r = pygame.Rect(220 + col * (col_w // 2 + 8), 148 + row * 46,
                            col_w // 2, 40) if len(rows) > 7 else \
                pygame.Rect(220, 148 + i * 46, col_w, 40)
            self._shop_row_rects.append(r)
            self.button(r, label, active=active)
        self._shop_back = pygame.Rect(70, H - 64, 200, 46)
        self.button(self._shop_back, "← Kembali [ESC]")
        if self.message_t > 0:
            self.text(self.message, self.font_small, GOLD, W / 2, H - 40, center=True)

    def draw_over(self):
        self.draw_background()
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((6, 8, 20, 180))
        self.screen.blit(overlay, (0, 0))
        self.text(self.over_title, self.font_big,
                  GREEN if self.won else RED, W / 2, 130, center=True)
        for i, line in enumerate(self.over_lines):
            self.text(line, self.font_med, WHITE, W / 2, 200 + i * 40, center=True)
        self._over_rects = {
            "again": pygame.Rect(W / 2 - 230, 392, 220, 56),
            "menu": pygame.Rect(W / 2 + 10, 392, 220, 56),
        }
        self.button(self._over_rects["again"], "↻ Main Lagi [R]", active=True)
        self.button(self._over_rects["menu"], "Menu [ESC]")

    # -- aksi toko -----------------------------------------------------------------
    def buy_or_equip(self, action):
        kind = action[0]
        if kind == "skin":
            skin = skin_by_id(action[1])
            if skin[0] in self.save["skins"]:
                self.save["skin"] = skin[0]
                self.flash_message("Skin %s dipakai!" % skin[1])
            elif self.save["gold"] >= skin[2]:
                self.save["gold"] -= skin[2]
                self.save["skins"].append(skin[0])
                self.save["skin"] = skin[0]
                self.flash_message("Skin %s dibeli & dipakai!" % skin[1])
                self.sound.play("gold")
            else:
                self.flash_message("Gold kurang! Butuh %d." % skin[2])
        elif kind == "kabel":
            cable = cable_by_id(action[1])
            if cable[0] in self.save["cables"]:
                self.save["cable"] = cable[0]
                self.flash_message("%s dipakai!" % cable[1])
            elif self.save["gold"] >= cable[2]:
                self.save["gold"] -= cable[2]
                self.save["cables"].append(cable[0])
                self.save["cable"] = cable[0]
                self.flash_message("%s dibeli & dipakai!" % cable[1])
                self.sound.play("gold")
            else:
                self.flash_message("Gold kurang! Butuh %d." % cable[2])
        elif kind == "equip":
            _k, slot, tier = action
            name, price, _stat = EQUIPMENT[slot][tier - 1]
            owned = self.save["equipment_owned"][slot]
            if tier <= owned:
                self.save["equipment"][slot] = tier
                self.flash_message("%s dipakai!" % name)
            elif tier == owned + 1 and self.save["gold"] >= price:
                self.save["gold"] -= price
                self.save["equipment_owned"][slot] = tier
                self.save["equipment"][slot] = tier
                self.flash_message("%s dibeli & dipakai!" % name)
                self.sound.play("gold")
            elif tier == owned + 1:
                self.flash_message("Gold kurang! Butuh %d." % price)
            else:
                self.flash_message("Beli tier sebelumnya dulu.")
        elif kind == "upgrade":
            uid = action[1]
            name, price = [(u[1], u[2]) for u in UPGRADES if u[0] == uid][0]
            lvl = self.save["upgrades"][uid]
            cost = price * (lvl + 1)
            if lvl >= UPGRADE_MAX:
                self.flash_message("%s sudah MAX." % name)
            elif self.save["gold"] >= cost:
                self.save["gold"] -= cost
                self.save["upgrades"][uid] = lvl + 1
                self.flash_message("%s naik ke Lv %d!" % (name, lvl + 1))
                self.sound.play("gold")
            else:
                self.flash_message("Gold kurang! Butuh %d." % cost)
        elif kind == "fragment":
            self.combine_fragment(action[1])
        store_save(self.save)

    def combine_fragment(self, slot):
        need = FRAG_NEED[slot]
        if self.save["fragments"][slot] < need:
            self.flash_message("Fragment %s belum cukup (%d/%d)." %
                               (slot, self.save["fragments"][slot], need))
            return
        # cari item berikutnya yang belum dimiliki
        if slot in EQUIPMENT:
            owned = self.save["equipment_owned"][slot]
            if owned >= 3:
                self.flash_message("Semua %s sudah punya!" % slot)
                return
            self.save["fragments"][slot] -= need
            self.save["equipment_owned"][slot] = owned + 1
            self.save["equipment"][slot] = owned + 1
            self.flash_message("Fragment digabung jadi %s!" %
                               EQUIPMENT[slot][owned][0])
        elif slot == "skin":
            nxt = next((s for s in SKINS if s[0] not in self.save["skins"]), None)
            if nxt is None:
                self.flash_message("Semua skin sudah punya!")
                return
            self.save["fragments"][slot] -= need
            self.save["skins"].append(nxt[0])
            self.save["skin"] = nxt[0]
            self.flash_message("Fragment digabung jadi skin %s!" % nxt[1])
        elif slot == "kabel":
            nxt = next((c for c in CABLES if c[0] not in self.save["cables"]), None)
            if nxt is None:
                self.flash_message("Semua kabel sudah punya!")
                return
            self.save["fragments"][slot] -= need
            self.save["cables"].append(nxt[0])
            self.save["cable"] = nxt[0]
            self.flash_message("Fragment digabung jadi %s!" % nxt[1])
        self.sound.play("level")
        store_save(self.save)

    # -- input ---------------------------------------------------------------------
    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_m:
                self.sound.muted = not self.sound.muted
                self.save["muted"] = self.sound.muted
                store_save(self.save)
                self.flash_message("Suara %s" % ("mati" if self.sound.muted else "hidup"))
            elif self.state == "menu":
                if pygame.K_1 <= event.key <= pygame.K_5:
                    self.mode_idx = event.key - pygame.K_1
                elif event.key == pygame.K_q:
                    self.diff_idx = (self.diff_idx - 1) % len(DIFFS)
                elif event.key == pygame.K_w:
                    self.diff_idx = (self.diff_idx + 1) % len(DIFFS)
                elif event.key == pygame.K_t:
                    self.state = "shop"
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.start_run()
                elif event.key == pygame.K_ESCAPE:
                    return False
            elif self.state == "shop":
                if event.key == pygame.K_ESCAPE:
                    self.state = "menu"
            elif self.state == "play":
                if event.key == pygame.K_r:
                    self.start_run()
                elif event.key == pygame.K_ESCAPE:
                    self.state = "menu"
                    self.aiming = False
            elif self.state == "over":
                if event.key == pygame.K_r:
                    self.start_run()
                elif event.key == pygame.K_ESCAPE:
                    self.state = "menu"
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self.state == "play":
                self.aiming = True
            elif self.state == "menu":
                rects = self.menu_rects()
                for i in range(len(MODES)):
                    if rects["mode%d" % i].collidepoint(pos):
                        self.mode_idx = i
                for i in range(len(DIFFS)):
                    if rects["diff%d" % i].collidepoint(pos):
                        self.diff_idx = i
                if rects["play"].collidepoint(pos):
                    self.start_run()
                elif rects["shop"].collidepoint(pos):
                    self.state = "shop"
            elif self.state == "shop":
                for tid, r in getattr(self, "_shop_tab_rects", {}).items():
                    if r.collidepoint(pos):
                        self.shop_tab = tid
                rows = self.shop_items()
                for r, (_label, action, _active) in zip(
                        getattr(self, "_shop_row_rects", []), rows):
                    if r.collidepoint(pos):
                        self.buy_or_equip(action)
                if getattr(self, "_shop_back", None) and \
                        self._shop_back.collidepoint(pos):
                    self.state = "menu"
            elif self.state == "over":
                rects = getattr(self, "_over_rects", {})
                if rects.get("again") and rects["again"].collidepoint(pos):
                    self.start_run()
                elif rects.get("menu") and rects["menu"].collidepoint(pos):
                    self.state = "menu"
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.state == "play" and self.aiming:
                self.aiming = False
                self.fire_cable(*event.pos)
        return True

    # -- loop ------------------------------------------------------------------------
    def draw(self):
        mouse = pygame.mouse.get_pos()
        offset = (0, 0)
        if self.shake > 0:
            offset = (random.randint(-6, 6), random.randint(-6, 6))
        if offset != (0, 0):
            # gambar ke permukaan sementara lalu geser (efek shake)
            real = self.screen
            tmp = pygame.Surface((W, H))
            self.screen = tmp
            self._draw_state(mouse)
            self.screen = real
            real.fill(DARK)
            real.blit(tmp, offset)
        else:
            self._draw_state(mouse)
        pygame.display.flip()

    def _draw_state(self, mouse):
        if self.state == "menu":
            self.draw_menu()
        elif self.state == "shop":
            self.draw_shop()
        elif self.state == "over":
            self.draw_over()
        else:
            self.draw_play(mouse)

    def run(self, max_frames=None):
        frames = 0
        running = True
        while running:
            dt = min(0.033, self.clock.tick(FPS) / 1000.0)
            for event in pygame.event.get():
                if not self.handle_event(event):
                    running = False
            self.update(dt)
            self.draw()
            frames += 1
            if max_frames is not None and frames >= max_frames:
                break
        store_save(self.save)
        return frames


def main():
    pygame.init()
    pygame.display.set_caption("Stickman Kabel — versi Python")
    screen = pygame.display.set_mode((W, H))
    game = Game(screen)
    # mode smoke-test headless: STICKMAN_SMOKE=detik
    smoke = os.environ.get("STICKMAN_SMOKE")
    if smoke:
        game.start_run()
        # simulasikan beberapa tembakan kabel + monster menyerang
        for i in range(int(float(smoke) * FPS)):
            if i % 45 == 0:
                game.fire_cable(random.randint(80, W - 80), random.randint(60, 260))
            game.update(1 / FPS)
            game.draw()
        print("smoke OK: state=%s skor=%d kill=%d hp=%.0f level=%d" %
              (game.state, game.score, game.kills, game.hp, game.level))
        pygame.quit()
        return
    game.run()
    pygame.quit()


if __name__ == "__main__":
    main()
