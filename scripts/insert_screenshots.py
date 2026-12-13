"""Insert captured PNG screenshots into Day11_Frontend_Engineering_Evidence_Report.docx.

Looks for {{IMAGE_SLOT:SCREENSHOT_N}} markers and replaces each marker with the
matching PNG image found in ./screenshots/.

Usage:
    uv run --offline --with python-docx python scripts/insert_screenshots.py
"""

from pathlib import Path

from docx import Document
from docx.shared import Inches

ROOT = Path(__file__).resolve().parents[1]
DOCX_PATH = ROOT / "Day11_Frontend_Engineering_Evidence_Report.docx"
SCREENSHOTS_DIR = ROOT / "screenshots"

SLOT_MAPPING = {
    "SCREENSHOT_1": "screenshot_1_react_fundamentals.png",
    "SCREENSHOT_2": "screenshot_2_tasks_api_connected.png",
    "SCREENSHOT_3": "screenshot_3_tasks_loading_empty_error.png",
    "SCREENSHOT_4": "screenshot_4_ticket_list_filters.png",
    "SCREENSHOT_5": "screenshot_5_ticket_create_validation.png",
    "SCREENSHOT_6": "screenshot_6_ticket_detail_comments.png",
    "SCREENSHOT_7": "screenshot_7_lighthouse_accessibility.png",
    "SCREENSHOT_8": "screenshot_8_tests_and_build.png",
}


def insert_all_screenshots(
    doc_path: Path = DOCX_PATH, screenshots_dir: Path = SCREENSHOTS_DIR
) -> int:
    doc = Document(doc_path)
    inserted = 0

    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        for slot_key, filename in SLOT_MAPPING.items():
            marker = f"{{{{IMAGE_SLOT:{slot_key}}}}}"
            if marker in text:
                img_path = screenshots_dir / filename
                if img_path.exists():
                    paragraph.text = ""
                    run = paragraph.add_run()
                    run.add_picture(str(img_path), width=Inches(6.5))
                    inserted += 1
                    print(f"Inserted {img_path.name} into {slot_key}")
                else:
                    print(f"Skipped {slot_key}: missing {img_path}")

    doc.save(doc_path)
    print(
        f"Updated {doc_path.name} ({inserted}/{len(SLOT_MAPPING)} screenshots inserted)."
    )
    return inserted


if __name__ == "__main__":
    import sys

    target = Path(sys.argv[1]) if len(sys.argv) > 1 else DOCX_PATH
    insert_all_screenshots(doc_path=target)
