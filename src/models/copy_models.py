"""Data models for MalasNgopy."""

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Optional


class SourceType(Enum):
    """Supported source selection modes."""

    FOLDER = "folder"
    FILES = "files"


class NamingMode(Enum):
    """Supported target naming strategies."""

    SEQUENCE = "sequence"
    CUSTOM_LIST = "custom_list"


class ConflictPolicy(Enum):
    """Behavior when a target folder or file already exists."""

    SKIP = "skip"
    OVERWRITE = "overwrite"
    AUTO_RENAME = "auto_rename"


@dataclass
class CopyConfig:
    """Configuration for a batch copy operation."""

    source_type: SourceType
    source_paths: list[Path]
    dest_dir: Optional[Path]
    naming_mode: NamingMode
    conflict_policy: ConflictPolicy = ConflictPolicy.SKIP

    # Options for NamingMode.SEQUENCE
    prefix: str = ""
    suffix: str = ""
    start_number: int = 1
    count: int = 1
    zero_padding: int = 0

    # Options for NamingMode.CUSTOM_LIST
    custom_names: list[str] = field(default_factory=list)

    # Options for placeholder auto-rename
    enable_placeholder_rename: bool = False
    placeholder_pattern: str = ""
    replacement_prefix: str = ""


@dataclass
class PreviewItem:
    """A single planned copy item shown in preview and executed by copier."""

    index: int
    copy_number: Optional[int]
    replacement_value: str
    source_path: Path
    target_name: str
    target_path: Path
    has_conflict: bool
    is_valid: bool
    error_message: Optional[str] = None
    sample_renamed_file: Optional[str] = None


@dataclass
class CopyResult:
    """Summary of an executed batch copy operation."""

    total_requested: int
    created_count: int = 0
    skipped_count: int = 0
    failed_count: int = 0
    cancelled: bool = False
    errors: list[str] = field(default_factory=list)
