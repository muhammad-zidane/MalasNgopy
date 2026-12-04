# MalasNgopy

Aplikasi desktop Windows berbasis **Python + CustomTkinter** untuk menggandakan satu folder template atau banyak file sekaligus (*Single / Multi-File*) dengan penamaan otomatis dan *auto-rename placeholder* (misal `KE-X` → `KE-1` s/d `KE-14`).

## Fitur Utama
- **Mode Folder & Mode File (1 atau Banyak File):** Mendukung penyalinan struktur folder lengkap maupun penggandaan file langsung tanpa membuat folder baru.
- **2 Mode Penamaan:** *Auto-Number* (prefix, suffix, angka awal, jumlah, zero-padding) dan *Custom List* (1 baris = 1 nama).
- **Auto-Rename Placeholder:** Mengganti pola seperti `KE-X` di nama file/subfolder secara otomatis.
- **Preview & Keamanan:** Pratinjau daftar target, deteksi tabrakan nama, validasi karakter ilegal Windows, proteksi anti-rekursi, serta kebijakan konflik (`Skip`, `Auto-Rename`, `Overwrite`).
- **Non-blocking UI:** Proses berjalan di *background thread* dengan *progress bar*, log aktivitas, dan tombol **Cancel**.

## Cara Menjalankan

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
.\.venv\Scripts\pyinstaller.exe --noconfirm --onefile --windowed --name "MalasNgopy" src\main.py
```
File `.exe` akan tersedia di folder `dist\MalasNgopy.exe`.
