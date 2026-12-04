"""Validation helpers for paths and Windows filenames."""

from pathlib import Path
from typing import Optional

from src.models.copy_models import CopyConfig, NamingMode, SourceType

ILLEGAL_WINDOWS_CHARS = set('\\/:*?"<>|')
RESERVED_WINDOWS_NAMES = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


def validate_item_name(name: str) -> Optional[str]:
    """Return an Indonesian error message if a Windows folder/file name is invalid."""
    if not name or not name.strip():
        return "Nama tidak boleh kosong."

    if name.endswith(" ") or name.endswith("."):
        return "Nama tidak boleh diakhiri spasi atau titik."

    bad_chars = sorted(ch for ch in name if ch in ILLEGAL_WINDOWS_CHARS)
    if bad_chars:
        joined = " ".join(bad_chars)
        return f"Mengandung karakter ilegal Windows: {joined}"

    stem = name.split(".", 1)[0].strip().upper()
    if stem in RESERVED_WINDOWS_NAMES:
        return f"'{stem}' adalah nama terlarang di Windows."

    return None


def is_subpath(child: Path, parent: Path) -> bool:
    """Return True if child is the same as or inside parent."""
    resolved_child = child.resolve()
    resolved_parent = parent.resolve()
    return resolved_child == resolved_parent or resolved_child.is_relative_to(resolved_parent)


def validate_config_paths(config: CopyConfig) -> list[str]:
    """Validate source, destination, and naming configuration."""
    errors: list[str] = []

    if not config.source_paths:
        errors.append("Belum ada folder atau file sumber yang dipilih.")

    dest_is_valid = config.dest_dir is not None and config.dest_dir != Path(".")
    if not dest_is_valid:
        errors.append("Folder tujuan belum dipilih.")
    elif config.dest_dir.exists() and not config.dest_dir.is_dir():
        errors.append("Path tujuan bukan sebuah folder.")

    if config.source_type == SourceType.FOLDER:
        if len(config.source_paths) != 1:
            errors.append("Mode Folder hanya mendukung tepat 1 folder sumber.")
        else:
            src_dir = config.source_paths[0]
            if not src_dir.exists() or not src_dir.is_dir():
                errors.append(f"Folder sumber tidak ditemukan: {src_dir}")
            elif dest_is_valid and is_subpath(config.dest_dir, src_dir):  # type: ignore[arg-type]
                errors.append(
                    "Folder tujuan tidak boleh sama dengan atau berada di dalam folder sumber (anti-rekursi)."
                )
    elif config.source_type == SourceType.FILES:
        for src_file in config.source_paths:
            if not src_file.exists() or not src_file.is_file():
                errors.append(f"File sumber tidak ditemukan: {src_file}")

    if config.naming_mode == NamingMode.SEQUENCE:
        if config.count < 1:
            errors.append("Jumlah salinan minimal 1.")
        if config.zero_padding < 0:
            errors.append("Zero-padding tidak boleh negatif.")
    elif config.naming_mode == NamingMode.CUSTOM_LIST:
        cleaned = [line.strip() for line in config.custom_names if line.strip()]
        if not cleaned:
            errors.append("Daftar nama custom masih kosong.")

    if config.enable_placeholder_rename and not config.placeholder_pattern.strip():
        errors.append(
            "Pola dicari (placeholder) wajib diisi jika Auto-Rename Placeholder aktif."
        )

    return errors
