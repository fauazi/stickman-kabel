# Stickman Kabel — versi Python 🐍🕸️

Port desktop (pygame) dari game **Stickman Kabel**: terbang pakai kabel
seperti Fanny, tebas monster, lawan bos Raja Rooftop, kumpulkan gold &
fragment, lalu belanja skin, kabel, helm, jubah, dan armor di toko.

## Cara menjalankan

Butuh Python 3.9+.

```bash
pip install pygame
python stickman_kabel.py
```

atau pakai requirements:

```bash
pip install -r requirements.txt
python stickman_kabel.py
```

## Kontrol

| Input | Fungsi |
|---|---|
| Mouse | Membidik |
| Tahan klik kiri | Garis bidik kabel muncul (teal = kena, merah = meleset) |
| Lepas klik kiri | Tembak kabel ke titik jangkar |
| `1`–`5` | Pilih mode di menu |
| `Q` / `W` | Ganti kesulitan |
| `T` | Buka toko |
| `R` | Ulang permainan |
| `M` | Mute / unmute |
| `ESC` | Kembali ke menu / keluar |

## Fitur

- Fisika gravitasi + momentum, **multi-kabel sampai 3 sekaligus**
- Bar energi: kabel rantai lebih murah, tebas monster mengembalikan energi
- Monster menyerang: normal, dasher (menerjang), shooter (nembak proyektil)
- Sistem **level, XP, dan HP** — monster juga punya HP
- **Bos Raja Rooftop** tiap 15 kill (atau tiap 5 lantai di Mode Menara)
- 5 mode: Timer, Tanpa Henti, Tantangan Combo, Menara, Latihan Bebas
- 4 kesulitan: Mudah, Normal, Sulit, Pro
- Toko: 6 skin, 6 variasi kabel (Hemat/Cepat/Panjang/Listrik/Api),
  helm/jubah/armor 3 tier, 5 upgrade permanen
- Monster drop **fragment** — kumpulkan 5 (perlengkapan) / 8 (skin/kabel)
  lalu gabungkan jadi item gratis
- Gold, item, dan rekor tersimpan di `stickman_kabel_save.json`
- Efek suara prosedural (tanpa file audio)

Versi web/APK (offline, buat HP) ada di folder utama repo ini.
Game fan-made, tidak berafiliasi dengan Mobile Legends / Moonton.
Lisensi MIT.
