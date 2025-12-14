# orchestrator/utils/summary_report.py

from pathlib import Path
from typing import Dict, Any
import json

from schemas.gstr1 import Gstr1OrchestrationRequest
from core.config import Settings


def build_summary_report_text(
    req: Gstr1OrchestrationRequest, retsum: Dict[str, Any]
) -> str:
    lines = []
    lines.append("GSTR1 SUMMARY REPORT")
    lines.append("---------------------")
    lines.append(f"GSTIN      : {req.gstin}")
    lines.append(f"Period     : {req.ret_period}")
    lines.append("")
    lines.append(f"Status     : {retsum.get('status')}")
    lines.append(f"Total Saves: {retsum.get('total_saved_for_period')}")
    lines.append(f"Sections   : {retsum.get('total_sections')}")
    lines.append(f"Records    : {retsum.get('total_records')}")
    lines.append("")
    lines.append("Section-wise counts:")
    section_counts = retsum.get("section_counts", {})
    if section_counts:
        for sec, count in section_counts.items():
            lines.append(f"  - {sec}: {count}")
    else:
        lines.append("  (no sections)")
    lines.append("")
    lines.append("Raw summary JSON:")
    lines.append(json.dumps(retsum, indent=2))

    return "\n".join(lines)


def write_summary_file(settings: Settings, txn: str, text: str) -> str:
    summary_dir = Path(settings.SUMMARY_DIR)
    summary_dir.mkdir(exist_ok=True)
    summary_path = summary_dir / f"summary-{txn}.txt"
    summary_path.write_text(text, encoding="utf-8")
    return str(summary_path)
