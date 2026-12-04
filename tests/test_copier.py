"""Integration tests for src/core/copier.py (TC-04, TC-07, TC-08, TC-10, TC-11, TC-12, TC-13)."""

import threading
from pathlib import Path

from src.core.copier import execute_copy
from src.core.naming import generate_preview_items
from src.models.copy_models import (
    ConflictPolicy,
    CopyConfig,
    NamingMode,
    SourceType,
)


def _create_sistem_operasi_template(root: Path) -> Path:
    tpl = root / "Template_SO"
    for sub in ["Explore", "Resume Audio", "Resume Materi", "Resume Video"]:
        (tpl / sub).mkdir(parents=True, exist_ok=True)
    (tpl / "Explore" / "TUGAS EKSPLORASI_KE-X_Zidane.docx").write_text("exp", encoding="utf-8")
    (tpl / "Resume Audio" / "TUGAS PODCAST_KE-X_Zidane.docx").write_text("aud", encoding="utf-8")
    (tpl / "Resume Materi" / "TUGAS RESUME_KE-X_Zidane.docx").write_text("mat", encoding="utf-8")
    (tpl / "Resume Video" / "TUGAS VIDEO_KE-X_Zidane.docx").write_text("vid", encoding="utf-8")
    (tpl / "Sub_KE-X").mkdir()
    return tpl


def test_folder_copy_with_placeholder_and_source_immutability(tmp_path: Path) -> None:
    tpl = _create_sistem_operasi_template(tmp_path)
    dest = tmp_path / "Output"

    cfg = CopyConfig(
        source_type=SourceType.FOLDER,
        source_paths=[tpl],
        dest_dir=dest,
        naming_mode=NamingMode.SEQUENCE,
        prefix="Tugas ke-",
        start_number=1,
        count=5,
        enable_placeholder_rename=True,
        placeholder_pattern="KE-X",
        replacement_prefix="KE-",
    )
    items = generate_preview_items(cfg)
    result = execute_copy(cfg, items)

    assert result.created_count == 5
    assert result.failed_count == 0
    assert (dest / "Tugas ke-5" / "Resume Materi" / "TUGAS RESUME_KE-5_Zidane.docx").exists()
    assert (dest / "Tugas ke-5" / "Sub_KE-5").is_dir()

    # Source remains untouched (TC-10)
    assert (tpl / "Resume Materi" / "TUGAS RESUME_KE-X_Zidane.docx").exists()
    assert (tpl / "Sub_KE-X").is_dir()


def test_conflict_policies_skip_auto_rename_overwrite(tmp_path: Path) -> None:
    src_file = tmp_path / "Laporan.docx"
    src_file.write_text("baru", encoding="utf-8")
    dest = tmp_path / "Out"
    dest.mkdir()
    existing = dest / "Tugas_1.docx"
    existing.write_text("lama", encoding="utf-8")

    # 1. SKIP
    cfg_skip = CopyConfig(
        source_type=SourceType.FILES,
        source_paths=[src_file],
        dest_dir=dest,
        naming_mode=NamingMode.SEQUENCE,
        prefix="Tugas_",
        start_number=1,
        count=1,
        conflict_policy=ConflictPolicy.SKIP,
        enable_placeholder_rename=False,
    )
    res_skip = execute_copy(cfg_skip, generate_preview_items(cfg_skip))
    assert res_skip.skipped_count == 1
    assert existing.read_text(encoding="utf-8") == "lama"

    # 2. AUTO_RENAME
    cfg_auto = CopyConfig(
        source_type=SourceType.FILES,
        source_paths=[src_file],
        dest_dir=dest,
        naming_mode=NamingMode.SEQUENCE,
        prefix="Tugas_",
        start_number=1,
        count=1,
        conflict_policy=ConflictPolicy.AUTO_RENAME,
        enable_placeholder_rename=False,
    )
    res_auto = execute_copy(cfg_auto, generate_preview_items(cfg_auto))
    assert res_auto.created_count == 1
    assert (dest / "Tugas_1 (1).docx").read_text(encoding="utf-8") == "baru"
    assert existing.read_text(encoding="utf-8") == "lama"

    # 3. OVERWRITE
    cfg_over = CopyConfig(
        source_type=SourceType.FILES,
        source_paths=[src_file],
        dest_dir=dest,
        naming_mode=NamingMode.SEQUENCE,
        prefix="Tugas_",
        start_number=1,
        count=1,
        conflict_policy=ConflictPolicy.OVERWRITE,
        enable_placeholder_rename=False,
    )
    res_over = execute_copy(cfg_over, generate_preview_items(cfg_over))
    assert res_over.created_count == 1
    assert existing.read_text(encoding="utf-8") == "baru"


def test_cancel_mid_process_stops_cleanly(tmp_path: Path) -> None:
    tpl = _create_sistem_operasi_template(tmp_path)
    dest = tmp_path / "Out"

    cfg = CopyConfig(
        source_type=SourceType.FOLDER,
        source_paths=[tpl],
        dest_dir=dest,
        naming_mode=NamingMode.SEQUENCE,
        prefix="Tugas ke-",
        start_number=1,
        count=10,
    )
    items = generate_preview_items(cfg)
    cancel_event = threading.Event()

    def stop_after_two(done: int, total: int, label: str) -> None:
        if done >= 2:
            cancel_event.set()

    result = execute_copy(cfg, items, progress_callback=stop_after_two, cancel_event=cancel_event)
    assert result.cancelled is True
    assert result.created_count == 2
    assert not (dest / "Tugas ke-3").exists()


def test_multi_file_56_copies_execution(tmp_path: Path) -> None:
    files = []
    for prefix in ["EKSPLORASI", "PODCAST", "RESUME", "VIDEO"]:
        f = tmp_path / f"TUGAS {prefix}_KE-X_Zidane.docx"
        f.write_text(prefix, encoding="utf-8")
        files.append(f)

    dest = tmp_path / "OutFiles"
    cfg = CopyConfig(
        source_type=SourceType.FILES,
        source_paths=files,
        dest_dir=dest,
        naming_mode=NamingMode.SEQUENCE,
        start_number=1,
        count=14,
        enable_placeholder_rename=True,
        placeholder_pattern="KE-X",
        replacement_prefix="KE-",
    )
    items = generate_preview_items(cfg)
    result = execute_copy(cfg, items)

    assert result.created_count == 56
    assert result.failed_count == 0
    assert (dest / "TUGAS RESUME_KE-14_Zidane.docx").read_text(encoding="utf-8") == "RESUME"
