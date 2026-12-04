"""Asynchronous-ready batch copy engine with placeholder rename and cancel support."""

import os
import shutil
import threading
from pathlib import Path
from typing import Callable, Optional

from src.core.naming import apply_placeholder, resolve_auto_rename_path
from src.models.copy_models import (
    ConflictPolicy,
    CopyConfig,
    CopyResult,
    PreviewItem,
    SourceType,
)

ProgressCallback = Callable[[int, int, str], None]
LogCallback = Callable[[str], None]


def _rename_placeholders_inside_folder(
    root_dir: Path, pattern: str, replacement: str
) -> None:
    """Rename matching files and subdirectories inside root_dir bottom-up."""
    if not pattern:
        return

    for dirpath, dirnames, filenames in os.walk(root_dir, topdown=False):
        current_dir = Path(dirpath)
        for fname in filenames:
            if pattern in fname:
                new_name = apply_placeholder(fname, pattern, replacement)
                if new_name != fname:
                    (current_dir / fname).rename(current_dir / new_name)

        for dname in dirnames:
            if pattern in dname:
                new_name = apply_placeholder(dname, pattern, replacement)
                if new_name != dname:
                    (current_dir / dname).rename(current_dir / new_name)


def execute_copy(
    config: CopyConfig,
    items: list[PreviewItem],
    progress_callback: Optional[ProgressCallback] = None,
    log_callback: Optional[LogCallback] = None,
    cancel_event: Optional[threading.Event] = None,
) -> CopyResult:
    """Execute batch copy for previewed folder/file items without touching sources."""
    total = len(items)
    result = CopyResult(total_requested=total)

    def emit_log(msg: str) -> None:
        if log_callback:
            log_callback(msg)

    def emit_progress(done: int, label: str) -> None:
        if progress_callback:
            progress_callback(done, total, label)

    if config.dest_dir is None or config.dest_dir == Path("."):
        err_msg = "Folder tujuan belum dipilih."
        result.errors.append(err_msg)
        result.failed_count = total
        emit_log(f"[ERROR] {err_msg}")
        return result

    try:
        config.dest_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        err_msg = f"Gagal membuat folder tujuan '{config.dest_dir}': {exc}"
        result.errors.append(err_msg)
        result.failed_count = total
        emit_log(f"[ERROR] {err_msg}")
        return result

    is_file_mode = config.source_type == SourceType.FILES

    for idx, item in enumerate(items, start=1):
        if cancel_event and cancel_event.is_set():
            result.cancelled = True
            emit_log("[DIBATALKAN] Proses dihentikan oleh pengguna.")
            break

        if not item.is_valid:
            result.failed_count += 1
            err_msg = f"{item.target_name}: {item.error_message or 'Item tidak valid'}"
            result.errors.append(err_msg)
            emit_log(f"[GAGAL] {err_msg}")
            emit_progress(idx, item.target_name)
            continue

        final_target = item.target_path
        if final_target.exists():
            if config.conflict_policy == ConflictPolicy.SKIP:
                result.skipped_count += 1
                emit_log(f"[LEWATI] Sudah ada: {final_target.name}")
                emit_progress(idx, item.target_name)
                continue
            elif config.conflict_policy == ConflictPolicy.AUTO_RENAME:
                final_target = resolve_auto_rename_path(final_target, is_file=is_file_mode)
            elif config.conflict_policy == ConflictPolicy.OVERWRITE:
                try:
                    if final_target.is_dir():
                        shutil.rmtree(final_target)
                    else:
                        final_target.unlink()
                except OSError as exc:
                    result.failed_count += 1
                    err_msg = f"Gagal menimpa '{final_target.name}': {exc}"
                    result.errors.append(err_msg)
                    emit_log(f"[ERROR] {err_msg}")
                    emit_progress(idx, item.target_name)
                    continue

        try:
            if is_file_mode:
                shutil.copy2(item.source_path, final_target)
            else:
                shutil.copytree(item.source_path, final_target)
                if config.enable_placeholder_rename and config.placeholder_pattern:
                    _rename_placeholders_inside_folder(
                        final_target,
                        config.placeholder_pattern,
                        item.replacement_value,
                    )
            result.created_count += 1
            emit_log(f"[OK] {final_target.name}")
        except OSError as exc:
            result.failed_count += 1
            err_msg = f"Gagal menyalin '{final_target.name}': {exc}"
            result.errors.append(err_msg)
            emit_log(f"[ERROR] {err_msg}")

        emit_progress(idx, final_target.name)

    return result
