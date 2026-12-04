# Spesifikasi Perangkat Lunak: MalasNgopy (Batch Copy Folder & File)

- **Nama Proyek:** MalasNgopy (Desktop Utility)
- **Tech Stack:** Python 3.10+ & CustomTkinter
- **Tanggal:** 3 Desember 2026
- **Versi Dokumen:** 1.1 (Ditambah dukungan Copy File Single & Multi-File)

---

## 1. Tujuan dan Masalah yang Ingin Diselesaikan

### Latar Belakang Masalah
Mahasiswa (khususnya di bidang Informatika) sering memiliki struktur folder tugas mingguan yang berulang dalam satu mata kuliah. Sebagai contoh nyata pada folder `Sistem Operasi`:
- Terdapat **14 folder tugas** (`Tugas ke-1` hingga `Tugas ke-14`).
- Di dalam setiap folder terdapat **4 subfolder tetap** (`Explore`, `Resume Audio`, `Resume Materi`, `Resume Video`).
- Di dalam struktur tersebut terdapat **4 file template `.docx`** yang mengandung *placeholder* `KE-X` (misalnya `TUGAS RESUME MATERI SISTEM OPERASI_KE-X_25343071_Muhammad Zidane.docx`), yang harus diubah secara manual menjadi `KE-1`, `KE-2`, hingga `KE-14`.

Jika dilakukan secara manual dengan *copy-paste* di Windows Explorer, pengguna harus menyalin folder berulang kali, lalu mengganti nama puluhan folder dan sedikitnya **56 file** satu per satu. Proses ini memakan waktu, membosankan, dan sangat rentan terhadap kesalahan penamaan (*typo* atau nomor terlewat).

### Tujuan
Membangun aplikasi desktop Windows berbasis GUI yang memungkinkan pengguna untuk:
1. Menyalin satu folder template beserta seluruh isi subfolder dan filenya menjadi banyak salinan sekaligus dalam satu kali klik.
2. Menyalin **1 file atau banyak file sekaligus (*multi-file*)** langsung tanpa harus membuat/membawa folder baru (contoh: memilih langsung 4 file template `.docx` bertanda `KE-X` lalu menggandakannya 14 kali menjadi 56 file di folder tujuan).
3. Menghasilkan nama folder atau file tujuan secara otomatis (baik berurutan maupun dari daftar nama khusus) dengan tetap menjaga ekstensi file asli.
4. Mengganti *placeholder* pada nama file maupun subfolder secara otomatis sesuai urutan atau nama masing-masing salinan.

---

## 2. Target Pengguna

- **Pengguna Utama:**
  - **Mahasiswa Informatika & Mahasiswa Umum:** Membutuhkan pengelolaan folder tugas mingguan, laporan praktikum, atau proyek kuliah yang terstruktur rapi tanpa harus menguasai *command line* (CLI).
- **Pengguna Sekunder:**
  - **Pelajar, Asisten Praktikum, Dosen/Guru:** Menyiapkan folder materi per pertemuan, folder pengumpulan tugas mahasiswa, atau paket soal.
  - **Staf Administrasi & Kreator Konten:** Menduplikasi template folder proyek/klien/episode secara massal.
- **Profil Teknis:** Tidak memerlukan pengetahuan pemrograman atau terminal untuk mengoperasikan aplikasi; cukup melalui antarmuka grafis (GUI) yang intuitif.

---

## 3. Kebutuhan Fungsional (Fitur)

