"""Package Day 11 deliverables into a clean distributable zip archive."""

from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ZIP_PATH = ROOT / "Day11_Frontend_Engineering_with_AI.zip"

EXCLUDED_DIRS = {
    ".venv",
    "node_modules",
    "dist",
    "__pycache__",
    ".pytest_cache",
    ".git",
}
EXCLUDED_SUFFIXES = {".db", ".sqlite3", ".pyc", ".zip", ".log", ".tsbuildinfo"}


def should_include(path: Path) -> bool:
    if path.name.startswith("~$") or path.name == "Day11_Frontend_Engineering_Evidence_Report_Final.docx":
        return False
    if any(part in EXCLUDED_DIRS for part in path.parts):
        return False
    if path.suffix.lower() in EXCLUDED_SUFFIXES:
        return False
    return path.is_file()


def create_archive() -> None:
    files = sorted(p for p in ROOT.rglob("*") if should_include(p))
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in files:
            arcname = file_path.relative_to(ROOT)
            zf.write(file_path, arcname=arcname)

    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        bad_file = zf.testzip()
        if bad_file is not None:
            raise RuntimeError(f"Corrupt archive entry: {bad_file}")
        names = zf.namelist()

    print(
        f"Created {ZIP_PATH.name} ({ZIP_PATH.stat().st_size} bytes, {len(names)} files):"
    )
    for name in names:
        print(f"  - {name}")


if __name__ == "__main__":
    create_archive()
