"""Unit tests for src/core/naming.py (TC-01, TC-02, TC-03, TC-04, TC-11, TC-12, TC-13)."""

from pathlib import Path

from src.core.naming import (
    apply_placeholder,
    clean_custom_names,
    generate_preview_items,
)
from src.models.copy_models import CopyConfig, NamingMode, SourceType


def test_sequence_naming_standard(tmp_path: Path) -> None:
    src = tmp_path / "Template"
    src.mkdir()
    dest = tmp_path / "Out"
    dest.mkdir()

    cfg = CopyConfig(
        source_type=SourceType.FOLDER,
        source_paths=[src],
        dest_dir=dest,
        naming_mode=NamingMode.SEQUENCE,
        prefix="Tugas ke-",
        start_number=1,
        count=14,
        zero_padding=0,
    )
    items = generate_preview_items(cfg)
    assert len(items) == 14
    assert items[0].target_name == "Tugas ke-1"
    assert items[-1].target_name == "Tugas ke-14"


def test_sequence_naming_zero_padding(tmp_path: Path) -> None:
    src = tmp_path / "Template"
    src.mkdir()
    dest = tmp_path / "Out"
    dest.mkdir()

    cfg = CopyConfig(
        source_type=SourceType.FOLDER,
        source_paths=[src],
        dest_dir=dest,
        naming_mode=NamingMode.SEQUENCE,
        prefix="Pertemuan_",
        start_number=1,
        count=10,
        zero_padding=2,
    )
    items = generate_preview_items(cfg)
    assert [it.target_name for it in items[:3]] == [
        "Pertemuan_01",
        "Pertemuan_02",
        "Pertemuan_03",
    ]
    assert items[-1].target_name == "Pertemuan_10"


def test_custom_list_cleans_blank_lines_and_whitespace(tmp_path: Path) -> None:
    cleaned = clean_custom_names(["  Basis Data  ", "", "   ", "Jaringan Komputer", "AI "])
    assert cleaned == ["Basis Data", "Jaringan Komputer", "AI"]

    src = tmp_path / "Template"
    src.mkdir()
    dest = tmp_path / "Out"
    dest.mkdir()

    cfg = CopyConfig(
        source_type=SourceType.FOLDER,
        source_paths=[src],
        dest_dir=dest,
        naming_mode=NamingMode.CUSTOM_LIST,
        custom_names=["  Basis Data  ", "", "Jaringan Komputer", "AI "],
        enable_placeholder_rename=False,
    )
    items = generate_preview_items(cfg)
    assert [it.target_name for it in items] == ["Basis Data", "Jaringan Komputer", "AI"]


def test_apply_placeholder() -> None:
    assert (
        apply_placeholder("TUGAS RESUME_KE-X_Zidane.docx", "KE-X", "KE-5")
        == "TUGAS RESUME_KE-5_Zidane.docx"
    )


def test_single_file_sequence_preserves_extension(tmp_path: Path) -> None:
    src_file = tmp_path / "Resume.docx"
    src_file.write_text("template", encoding="utf-8")
    dest = tmp_path / "Out"
    dest.mkdir()

    cfg = CopyConfig(
        source_type=SourceType.FILES,
        source_paths=[src_file],
        dest_dir=dest,
        naming_mode=NamingMode.SEQUENCE,
        prefix="Tugas_",
        start_number=1,
        count=5,
        enable_placeholder_rename=False,
    )
    items = generate_preview_items(cfg)
    assert [it.target_name for it in items] == [
        "Tugas_1.docx",
        "Tugas_2.docx",
        "Tugas_3.docx",
        "Tugas_4.docx",
        "Tugas_5.docx",
    ]


def test_multi_file_with_placeholder_generates_56_items(tmp_path: Path) -> None:
    files = []
    for name in [
        "TUGAS EKSPLORASI_KE-X_Zidane.docx",
        "TUGAS PODCAST_KE-X_Zidane.docx",
        "TUGAS RESUME_KE-X_Zidane.docx",
        "TUGAS VIDEO_KE-X_Zidane.docx",
    ]:
        f = tmp_path / name
        f.write_text("dummy", encoding="utf-8")
        files.append(f)

    dest = tmp_path / "Out"
    dest.mkdir()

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
    assert len(items) == 56
    assert all(it.is_valid for it in items)
    assert items[0].target_name == "TUGAS EKSPLORASI_KE-1_Zidane.docx"
    assert items[13].target_name == "TUGAS EKSPLORASI_KE-14_Zidane.docx"


def test_multi_file_detects_intra_batch_collision(tmp_path: Path) -> None:
    dir_a = tmp_path / "a"
    dir_b = tmp_path / "b"
    dir_a.mkdir()
    dir_b.mkdir()
    file_a = dir_a / "Laporan.docx"
    file_b = dir_b / "Laporan.docx"
    file_a.write_text("a", encoding="utf-8")
    file_b.write_text("b", encoding="utf-8")
    dest = tmp_path / "Out"
    dest.mkdir()

    cfg = CopyConfig(
        source_type=SourceType.FILES,
        source_paths=[file_a, file_b],
        dest_dir=dest,
        naming_mode=NamingMode.SEQUENCE,
        start_number=1,
        count=2,
        enable_placeholder_rename=False,
    )
    items = generate_preview_items(cfg)
    assert len(items) == 4
    assert all(not it.is_valid for it in items)
    assert all(
        it.error_message and "duplikat" in it.error_message and "#" in it.error_message
        for it in items
    )


def test_custom_list_duplicate_names_shows_item_numbers(tmp_path: Path) -> None:
    src = tmp_path / "Template"
    src.mkdir()
    dest = tmp_path / "Out"
    dest.mkdir()

    cfg = CopyConfig(
        source_type=SourceType.FOLDER,
        source_paths=[src],
        dest_dir=dest,
        naming_mode=NamingMode.CUSTOM_LIST,
        custom_names=["a", "h", "h"],
        enable_placeholder_rename=False,
    )
    items = generate_preview_items(cfg)
    assert items[0].is_valid is True
    assert items[1].is_valid is False
    assert items[2].is_valid is False
    assert items[1].error_message is not None
    assert "Nama 'h' duplikat pada item #2, #3" in items[1].error_message