| Kode | Fitur | Deskripsi |
| :--- | :--- | :--- |
| **FR-01** | **Pemilihan Tipe Sumber (`Folder` / `File`), Sumber & Tujuan + Validasi** | Pengguna dapat memilih mode sumber:<br>- **Folder:** memilih 1 folder template.<br>- **File (Single / Multi-File):** memilih 1 file atau banyak file sekaligus melalui *file picker*.<br>Sistem memvalidasi seluruh path sumber dan tujuan valid; khusus mode Folder, mencegah folder tujuan berada di dalam folder sumber (anti-rekursi). |
| **FR-02** | **Dua Mode Penamaan (`Auto-Number` & `Custom List`)** | Mendukung dua mode penamaan:<br>1. **Auto-Number (Berurutan):** Mengatur *prefix*, *suffix*, angka awal (`start`), jumlah salinan (`count`), dan *zero-padding* (misal `01`–`14`).<br>2. **Custom List:** Mengetik/menempel daftar nama (1 baris = 1 item).<br>**Aturan Mode File:** Pada *Single File*, ekstensi asli (`.docx`, `.pdf`, dll.) otomatis dipertahankan. Pada *Multi-File*, setiap file mempertahankan nama dasar + ekstensinya lalu dibedakan melalui *placeholder* (`KE-X` → `KE-1`..`KE-14`) atau awalan/akhiran agar tidak saling menimpa. |
| **FR-03** | **Auto-Rename Placeholder pada File & Subfolder** | Opsi untuk mengganti teks *placeholder* tertentu (contoh: `KE-X`) dengan nilai dinamis (`KE-1` s/d `KE-14`). Berlaku pada nama file/subfolder di dalam hasil salinan folder maupun langsung pada nama file sumber di mode *File / Multi-File*. |
| **FR-04** | **Preview Sebelum Eksekusi** | Menampilkan daftar pratinjau folder/file target yang akan dibuat (untuk *Multi-File* menampilkan total `jumlah file × jumlah salinan`), contoh perubahan nama file, serta indikator peringatan jika ada konflik atau tabrakan nama target. |
| **FR-05** | **Kebijakan Penanganan Konflik** | Berlaku untuk folder maupun file target yang sudah ada:<br>- **Skip (Default):** Melewati item yang sudah ada agar data lama aman.<br>- **Overwrite:** Menimpa folder/file yang ada (wajib disertai dialog konfirmasi sebelum eksekusi).<br>- **Auto-Rename:** Menambahkan akhiran otomatis (misal `Tugas ke-1 (1)` atau `file (1).docx`). |
| **FR-06** | **Eksekusi Asinkron, Progress Bar, Log & Cancel** | Proses penyalinan berjalan di *background thread* sehingga GUI tetap responsif. Menampilkan *progress bar* persentase, log aktivitas singkat per item (folder/file), dan tombol **Cancel** untuk menghentikan proses di tengah jalan secara aman. |
| **FR-07** | **Ringkasan Hasil & Buka Folder Tujuan** | Setelah selesai (atau dibatalkan), aplikasi menampilkan ringkasan jumlah item (folder/file) yang berhasil dibuat, dilewati (*skipped*), atau gagal, serta tombol **Buka Folder Tujuan** yang langsung membuka lokasi hasil di Windows Explorer. |
| **FR-08** | **Simpan/Muat Preset Konfigurasi *(Opsional / Fase Berikutnya)*** | Pengguna dapat menyimpan konfigurasi penamaan dan *placeholder* ke file `.json` dan memuatnya kembali di lain waktu untuk mata kuliah atau proyek yang sama. |

---

## 4. Kebutuhan Nonfungsional

- **NFR-01 (Usability / Kemudahan Pakai):**
  - Antarmuka modern menggunakan **CustomTkinter** dengan dukungan tema **Dark / Light Mode**.
  - Alur penggunaan jelas dari atas ke bawah sehingga pengguna baru dapat memahami cara pakai dalam waktu kurang dari 1 menit.
- **NFR-02 (Performance / Kinerja):**
  - UI tidak boleh membeku (*freeze / Not Responding*) selama proses penyalinan file berukuran besar atau berjumlah banyak karena proses I/O dipisahkan ke *background thread*.
- **NFR-03 (Reliability & Safety / Keamanan Data):**
  - Folder dan file sumber diperlakukan strictly **read-only** (tidak pernah dimodifikasi atau dihapus).
  - Kebijakan konflik default adalah **Skip** untuk mencegah kehilangan data secara tidak sengaja.
  - Validasi nama folder/file target terhadap karakter ilegal Windows (`\ / : * ? " < > |`), nama kosong, serta deteksi tabrakan nama target (*duplicate target name*) di dalam satu batch *Multi-File* sebelum eksekusi dimulai.
  - Proteksi *destination-inside-source* pada mode Folder agar aplikasi tidak menyalin dirinya sendiri secara rekursif.
- **NFR-04 (Portability & Deployment):**
  - Dapat dijalankan langsung sebagai script Python (`python main.py`) dan dapat dikemas menjadi file executable mandiri (`.exe`) untuk Windows menggunakan **PyInstaller** tanpa perlu pengguna menginstal Python.
