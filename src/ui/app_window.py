"""CustomTkinter GUI window for MalasNgopy."""

import os
import queue
import threading
from pathlib import Path
from tkinter import filedialog, messagebox
from typing import Optional

import customtkinter as ctk

from src.core.copier import execute_copy
from src.core.naming import generate_preview_items
from src.core.validator import validate_config_paths
from src.models.copy_models import (
    ConflictPolicy,
    CopyConfig,
    CopyResult,
    NamingMode,
    PreviewItem,
    SourceType,
)


class MalasNgopyApp(ctk.CTk):
    """Main desktop window for batch copying folders and files."""

    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.title("MalasNgopy")
        self.geometry("980x720")
        self.minsize(840, 620)

        self._source_paths: list[Path] = []
        self._preview_items: list[PreviewItem] = []
        self._ui_queue: queue.Queue[tuple[str, object]] = queue.Queue()
        self._cancel_event: Optional[threading.Event] = None
        self._is_running = False

        self._build_layout()

    def _build_layout(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header bar
        header = ctk.CTkFrame(self, corner_radius=8)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=14, pady=(12, 6))
        header.grid_columnconfigure(0, weight=1)

        title_lbl = ctk.CTkLabel(
            header,
            text="MalasNgopy",
            font=ctk.CTkFont(size=18, weight="bold"),
        )
        title_lbl.grid(row=0, column=0, sticky="w", padx=14, pady=10)

        self.theme_switch = ctk.CTkSwitch(
            header,
            text="Dark Mode",
            command=self._toggle_theme,
        )
        self.theme_switch.grid(row=0, column=1, sticky="e", padx=14, pady=10)
        if ctk.get_appearance_mode().lower() == "dark":
            self.theme_switch.select()

        # Left column: Configuration
        left_frame = ctk.CTkScrollableFrame(self, label_text="Konfigurasi")
        left_frame.grid(row=1, column=0, sticky="nsew", padx=(14, 6), pady=(6, 14))
        left_frame.grid_columnconfigure(0, weight=1)

        self._build_source_section(left_frame)
        self._build_dest_section(left_frame)
        self._build_naming_section(left_frame)
        self._build_placeholder_section(left_frame)
        self._build_conflict_section(left_frame)

        # Right column: Preview, Progress & Log
        right_frame = ctk.CTkFrame(self)
        right_frame.grid(row=1, column=1, sticky="nsew", padx=(6, 14), pady=(6, 14))
        right_frame.grid_columnconfigure(0, weight=1)
        right_frame.grid_rowconfigure(2, weight=3)
        right_frame.grid_rowconfigure(5, weight=2)

        self._build_right_panel(right_frame)

    def _build_source_section(self, parent: ctk.CTkScrollableFrame) -> None:
        sec = ctk.CTkFrame(parent)
        sec.grid(row=0, column=0, sticky="ew", padx=6, pady=(4, 8))
        sec.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(sec, text="1. Sumber (Template)", font=ctk.CTkFont(weight="bold")).grid(
            row=0, column=0, sticky="w", padx=10, pady=(8, 4)
        )

        self.source_type_var = ctk.StringVar(value="Folder")
        self.source_type_seg = ctk.CTkSegmentedButton(
            sec,
            values=["Folder", "File (1 / Banyak)"],
            variable=self.source_type_var,
            command=self._on_source_type_change,
        )
        self.source_type_seg.grid(row=1, column=0, sticky="ew", padx=10, pady=4)

        self.pick_source_btn = ctk.CTkButton(
            sec, text="Pilih Folder Sumber...", command=self._pick_source
        )
        self.pick_source_btn.grid(row=2, column=0, sticky="ew", padx=10, pady=4)

        self.source_summary_lbl = ctk.CTkLabel(
            sec,
            text="Belum ada sumber dipilih",
            anchor="w",
            justify="left",
            wraplength=360,
            text_color="gray",
        )
        self.source_summary_lbl.grid(row=3, column=0, sticky="ew", padx=10, pady=(2, 8))

    def _build_dest_section(self, parent: ctk.CTkScrollableFrame) -> None:
        sec = ctk.CTkFrame(parent)
        sec.grid(row=1, column=0, sticky="ew", padx=6, pady=8)
        sec.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(sec, text="2. Folder Tujuan", font=ctk.CTkFont(weight="bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", padx=10, pady=(8, 4)
        )

        self.dest_entry = ctk.CTkEntry(sec, placeholder_text="Pilih folder tujuan hasil copy...")
        self.dest_entry.grid(row=1, column=0, sticky="ew", padx=(10, 4), pady=(4, 10))

        self.pick_dest_btn = ctk.CTkButton(
            sec, text="Pilih...", width=80, command=self._pick_dest
        )
        self.pick_dest_btn.grid(row=1, column=1, padx=(4, 10), pady=(4, 10))

    def _build_naming_section(self, parent: ctk.CTkScrollableFrame) -> None:
        sec = ctk.CTkFrame(parent)
        sec.grid(row=2, column=0, sticky="ew", padx=6, pady=8)
        sec.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(sec, text="3. Mode Penamaan", font=ctk.CTkFont(weight="bold")).grid(
            row=0, column=0, sticky="w", padx=10, pady=(8, 4)
        )

        self.naming_mode_var = ctk.StringVar(value="Auto-Number")
        self.naming_seg = ctk.CTkSegmentedButton(
            sec,
            values=["Auto-Number", "Custom List"],
            variable=self.naming_mode_var,
            command=self._on_naming_mode_change,
        )
        self.naming_seg.grid(row=1, column=0, sticky="ew", padx=10, pady=4)

        # Auto-Number container
        self.seq_frame = ctk.CTkFrame(sec, fg_color="transparent")
        self.seq_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=(4, 8))
        self.seq_frame.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(self.seq_frame, text="Prefix (Awalan, opsional):").grid(
            row=0, column=0, sticky="w"
        )
        ctk.CTkLabel(self.seq_frame, text="Suffix (Akhiran, opsional):").grid(
            row=0, column=1, sticky="w", padx=(8, 0)
        )

        self.prefix_entry = ctk.CTkEntry(
            self.seq_frame, placeholder_text="opsional, contoh: Tugas ke-"
        )
        self.prefix_entry.grid(row=1, column=0, sticky="ew", pady=(2, 6))

        self.suffix_entry = ctk.CTkEntry(self.seq_frame, placeholder_text="opsional")
        self.suffix_entry.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=(2, 6))

        sub_row = ctk.CTkFrame(self.seq_frame, fg_color="transparent")
        sub_row.grid(row=2, column=0, columnspan=2, sticky="ew")
        sub_row.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(sub_row, text="Mulai:").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(sub_row, text="Jumlah:").grid(row=0, column=1, sticky="w", padx=6)
        ctk.CTkLabel(sub_row, text="Zero-Pad (opsional):").grid(row=0, column=2, sticky="w")

        self.start_entry = ctk.CTkEntry(sub_row, placeholder_text="contoh: 1")
        self.start_entry.grid(row=1, column=0, sticky="ew")

        self.count_entry = ctk.CTkEntry(sub_row, placeholder_text="contoh: 10")
        self.count_entry.grid(row=1, column=1, sticky="ew", padx=6)

        self.pad_entry = ctk.CTkEntry(sub_row, placeholder_text="opsional (0)")
        self.pad_entry.grid(row=1, column=2, sticky="ew")

        # Custom List container (hidden initially)
        self.custom_frame = ctk.CTkFrame(sec, fg_color="transparent")
        self.custom_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self.custom_frame,
            text="Daftar Nama (1 baris = 1 nama):",
        ).grid(row=0, column=0, sticky="w")
        self.custom_textbox = ctk.CTkTextbox(self.custom_frame, height=110)
        self.custom_textbox.grid(row=1, column=0, sticky="ew", pady=(4, 4))

    def _build_placeholder_section(self, parent: ctk.CTkScrollableFrame) -> None:
        sec = ctk.CTkFrame(parent)
        sec.grid(row=3, column=0, sticky="ew", padx=6, pady=8)
        sec.grid_columnconfigure((0, 1), weight=1)

        self.placeholder_var = ctk.BooleanVar(value=False)
        self.placeholder_chk = ctk.CTkCheckBox(
            sec,
            text="4. Auto-Rename Placeholder pada File/Subfolder",
            variable=self.placeholder_var,
            command=self._on_placeholder_toggle,
        )
        self.placeholder_chk.grid(row=0, column=0, columnspan=2, sticky="w", padx=10, pady=(8, 4))

        ctk.CTkLabel(sec, text="Pola dicari:").grid(row=1, column=0, sticky="w", padx=(10, 4))
        ctk.CTkLabel(sec, text="Awalan pengganti:").grid(row=1, column=1, sticky="w", padx=(4, 10))

        self.pattern_entry = ctk.CTkEntry(
            sec, placeholder_text="contoh: KE-X", state="disabled"
        )
        self.pattern_entry.grid(row=2, column=0, sticky="ew", padx=(10, 4), pady=(2, 10))

        self.repl_prefix_entry = ctk.CTkEntry(
            sec, placeholder_text="opsional, contoh: KE-", state="disabled"
        )
        self.repl_prefix_entry.grid(row=2, column=1, sticky="ew", padx=(4, 10), pady=(2, 10))

    def _build_conflict_section(self, parent: ctk.CTkScrollableFrame) -> None:
        sec = ctk.CTkFrame(parent)
        sec.grid(row=4, column=0, sticky="ew", padx=6, pady=(8, 4))
        sec.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(sec, text="5. Jika Target Sudah Ada (Konflik)", font=ctk.CTkFont(weight="bold")).grid(
            row=0, column=0, sticky="w", padx=10, pady=(8, 4)
        )

        self.conflict_var = ctk.StringVar(value="Skip (Lewati)")
        self.conflict_menu = ctk.CTkOptionMenu(
            sec,
            values=["Skip (Lewati)", "Auto-Rename (Tambah Angka)", "Overwrite (Timpa)"],
            variable=self.conflict_var,
        )
        self.conflict_menu.grid(row=1, column=0, sticky="ew", padx=10, pady=(2, 10))

    def _build_right_panel(self, parent: ctk.CTkFrame) -> None:
        btn_row = ctk.CTkFrame(parent, fg_color="transparent")
        btn_row.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
        btn_row.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.preview_btn = ctk.CTkButton(btn_row, text="Preview", command=self._on_preview)
        self.preview_btn.grid(row=0, column=0, sticky="ew", padx=(0, 4))

        self.start_btn = ctk.CTkButton(
            btn_row, text="Mulai Copy", fg_color="#2e7d32", hover_color="#1b5e20", command=self._on_start
        )
        self.start_btn.grid(row=0, column=1, sticky="ew", padx=4)

        self.cancel_btn = ctk.CTkButton(
            btn_row,
            text="Cancel",
            fg_color="#c62828",
            hover_color="#8e0000",
            state="disabled",
            command=self._on_cancel,
        )
        self.cancel_btn.grid(row=0, column=2, sticky="ew", padx=4)

        self.open_dest_btn = ctk.CTkButton(
            btn_row, text="Buka Tujuan", command=self._open_dest_folder
        )
        self.open_dest_btn.grid(row=0, column=3, sticky="ew", padx=(4, 0))

        ctk.CTkLabel(parent, text="Preview Hasil:", font=ctk.CTkFont(weight="bold")).grid(
            row=1, column=0, sticky="w", padx=10, pady=(4, 2)
        )
        self.preview_box = ctk.CTkTextbox(parent, state="disabled")
        self.preview_box.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 8))

        self.progress_bar = ctk.CTkProgressBar(parent)
        self.progress_bar.set(0)
        self.progress_bar.grid(row=3, column=0, sticky="ew", padx=10, pady=(2, 2))

        self.status_lbl = ctk.CTkLabel(parent, text="Siap.", anchor="w")
        self.status_lbl.grid(row=4, column=0, sticky="ew", padx=10, pady=(0, 4))

        self.log_box = ctk.CTkTextbox(parent, height=140, state="disabled")
        self.log_box.grid(row=5, column=0, sticky="nsew", padx=10, pady=(0, 10))

    def _toggle_theme(self) -> None:
        if self.theme_switch.get() == 1:
            ctk.set_appearance_mode("Dark")
        else:
            ctk.set_appearance_mode("Light")

    def _on_source_type_change(self, value: str) -> None:
        self._source_paths = []
        self.source_summary_lbl.configure(text="Belum ada sumber dipilih", text_color="gray")
        if value == "Folder":
            self.pick_source_btn.configure(text="Pilih Folder Sumber...")
        else:
            self.pick_source_btn.configure(text="Pilih File Sumber (1 / Banyak)...")

    def _on_naming_mode_change(self, value: str) -> None:
        if value == "Auto-Number":
            self.custom_frame.grid_forget()
            self.seq_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=(4, 8))
        else:
            self.seq_frame.grid_forget()
            self.custom_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=(4, 8))

    def _on_placeholder_toggle(self) -> None:
        state = "normal" if self.placeholder_var.get() else "disabled"
        self.pattern_entry.configure(state=state)
        self.repl_prefix_entry.configure(state=state)

    def _pick_source(self) -> None:
        if self.source_type_var.get() == "Folder":
            selected = filedialog.askdirectory(title="Pilih Folder Sumber (Template)")
            if selected:
                path = Path(selected)
                self._source_paths = [path]
                self.source_summary_lbl.configure(text=f"Folder: {path}", text_color=("black", "white"))
        else:
            selected_files = filedialog.askopenfilenames(title="Pilih 1 atau Banyak File Sumber")
            if selected_files:
                self._source_paths = [Path(p) for p in selected_files]
                if len(self._source_paths) == 1:
                    text = f"1 file: {self._source_paths[0].name}"
                else:
                    names = ", ".join(p.name for p in self._source_paths[:3])
                    extra = f" (+{len(self._source_paths) - 3} lainnya)" if len(self._source_paths) > 3 else ""
                    text = f"{len(self._source_paths)} file: {names}{extra}"
                self.source_summary_lbl.configure(text=text, text_color=("black", "white"))

    def _pick_dest(self) -> None:
        selected = filedialog.askdirectory(title="Pilih Folder Tujuan")
        if selected:
            self.dest_entry.delete(0, "end")
            self.dest_entry.insert(0, selected)

    def _build_config(self) -> Optional[CopyConfig]:
        source_type = (
            SourceType.FOLDER if self.source_type_var.get() == "Folder" else SourceType.FILES
        )
        naming_mode = (
            NamingMode.SEQUENCE
            if self.naming_mode_var.get() == "Auto-Number"
            else NamingMode.CUSTOM_LIST
        )

        conflict_map = {
            "Skip (Lewati)": ConflictPolicy.SKIP,
            "Auto-Rename (Tambah Angka)": ConflictPolicy.AUTO_RENAME,
            "Overwrite (Timpa)": ConflictPolicy.OVERWRITE,
        }
        conflict_policy = conflict_map[self.conflict_var.get()]

        form_errors: list[str] = []
        if not self._source_paths:
            form_errors.append("Sumber (folder/file) wajib dipilih.")

        dest_text = self.dest_entry.get().strip()
        if not dest_text:
            form_errors.append("Folder tujuan wajib dipilih.")

        start_num = 1
        count_num = 1
        pad_num = 0

        if naming_mode == NamingMode.SEQUENCE:
            start_text = self.start_entry.get().strip()
            count_text = self.count_entry.get().strip()
            pad_text = self.pad_entry.get().strip()

            if not start_text:
                form_errors.append("Field 'Mulai' wajib diisi.")
            else:
                try:
                    start_num = int(start_text)
                except ValueError:
                    form_errors.append("Field 'Mulai' harus berupa angka bulat.")

            if not count_text:
                form_errors.append("Field 'Jumlah' wajib diisi.")
            else:
                try:
                    count_num = int(count_text)
                except ValueError:
                    form_errors.append("Field 'Jumlah' harus berupa angka bulat.")

            if pad_text:
                try:
                    pad_num = int(pad_text)
                except ValueError:
                    form_errors.append("Field 'Zero-Pad' harus berupa angka bulat.")

        use_placeholder = self.placeholder_var.get()
        pattern_text = self.pattern_entry.get().strip()
        if use_placeholder and not pattern_text:
            form_errors.append(
                "Field 'Pola dicari' wajib diisi jika Auto-Rename Placeholder aktif."
            )

        if form_errors:
            self._set_preview_text("\n".join(f"[ERROR] {e}" for e in form_errors))
            messagebox.showerror("Input Belum Lengkap", "\n".join(form_errors))
            return None

        dest_dir: Optional[Path] = Path(dest_text) if dest_text else None
        custom_lines = self.custom_textbox.get("1.0", "end").splitlines()

        return CopyConfig(
            source_type=source_type,
            source_paths=list(self._source_paths),
            dest_dir=dest_dir,
            naming_mode=naming_mode,
            conflict_policy=conflict_policy,
            prefix=self.prefix_entry.get(),
            suffix=self.suffix_entry.get(),
            start_number=start_num,
            count=count_num,
            zero_padding=pad_num,
            custom_names=custom_lines,
            enable_placeholder_rename=use_placeholder,
            placeholder_pattern=pattern_text,
            replacement_prefix=self.repl_prefix_entry.get(),
        )

    def _on_preview(self) -> bool:
        config = self._build_config()
        if not config:
            return False

        errors = validate_config_paths(config)
        if errors:
            self._set_preview_text("\n".join(f"[ERROR] {e}" for e in errors))
            messagebox.showerror("Validasi Gagal", "\n".join(errors))
            return False

        items = generate_preview_items(config)
        self._preview_items = items

        lines: list[str] = [f"Total target yang akan dibuat: {len(items)} item\n"]
        for item in items:
            tags: list[str] = []
            if not item.is_valid:
                tags.append(f"ERROR: {item.error_message}")
            elif item.has_conflict:
                tags.append("KONFLIK")
            tag_str = f" [{' | '.join(tags)}]" if tags else ""
            sample = f" -> contoh file: {item.sample_renamed_file}" if item.sample_renamed_file else ""
            lines.append(f"{item.index}. {item.target_name}{tag_str}{sample}")

        self._set_preview_text("\n".join(lines))
        return True

    def _on_start(self) -> None:
        if self._is_running:
            return
        if not self._on_preview():
            return

        config = self._build_config()
        if not config or not self._preview_items:
            return

        invalid_items = [it for it in self._preview_items if not it.is_valid]
        if invalid_items:
            details = "\n".join(
                f"• Item #{it.index} ('{it.target_name}'): {it.error_message}"
                for it in invalid_items[:8]
            )
            if len(invalid_items) > 8:
                details += f"\n... dan {len(invalid_items) - 8} error lainnya (lihat panel Preview)."
            messagebox.showerror(
                "Preview Memiliki Error",
                f"Ditemukan {len(invalid_items)} item tidak valid:\n\n{details}\n\nPerbaiki konfigurasi sebelum memulai.",
            )
            return

        has_conflicts = any(it.has_conflict for it in self._preview_items)
        if config.conflict_policy == ConflictPolicy.OVERWRITE and has_conflicts:
            confirmed = messagebox.askyesno(
                "Konfirmasi Timpa (Overwrite)",
                "Beberapa folder/file target sudah ada dan akan DITIMPA permanen. Lanjutkan?",
            )
            if not confirmed:
                return

        self._is_running = True
        self._cancel_event = threading.Event()
        self._set_controls_running(True)
        self.progress_bar.set(0)
        self.status_lbl.configure(text="Memulai proses penyalinan...")
        self._clear_log()

        worker = threading.Thread(
            target=self._run_copy_worker,
            args=(config, list(self._preview_items), self._cancel_event),
            daemon=True,
        )
        worker.start()
        self.after(50, self._poll_queue)

    def _run_copy_worker(
        self,
        config: CopyConfig,
        items: list[PreviewItem],
        cancel_event: threading.Event,
    ) -> None:
        def on_progress(done: int, total: int, label: str) -> None:
            self._ui_queue.put(("progress", (done, total, label)))

        def on_log(msg: str) -> None:
            self._ui_queue.put(("log", msg))

        result = execute_copy(
            config=config,
            items=items,
            progress_callback=on_progress,
            log_callback=on_log,
            cancel_event=cancel_event,
        )
        self._ui_queue.put(("done", result))

    def _poll_queue(self) -> None:
        try:
            while True:
                kind, payload = self._ui_queue.get_nowait()
                if kind == "progress":
                    done, total, label = payload  # type: ignore[misc]
                    ratio = (done / total) if total > 0 else 0
                    self.progress_bar.set(ratio)
                    self.status_lbl.configure(text=f"Memproses ({done}/{total}): {label}")
                elif kind == "log":
                    self._append_log(str(payload))
                elif kind == "done":
                    self._on_worker_finished(payload)  # type: ignore[arg-type]
                    return
        except queue.Empty:
            pass

        if self._is_running:
            self.after(50, self._poll_queue)

    def _on_worker_finished(self, result: CopyResult) -> None:
        self._is_running = False
        self._set_controls_running(False)
        status = "Dibatalkan" if result.cancelled else "Selesai"
        summary = (
            f"{status} — Dibuat: {result.created_count}, "
            f"Dilewati: {result.skipped_count}, Gagal: {result.failed_count}"
        )
        self.status_lbl.configure(text=summary)
        self._append_log(f"--- {summary} ---")
        messagebox.showinfo("Ringkasan Hasil", summary)

    def _on_cancel(self) -> None:
        if self._cancel_event:
            self._cancel_event.set()
            self.status_lbl.configure(text="Membatalkan proses...")
            self.cancel_btn.configure(state="disabled")

    def _open_dest_folder(self) -> None:
        dest = self.dest_entry.get().strip()
        if not dest or not Path(dest).exists():
            messagebox.showwarning("Folder Tidak Ditemukan", "Folder tujuan belum ada atau belum dipilih.")
            return
        os.startfile(dest)  # type: ignore[attr-defined]

    def _set_controls_running(self, running: bool) -> None:
        state_normal = "disabled" if running else "normal"
        self.start_btn.configure(state=state_normal)
        self.preview_btn.configure(state=state_normal)
        self.pick_source_btn.configure(state=state_normal)
        self.pick_dest_btn.configure(state=state_normal)
        self.cancel_btn.configure(state="normal" if running else "disabled")

    def _set_preview_text(self, text: str) -> None:
        self.preview_box.configure(state="normal")
        self.preview_box.delete("1.0", "end")
        self.preview_box.insert("1.0", text)
        self.preview_box.configure(state="disabled")

    def _clear_log(self) -> None:
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

    def _append_log(self, msg: str) -> None:
        self.log_box.configure(state="normal")
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")
