"""Application entry point for MalasNgopy."""

import sys
from pathlib import Path

# Ensure project root is on sys.path when executed as `python src/main.py`
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.ui.app_window import MalasNgopyApp


def main() -> None:
    app = MalasNgopyApp()
    app.mainloop()


if __name__ == "__main__":
    main()
