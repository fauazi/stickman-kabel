# 🕸️ Stickman Kabel

Game stickman terbang pakai kabel, terinspirasi mekanik kabel hero assassin
di game MOBA — dibuat buat latihan manuver kabel biar makin pro.
Satu file HTML, ringan, dan **full offline** (nggak butuh internet sama sekali).

> 📸 Screenshot: _belum ada — tambahkan screenshot gameplay di sini nanti._

## Cara main

- **Joystick kanan bawah**: tahan dan geser buat membidik (garis putus-putus
  menunjukkan titik kabel nempel; teal = kena, merah = meleset), lepas buat
  menembak kabel.
- Tembak kabel lagi pas di udara buat **chain / terbang multi-kabel**
  (sampai 3 kabel aktif sekaligus).
- Tebas monster dengan terbang menembusnya. Combo naik kalau kena beruntun
  tanpa menyentuh tanah.
- Energi berkurang tiap kabel dan balik lagi pas membunuh monster —
  atur energi baik-baik, kayak main hero kabel beneran.
- Cara lama juga bisa: tahan-geser di mana saja di layar, lepas buat nembak.

## Fitur (v1.8)

- 🧲 **Fisika beneran v1.8:** ayunan pendulum (kabel panjang berayun lebih
  lambat, kecepatan puncak di titik terendah — lepas kabel di bawah =
  meluncur paling kencang), kabel elastis kayak pegas (Hukum Hooke),
  tegangan kabel yang naik kalau ngebut di kabel pendek (kabel menguning,
  memerah, lalu bisa **putus**), momentum tetap pas kabel lepas + hambatan
  udara, titik-titik perkiraan lintasan proyektil pas membidik, tumbukan
  ikut massa (monster berat susah terpental), dan HUD kecil kecepatan +
  tegangan kabel.
- 🎯 **v1.7:** Tanda Mangsa (refund energi), kabel beruntun lebih murah,
  damage ikut kecepatan terbang, bos fase 2 ngamuk, quest harian +
  achievement, tombol pause, tutorial dalam game, mode kualitas hemat.
- 💎 **v1.5–v1.6:** HUD ramping, mata uang diamond + item premium, layar
  Status, variasi monster (Tank, Swarm, Healer, Exploder, Shielded,
  Kelelawar, Elite), Ultimate Badai Kabel, perbaikan bug jatuh tembus tanah.
- 🔗 **Perbaikan kabel v1.4:** tarikan lebih kuat & pasti narik (gaya angkat lawan gravitasi + jaminan kecepatan ke jangkar), bidikan lebih gampang nempel (snap jangkar/gedung lebih lebar), durasi kabel ikut jarak, lepas joystick tetap nembak walau jempol balik ke tengah, energi pas-pasan tetap bisa nembak, kabel nggak lagi ke-reset pas di atap.
- ✨ **Upgrade visual v1.3:** parallax kota neon 3 lapis, langit gradien + nebula + bintang berkelip + bulan bercahaya, jendela gedung hangat/dingin, bayangan kontak, squash & stretch, jejak syal, garis kecepatan, tebasan melengkung, partikel additive (dibatasi 220 biar ringan), monster gradien dengan ciri khas per tipe (kristal shooter, sirip dasher, aura bos), cincin level-up, vignette sinematik, UI lebih halus. Gameplay tidak berubah, tetap offline & ringan.

- 👹 **Monster bisa menyerang**: tipe normal (kontak), dasher (menerjang),
  dan shooter (nembak proyektil)
- ⭐ **Sistem level, XP, dan HP** — monster juga punya HP, harus ditebas
  berkali-kali; naik level = HP/energi maks bertambah
- 👑 **Bos "Raja Rooftop"** tiap 15 kill: menerjang, tembakan menyebar,
  memanggil anak buah; hadiah gold + XP besar
- 🪙 **Gold & toko**: bunuh monster dapat gold buat beli skin, kabel,
  equipment, dan upgrade permanen