- **NFR-05 (Maintainability / Kemudahan Pengembangan):**
  - Kode disusun secara modular memisahkan lapisan data (`models/`), logika bisnis (`core/`), dan antarmuka (`ui/`), dilengkapi *type hints* dan *docstring* yang rapi agar mudah dipelajari dan dikembangkan oleh developer pemula.

---

## 5. Workflow atau Alur Kerja

Berikut adalah alur kerja aplikasi mulai dari input pengguna hingga penyalinan selesai:

```mermaid
flowchart TD
    A(["Mulai Aplikasi"]) --> B["Pilih Tipe Sumber (Folder / File 1 atau Banyak) & Tujuan"]
    B --> C{"Validasi Path?"}
    C -- "Tidak Valid / Rekursif" --> D["Tampilkan Pesan Error"] --> B
    C -- "Valid" --> E["Pilih Mode Penamaan (Auto-Number / Custom List)"]
    E --> F["Atur Opsi Auto-Rename Placeholder & Konflik"]
    F --> G["Generate Preview Daftar Target (Folder / File)"]
    G --> H{"Ada Error Validasi atau Tabrakan Nama?"}
    H -- "Ya" --> I["Tandai Error di Preview"] --> E
    H -- "Tidak" --> J{"Konflik Overwrite Dipilih?"}
    J -- "Ya" --> K{"Konfirmasi Pengguna?"}
    K -- "Batal" --> F
    K -- "Setuju" --> L["Jalankan Worker Thread (Background)"]
    J -- "Tidak (Skip / Auto-Rename)" --> L
    L --> M["Salin Folder/File & Rename Placeholder per Item"]
    M --> N{"User Tekan Cancel?"}
    N -- "Ya" --> O["Hentikan Loop dengan Aman"]
    N -- "Tidak" --> P{"Masih Ada Item?"}
    P -- "Ya" --> Q["Update Progress Bar & Log via Queue"] --> M
    P -- "Tidak" --> R["Tampilkan Ringkasan Hasil"]
    O --> R
    R --> S["Opsi Buka Folder Tujuan di Explorer"] --> T(["Selesai"])
```

### Penjelasan Alur Kerja
1. **Alur Normal:** Pengguna memilih tipe sumber (**Folder** atau **File** — bisa 1 atau banyak file), memilih sumber serta folder tujuan, menentukan pola penamaan dan aturan *placeholder* (`KE-X`), lalu memeriksa daftar hasil di **Preview**. Setelah yakin, pengguna menekan **Mulai Copy**. *Worker thread* memproses item (folder maupun file) satu per satu sambil mengirim pembaruan ke UI melalui `queue.Queue`.
2. **Penanganan Pembatalan & Error:** Jika tombol **Cancel** ditekan di tengah proses, *flag* pembatalan (`threading.Event`) aktif sehingga *worker* berhenti dengan rapi setelah menyelesaikan item yang sedang berjalan tanpa merusak sumber. Jika terjadi error izin akses (*permission error*) pada satu item, item tersebut dicatat sebagai gagal di log dan ringkasan, sementara item berikutnya tetap diproses.

---

## 6. Struktur dan Tipe Data

### Struktur Direktori Proyek yang Direncanakan
```text
Copy-folder/
├── docs/
│   └── spesifikasi-aplikasi.md
├── src/
│   ├── __init__.py
│   ├── main.py                 # Entry point aplikasi
│   ├── models/
│   │   ├── __init__.py
│   │   └── copy_models.py      # Enum & Dataclass konfigurasi/hasil
│   ├── core/
│   │   ├── __init__.py
│   │   ├── validator.py        # Validasi path, karakter ilegal Windows, anti-rekursi
│   │   ├── naming.py           # Generator nama folder & logika replace placeholder
│   │   └── copier.py           # Engine penyalinan asinkron + cancel + progress
│   └── ui/
│       ├── __init__.py
│       └── app_window.py       # Antarmuka utama CustomTkinter
├── tests/
│   ├── test_validator.py
│   ├── test_naming.py
│   └── test_copier.py
└── requirements.txt
```

### Definisi Tipe Data (`src/models/copy_models.py`)

