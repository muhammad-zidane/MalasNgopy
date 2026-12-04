"""Unit tests for src/core/validator.py (TC-05, TC-06)."""

from pathlib import Path

from src.core.validator import is_subpath, validate_config_paths, validate_item_name
from src.models.copy_models import CopyConfig, NamingMode, SourceType


def test_validate_item_name_accepts_valid_names() -> None:
    assert validate_item_name("Tugas ke-1") is None
    assert validate_item_name("TUGAS RESUME_KE-5_Zidane.docx") is None


def test_validate_item_name_rejects_illegal_windows_chars() -> None:
    for bad in ["Tugas:1", "Folder*Baru", "A?B", "C<D", "E>F", "G|H", 'I"J', "K/L", "M\\N"]:
        err = validate_item_name(bad)
        assert err is not None, f"Expected error for {bad}"


def test_validate_item_name_rejects_empty_trailing_and_reserved() -> None:
    assert validate_item_name("") is not None
    assert validate_item_name("   ") is not None
    assert validate_item_name("Tugas.") is not None
    assert validate_item_name("Tugas ") is not None
    assert validate_item_name("CON") is not None
    assert validate_item_name("nul.docx") is not None


def test_is_subpath_detects_same_and_nested(tmp_path: Path) -> None:
    src = tmp_path / "Template"
    nested = src / "Subfolder"
    other = tmp_path / "Output"
    src.mkdir()
    nested.mkdir()
    other.mkdir()

    assert is_subpath(src, src) is True
    assert is_subpath(nested, src) is True
    assert is_subpath(other, src) is False


def test_validate_config_paths_blocks_destination_inside_source(tmp_path: Path) -> None:
    src = tmp_path / "Sistem Operasi"
    nested_dest = src / "Hasil"
    src.mkdir()
    nested_dest.mkdir()

    cfg = CopyConfig(
        source_type=SourceType.FOLDER,
        source_paths=[src],
        dest_dir=nested_dest,
        naming_mode=NamingMode.SEQUENCE,
    )
    errors = validate_config_paths(cfg)
    assert any("anti-rekursi" in err.lower() for err in errors)


def test_validate_config_paths_requires_placeholder_when_enabled(tmp_path: Path) -> None:
    src = tmp_path / "Template"
    dest = tmp_path / "Output"
    src.mkdir()
    dest.mkdir()

    cfg = CopyConfig(
        source_type=SourceType.FOLDER,
        source_paths=[src],
        dest_dir=dest,
        naming_mode=NamingMode.SEQUENCE,
        enable_placeholder_rename=True,
        placeholder_pattern="   ",
    )
    errors = validate_config_paths(cfg)
    assert any("placeholder" in err.lower() for err in errors)


def test_validate_config_paths_rejects_empty_or_none_dest_dir(tmp_path: Path) -> None:
    src = tmp_path / "Template"
    src.mkdir()

    for empty_dest in (None, Path("")):
        cfg = CopyConfig(
            source_type=SourceType.FOLDER,
            source_paths=[src],
            dest_dir=empty_dest,
            naming_mode=NamingMode.SEQUENCE,
        )
        errors = validate_config_paths(cfg)
        assert any("folder tujuan belum dipilih" in err.lower() for err in errors)
