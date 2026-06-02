from __future__ import annotations

import shutil
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
RUNTIME_DATA_DIR = ROOT_DIR / "data" / "runtime"
RUNTIME_DATA_COPIES = [
    {
        "source": DATA_DIR / "excels",
        "target": RUNTIME_DATA_DIR / "excels",
    },
    {
        "source": DATA_DIR / "outlook_orientation_events.json",
        "target": RUNTIME_DATA_DIR / "outlook_orientation_events.json",
    },
    {
        "source": DATA_DIR / "servicenow_ticket_info.json",
        "target": RUNTIME_DATA_DIR / "servicenow_ticket_info.json",
    },
    {
        "source": DATA_DIR / "workday_candidate_info.json",
        "target": RUNTIME_DATA_DIR / "workday_candidate_info.json",
    },
]


def _copy_runtime_path(source_path: Path, target_path: Path) -> list[Path]:
    if not source_path.exists():
        raise ValueError(f"Runtime data source path not found: {source_path}")

    if source_path.is_dir():
        shutil.copytree(source_path, target_path)
        return sorted(path for path in target_path.rglob("*") if path.is_file())

    target_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_path, target_path)
    return [target_path]


def restore_runtime_data() -> list[Path]:
    """Restore all runtime data fixtures used by local runs."""

    if RUNTIME_DATA_DIR.exists():
        shutil.rmtree(RUNTIME_DATA_DIR, ignore_errors=True)
        # On Windows, rmtree can fail for locked files; retry with onerror handler.
        if RUNTIME_DATA_DIR.exists():
            shutil.rmtree(RUNTIME_DATA_DIR, onexc=lambda f, p, e: None)

    restored_paths: list[Path] = []
    for copy_config in RUNTIME_DATA_COPIES:
        restored_paths.extend(
            _copy_runtime_path(copy_config["source"], copy_config["target"])
        )

    return restored_paths


def main() -> None:
    restored_paths = restore_runtime_data()
    print(f"Restored {len(restored_paths)} runtime data file(s) into {RUNTIME_DATA_DIR}")


if __name__ == "__main__":
    main()