```python
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Optional


class SourceType(Enum):
    FOLDER = "folder"           # Menyalin 1 folder beserta seluruh isinya
    FILES = "files"             # Menyalin 1 atau banyak file (multi-file)


class NamingMode(Enum):
    SEQUENCE = "sequence"       # Penamaan berurutan (prefix + angka + suffix)
    CUSTOM_LIST = "custom_list" # Daftar nama per baris


class ConflictPolicy(Enum):
    SKIP = "skip"               # Lewati jika target sudah ada (default)
    OVERWRITE = "overwrite"     # Timpa target yang sudah ada
    AUTO_RENAME = "auto_rename" # Tambah akhiran angka, misal "Nama (1)"


@dataclass
class CopyConfig:
    source_type: SourceType
    source_paths: list[Path]    # 1 path untuk FOLDER, >=1 path untuk FILES
    dest_dir: Path
    naming_mode: NamingMode
    conflict_policy: ConflictPolicy = ConflictPolicy.SKIP

    # Opsi untuk NamingMode.SEQUENCE
    prefix: str = ""
    suffix: str = ""
    start_number: int = 1
    count: int = 1
    zero_padding: int = 0  # 0 = tanpa padding (1, 2), 2 = dua digit (01, 02)

    # Opsi untuk NamingMode.CUSTOM_LIST
    custom_names: list[str] = field(default_factory=list)

    # Opsi Auto-Rename Placeholder pada nama file/subfolder
    enable_placeholder_rename: bool = False
    placeholder_pattern: str = ""
    replacement_prefix: str = ""


@dataclass
class PreviewItem:
    index: int
    source_path: Path
    target_name: str
    target_path: Path
    has_conflict: bool
    is_valid: bool
    error_message: Optional[str] = None
    sample_renamed_file: Optional[str] = None


@dataclass
class CopyResult:
    total_requested: int
    created_count: int = 0
    skipped_count: int = 0
    failed_count: int = 0
    cancelled: bool = False
    errors: list[str] = field(default_factory=list)
```

### Contoh Skema JSON Preset (Untuk Fitur Opsional `FR-08`)
```json
{
  "preset_name": "Template Sistem Operasi",
  "source_type": "folder",
  "naming_mode": "sequence",
  "prefix": "Tugas ke-",
  "suffix": "",
  "start_number": 1,
  "count": 14,
  "zero_padding": 0,
  "enable_placeholder_rename": true,
  "placeholder_pattern": "KE-X",
  "replacement_prefix": "KE-",
  "conflict_policy": "skip"
}
```

---

## 7. Teknologi yang Digunakan

| Teknologi / Library | Fungsi | Alasan Pemilihan |
| :--- | :--- | :--- |
| **Python 3.10+** *(terpasang v3.14.7)* | Bahasa pemrograman utama | Sintaks bersih, mudah dipelajari dev pemula, kaya pustaka standar untuk manipulasi file, dan relevan untuk perkuliahan Informatika. |
| **CustomTkinter** | Framework GUI Desktop | Dibangun di atas Tkinter standar namun dengan tampilan modern, mendukung *dark/light mode*, dan tidak memerlukan setup berat seperti Electron/Tauri. |
| **Python Standard Library** (`pathlib`, `shutil`, `threading`, `queue`, `dataclasses`, `enum`, `json`, `re`) | Operasi folder (`shutil.copytree`), file (`shutil.copy2`), konkurensi, struktur data, dan validasi | Tidak perlu dependensi eksternal tambahan untuk logika inti; `pathlib` aman menangani path Windows dan `threading`/`queue` menjaga UI tetap responsif. |
| **pytest** | Framework pengujian otomatis | Penulisan *unit test* dan *integration test* sangat ringkas, mendukung fixture `tmp_path` untuk menguji operasi file secara aman tanpa mengotori folder asli. |
| **PyInstaller** | Packaging aplikasi ke `.exe` | Memungkinkan aplikasi didistribusikan sebagai satu file `.exe` di Windows agar bisa dijalankan cukup dengan klik dua kali. |
| **Git** | Version control | Melatih praktik standar industri untuk mencatat riwayat perubahan kode (*commit*) sejak proyek awal. |

---

## 8. Rencana Pengujian

