# MalasNgopy

Aplikasi desktop Windows berbasis **Python + CustomTkinter** untuk menggandakan satu folder template atau banyak file sekaligus (*Single / Multi-File*) dengan penamaan otomatis dan *auto-rename placeholder* (misal `KE-X` → `KE-1` s/d `KE-14`).

## Fitur Utama
- **Mode Folder & Mode File (1 atau Banyak File):** Mendukung penyalinan struktur folder lengkap maupun penggandaan file langsung tanpa membuat folder baru.
- **2 Mode Penamaan:** *Auto-Number* (prefix, suffix, angka awal, jumlah, zero-padding) dan *Custom List* (1 baris = 1 nama).
- **Auto-Rename Placeholder:** Mengganti pola seperti `KE-X` di nama file/subfolder secara otomatis.
- **Preview & Keamanan:** Pratinjau daftar target, deteksi tabrakan nama, validasi karakter ilegal Windows, proteksi anti-rekursi, serta kebijakan konflik (`Skip`, `Auto-Rename`, `Overwrite`).
- **Non-blocking UI:** Proses berjalan di *background thread* dengan *progress bar*, log aktivitas, dan tombol **Cancel**.

## Download (Pengguna Windows)

Unduh versi terbaru `MalasNgopy.exe` (portable, tanpa perlu instalasi Python) melalui halaman [GitHub Releases](https://github.com/muhammad-zidane/MalasNgopy/releases).

> **Catatan Windows SmartScreen:** Jika muncul peringatan *"Windows protected your PC"* saat pertama kali membuka aplikasi, klik **More info** lalu pilih **Run anyway**.

## Cara Menjalankan dari Source Code

1. Aktifkan virtual environment atau jalankan langsung dengan Python dari `.venv`:
   ```powershell
   .\.venv\Scripts\python.exe src\main.py
   ```

## Menjalankan Pengujian (`pytest`)

```powershell
.\.venv\Scripts\pytest.exe -v
```

## Build ke File `.exe` (Opsional)

Jika ingin mengemas aplikasi menjadi file `.exe` mandiri:
```powershell
.\.venv\Scripts\pip.exe install pyinstaller
.\.venv\Scripts\pyinstaller.exe --noconfirm --onefile --windowed --paths . --collect-all customtkinter --name "MalasNgopy" src\main.py
```
File `.exe` akan tersedia di folder `dist\MalasNgopy.exe`.

## Merilis Versi Baru

Untuk memicu build otomatis dan mempublikasikan rilis baru di GitHub Releases, buat dan push tag versi (misal `v1.0.0`):
```powershell
git tag -a v1.0.0 -m "Release v1.0.0"
git push origin v1.0.0
```
