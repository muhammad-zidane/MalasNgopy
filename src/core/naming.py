"""Naming, placeholder replacement, and preview generation."""

import os
from pathlib import Path
from typing import Optional

from src.core.validator import validate_item_name
from src.models.copy_models import CopyConfig, NamingMode, PreviewItem, SourceType


def clean_custom_names(raw_names: list[str]) -> list[str]:
    """Strip whitespace and remove blank lines from custom name entries."""
    return [line.strip() for line in raw_names if line.strip()]


def format_number(num: int, zero_padding: int) -> str:
    """Format an integer with optional zero padding."""
    if zero_padding > 0:
        return str(num).zfill(zero_padding)
    return str(num)


def apply_placeholder(text: str, pattern: str, replacement: str) -> str:
    """Replace placeholder pattern inside text when pattern is non-empty."""
    if not pattern:
        return text
    return text.replace(pattern, replacement)


def resolve_auto_rename_path(target_path: Path, is_file: bool) -> Path:
    """Generate a non-conflicting path by appending ' (1)', ' (2)', etc."""
    if not target_path.exists():
        return target_path

    parent = target_path.parent
    counter = 1
    if is_file:
        stem = target_path.stem
        suffix = target_path.suffix
        while True:
            candidate = parent / f"{stem} ({counter}){suffix}"
            if not candidate.exists():
                return candidate
            counter += 1
    else:
        name = target_path.name
        while True:
            candidate = parent / f"{name} ({counter})"
            if not candidate.exists():
                return candidate
            counter += 1


def _find_sample_placeholder_file(source_dir: Path, pattern: str) -> Optional[str]:
    """Find the first filename inside source_dir that contains pattern."""
    if not pattern or not source_dir.is_dir():
        return None
    for _, _, filenames in os.walk(source_dir):
        for fname in sorted(filenames):
            if pattern in fname:
                return fname
    return None


def _build_entries(config: CopyConfig) -> list[tuple[Optional[int], str, str, str]]:
    """Build (copy_number, num_or_label_token, folder_or_base_label, replacement_value)."""
    entries: list[tuple[Optional[int], str, str, str]] = []
    if config.naming_mode == NamingMode.SEQUENCE:
        for offset in range(max(0, config.count)):
            num = config.start_number + offset
            num_str = format_number(num, config.zero_padding)
            label = f"{config.prefix}{num_str}{config.suffix}"
            replacement = f"{config.replacement_prefix}{num_str}"
            entries.append((num, num_str, label, replacement))
    else:
        for name in clean_custom_names(config.custom_names):
            replacement = f"{config.replacement_prefix}{name}"
            entries.append((None, name, name, replacement))
    return entries


def generate_preview_items(config: CopyConfig) -> list[PreviewItem]:
    """Generate preview items for Folder, Single File, or Multi-File copy."""
    if config.dest_dir is None or config.dest_dir == Path("."):
        raise ValueError("Folder tujuan belum dipilih.")

    entries = _build_entries(config)
    items: list[PreviewItem] = []

    if config.source_type == SourceType.FOLDER:
        src_dir = config.source_paths[0]
        sample_file = (
            _find_sample_placeholder_file(src_dir, config.placeholder_pattern)
            if config.enable_placeholder_rename
            else None
        )
        for idx, (copy_num, _, label, replacement) in enumerate(entries, start=1):
            target_name = label
            target_path = config.dest_dir / target_name
            err = validate_item_name(target_name)
            sample_renamed = (
                apply_placeholder(sample_file, config.placeholder_pattern, replacement)
                if sample_file
                else None
            )
            items.append(
                PreviewItem(
                    index=idx,
                    copy_number=copy_num,
                    replacement_value=replacement,
                    source_path=src_dir,
                    target_name=target_name,
                    target_path=target_path,
                    has_conflict=target_path.exists(),
                    is_valid=err is None,
                    error_message=err,
                    sample_renamed_file=sample_renamed,
                )
            )
    else:
        single_file_mode = len(config.source_paths) == 1
        item_idx = 0
        for src_file in config.source_paths:
            ext = src_file.suffix
            stem = src_file.stem
            for copy_num, token, label, replacement in entries:
                item_idx += 1
                pattern = config.placeholder_pattern
                use_placeholder = (
                    config.enable_placeholder_rename
                    and bool(pattern)
                    and (pattern in stem)
                )

                if single_file_mode:
                    if use_placeholder:
                        target_name = apply_placeholder(stem, pattern, replacement) + ext
                    else:
                        if ext and label.lower().endswith(ext.lower()):
                            target_name = label
                        else:
                            target_name = f"{label}{ext}"
                else:
                    if use_placeholder:
                        target_name = apply_placeholder(stem, pattern, replacement) + ext
                    else:
                        target_name = f"{stem}_{token}{ext}"

                target_path = config.dest_dir / target_name
                err = validate_item_name(target_name)
                items.append(
                    PreviewItem(
                        index=item_idx,
                        copy_number=copy_num,
                        replacement_value=replacement,
                        source_path=src_file,
                        target_name=target_name,
                        target_path=target_path,
                        has_conflict=target_path.exists(),
                        is_valid=err is None,
                        error_message=err,
                    )
                )

    # Detect intra-batch target collisions (case-insensitive on Windows)
    groups: dict[str, list[PreviewItem]] = {}
    for item in items:
        key = str(item.target_path).lower()
        groups.setdefault(key, []).append(item)

    for group in groups.values():
        if len(group) > 1:
            nums = ", ".join(f"#{it.index}" for it in group)
            for it in group:
                it.is_valid = False
                if not it.error_message:
                    it.error_message = (
                        f"Nama '{it.target_name}' duplikat pada item {nums}. "
                        "Hapus atau ubah agar unik."
                    )

    return items