### Strategi Pengujian
1. **Unit Testing (`pytest`):** Menguji fungsi murni pada modul `validator.py` dan `naming.py` (pembuatan daftar nama, *zero-padding*, validasi karakter ilegal, deteksi path rekursif, dan penggantian *placeholder*).
2. **Integration Testing (`pytest` + `tmp_path`):** Menguji `copier.py` menggunakan direktori sementara yang menyerupai struktur nyata `Sistem Operasi` (lengkap dengan 4 subfolder dan 4 file `.docx` bertanda `KE-X`), memverifikasi hasil salinan, kebijakan konflik, serta memastikan folder sumber tidak berubah.
3. **Manual / UI Testing:** Menguji langsung tampilan CustomTkinter pada Windows, responsivitas tombol saat proses berjalan, perilaku tombol **Cancel**, serta pembukaan folder hasil di Windows Explorer.

### Daftar Skenario Uji (*Test Cases*)

| ID | Skenario Pengujian | Input / Kondisi | Hasil yang Diharapkan |
| :--- | :--- | :--- | :--- |
| **TC-01** | Penamaan berurutan standar | Prefix `"Tugas ke-"`, start `1`, count `14`, padding `0` | Menghasilkan tepat 14 nama: `Tugas ke-1` s/d `Tugas ke-14`. |
| **TC-02** | Penamaan berurutan dengan *zero-padding* | Prefix `"Pertemuan_"`, start `1`, count `10`, padding `2` | Menghasilkan `Pertemuan_01` s/d `Pertemuan_10`. |
| **TC-03** | Penamaan *Custom List* | Daftar teks 3 baris (termasuk baris kosong & spasi berlebih) | Baris kosong diabaikan, spasi di awal/akhir dipangkas, menghasilkan 3 folder sesuai teks. |
| **TC-04** | Auto-rename *placeholder* di dalam file & subfolder | File `TUGAS RESUME_KE-X_Zidane.docx`, pattern `KE-X`, replacement `KE-5` | File pada salinan ke-5 otomatis bernama `TUGAS RESUME_KE-5_Zidane.docx`. |
| **TC-05** | Validasi karakter ilegal Windows | Nama folder mengandung `:`, `*`, `?`, `<`, `>`, atau `\|` | Validator menandai item tidak valid dan mencegah eksekusi sebelum diperbaiki. |
| **TC-06** | Proteksi *destination-inside-source* | `dest_dir` dipilih berada di dalam `source_dir` | Sistem menolak konfigurasi dan menampilkan pesan error anti-rekursi. |
| **TC-07** | Kebijakan konflik `Skip`, `Overwrite`, `Auto-Rename` | Folder target `Tugas ke-1` sudah ada di tujuan | `Skip`: dilewati; `Overwrite`: ditimpa setelah konfirmasi; `Auto-Rename`: dibuat sebagai `Tugas ke-1 (1)`. |
| **TC-08** | Pembatalan di tengah proses (*Cancel*) | Menekan tombol Cancel saat menyalin 20 folder | Proses berhenti aman tanpa error *crash*; `CopyResult.cancelled == True` dan jumlah item tercatat akurat. |
| **TC-09** | Responsivitas UI saat beban besar | Menyalin folder berisi banyak file via GUI | *Progress bar* bergerak halus dan jendela aplikasi tetap bisa digeser/diklik (tidak *freeze*). |
| **TC-10** | Integritas folder & file sumber | Menjalankan batch copy & auto-rename lengkap | Isi, nama file, dan timestamp sumber tetap utuh 100% (*read-only*). |
| **TC-11** | Copy *Single File* berurutan | Sumber 1 file `Resume.docx`, mode `FILES`, prefix `"Tugas_"`, start `1`, count `5` | Menghasilkan 5 file (`Tugas_1.docx` s/d `Tugas_5.docx`) dengan ekstensi `.docx` tetap terjaga. |
| **TC-12** | Copy *Multi-File* dengan *placeholder* | Sumber 4 file `.docx` bertanda `KE-X`, mode `FILES`, count `14`, pattern `KE-X` | Menghasilkan `4 × 14 = 56` file di folder tujuan (`KE-1` s/d `KE-14` untuk tiap jenis file). |
| **TC-13** | Deteksi tabrakan nama & konflik pada *Multi-File* | 2 file sumber menghasilkan nama target identik, atau file target sudah ada | Validator menandai tabrakan nama di *preview*; konflik file mengikuti `Skip`/`Overwrite`/`Auto-Rename` (`file (1).docx`). |