- 👕 **6 skin**: Klasik, Ninja, Es, Api, Neon Cyber, Emas
- 🔗 **6 variasi kabel**: Standar, Hemat, Cepat, Panjang, Listrik, Api
- ⛑️🦸🛡️ **Equipment** helm, jubah (cape), dan armor — 3 tier tiap slot,
  kelihatan nempel di badan stickman
- 💎 **Fragment drop**: monster menjatuhkan fragment; kumpulkan 5–8 lalu
  gabungkan jadi item gratis di toko
- 🎵 **Soundtrack** prosedural (WebAudio, tanpa file audio) + efek suara,
  ada tombol mute
- 💾 Progress (gold, skin, item, rekor) tersimpan di perangkat

## Mode game

| Mode | Keterangan |
| --- | --- |
| ⏱️ Timer | Skor tertinggi sebelum waktu habis |
| ♾️ Tanpa Henti | 3 nyawa, bertahan selama mungkin |
| 🔥 Tantangan Combo | Capai target combo sebelum waktu habis |
| 🎯 Latihan Bebas | Energi tak terbatas, monster nggak bisa melukai |
| 🗼 Menara | Naik lantai demi lantai, bos tiap lantai 5 |

Pilihan kesulitan: **Mudah / Normal / Sulit / Pro** — makin sulit, monster
makin cepat dan agresif, tapi skor dikali lebih besar.

## Main di browser

Buka `index.html` di browser (Chrome di HP juga bisa). Nggak ada aset
eksternal, nggak ada CDN — satu file itu saja.

## APK Android

APK siap install ada di [`releases/stickman-kabel-v9.apk`](releases/stickman-kabel-v9.apk)
(v1.8, ±162 KB, Android 5.0+, full offline, tanpa permission apa pun).
Install menimpa versi lama, progress/gold/item tetap aman.
Karena bukan dari Play Store, izinkan "Install unknown apps" saat memasang.

### Build APK sendiri

Butuh JDK 17 + Android SDK (build-tools 34.0.0, platform android-34).
Game-nya dibungkus WebView fullscreen landscape dari folder `apk-project/`.

```bash
export JAVA_HOME=/path/ke/jdk-17
export ANDROID_SDK=/path/ke/android-sdk
# siapkan keystore debug sendiri (sekali saja):
# keytool -genkeypair -keystore debug.keystore -alias androiddebugkey \
#   -storepass android -keypass android -dname "CN=Android Debug" \
#   -keyalg RSA -keysize 2048 -validity 10000
export KEYSTORE=/path/ke/debug.keystore
./build_apk.sh
```

Hasilnya `stickman-kabel-v3.apk` di folder repo. Catatan: kalau mengubah
`index.html`, salin juga ke `apk-project/app/src/main/assets/index.html`
sebelum build (script build melakukannya otomatis).

## Versi Python (desktop) 🐍

Ada juga port Python pakai pygame di folder [`python/`](python/) —
gameplay sama (multi-kabel, monster menyerang, bos, Mode Menara, toko
skin/kabel/perlengkapan, fragment), kontrol mouse: tahan klik kiri buat
membidik, lepas buat menembak kabel.

```bash
cd python
pip install pygame
python stickman_kabel.py
```

Detail kontrol & fitur: [`python/README.md`](python/README.md).

## Lisensi

[MIT](LICENSE)


## v1.5

- Bar HUD HP/energi/XP lebih ramping + meter Ultimate
- 💎 Diamond: dari bos (+5), lantai Menara, combo x10 (+2), drop langka/elite — buat skin Legendaris, Kabel Plasma, equipment Mythic, dan Berkah premium permanen
- 📊 Layar Status karakter (level, HP, energi, damage, kabel, gold/diamond, kill, combo terbaik, rekor Menara, statistik main)
- 👹 Monster baru: Tank, Swarm, Healer, Exploder, Shielded (tebas cepat buat tembus), Kelelawar zigzag, plus varian Elite ⭐
- 🌪️ Ultimate **Badai Kabel**: meter terisi dari kill/combo/kena serangan, tombol besar kiri bawah menyala saat siap, tebas semua monster + kebal sesaat
