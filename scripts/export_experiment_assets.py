import os
import sys
import json
import csv
from pathlib import Path

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from app.core.config import settings, BASE_DIR
from app.services.metrics_service import MetricsService
from app.repositories.storage import load_cache


EXPORT_SUBDIR = "exports"
FIGURE_SUBDIR = Path("docs") / "figures"


def _ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def _write_json(path: Path, payload: dict | list):
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def _write_csv(path: Path, rows: list[dict], headers: list[str] | None = None):
    if headers is None:
        headers = list(rows[0].keys()) if rows else []
    with path.open("w", encoding="utf-8", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=headers)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def _save_plot(fig, figure_dir: Path, name: str):
    fig.savefig(figure_dir / f"{name}.png", dpi=200, bbox_inches="tight")
    fig.savefig(figure_dir / f"{name}.svg", bbox_inches="tight")
    plt.close(fig)


def _bar_chart(labels: list[str], values: list[float], title: str, figure_dir: Path, name: str):
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    ax.bar(labels, values, color="#2563EB")
    ax.set_title(title)
    ax.set_ylabel("Value")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    _save_plot(fig, figure_dir, name)


def _line_chart(values: list[int], title: str, figure_dir: Path, name: str):
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    x_labels = list(range(1, len(values) + 1))
    ax.plot(x_labels, values, marker="o", color="#1E3A8A")
    ax.set_title(title)
    ax.set_xlabel("Bucket")
    ax.set_ylabel("Count")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    _save_plot(fig, figure_dir, name)


def _pie_or_bar(labels: list[str], values: list[int], title: str, figure_dir: Path, name: str):
    total = sum(values)
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    if total > 0:
        ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
        ax.axis("equal")
    else:
        ax.bar(labels, values, color="#94A3B8")
        ax.set_ylabel("Count")
        ax.text(0.5, 0.9, "No feedback yet", transform=ax.transAxes, ha="center", color="#64748B")
    ax.set_title(title)
    fig.tight_layout()
    _save_plot(fig, figure_dir, name)


def export_assets():
    load_cache()
    summary = MetricsService().compute_summary()

    export_dir = _ensure_dir(Path(settings.data_dir) / EXPORT_SUBDIR)
    figure_dir = _ensure_dir(BASE_DIR / FIGURE_SUBDIR)

    _write_json(export_dir / "metrics_summary.json", summary)

    overview_keys = [
        "topk_hit_rate",
        "avg_repair_time_reduction",
        "issue_count",
        "code_count",
        "doc_count",
        "graph_nodes",
        "graph_edges",
        "graph_density",
    ]
    overview = [{"metric": key, "value": summary.get(key)} for key in overview_keys]
    _write_csv(export_dir / "summary_overview.csv", overview, headers=["metric", "value"])

    _write_csv(export_dir / "issue_priority_dist.csv", summary.get("issue_priority_dist", []))
    _write_csv(export_dir / "code_type_dist.csv", summary.get("code_type_dist", []))
    _write_csv(export_dir / "module_dist.csv", summary.get("module_dist", []))
    _write_csv(export_dir / "topk_bars.csv", summary.get("topk_bars", []))
    _write_csv(export_dir / "feedback_dist.csv", summary.get("feedback_dist", []))
    _write_csv(export_dir / "issue_samples.csv", summary.get("issue_samples", []))

    with pd.ExcelWriter(export_dir / "metrics_summary.xlsx", engine="openpyxl") as writer:
        pd.DataFrame(overview).to_excel(writer, sheet_name="summary", index=False)
        pd.DataFrame(summary.get("issue_priority_dist", [])).to_excel(writer, sheet_name="issue_priority", index=False)
        pd.DataFrame(summary.get("code_type_dist", [])).to_excel(writer, sheet_name="code_types", index=False)
        pd.DataFrame(summary.get("module_dist", [])).to_excel(writer, sheet_name="module_dist", index=False)
        pd.DataFrame(summary.get("topk_bars", [])).to_excel(writer, sheet_name="topk", index=False)
        pd.DataFrame(summary.get("feedback_dist", [])).to_excel(writer, sheet_name="feedback", index=False)
        pd.DataFrame(summary.get("issue_samples", [])).to_excel(writer, sheet_name="issue_samples", index=False)

    _bar_chart(
        [item["label"] for item in summary.get("topk_bars", [])],
        [item["value"] for item in summary.get("topk_bars", [])],
        "Top-K Hit Rate",
        figure_dir,
        "topk_bars",
    )
    _bar_chart(
        [item["label"] for item in summary.get("issue_priority_dist", [])],
        [item["count"] for item in summary.get("issue_priority_dist", [])],
        "Issue Priority Distribution",
        figure_dir,
        "issue_priority_dist",
    )
    _bar_chart(
        [item["label"] for item in summary.get("module_dist", [])],
        [item["count"] for item in summary.get("module_dist", [])],
        "Module Distribution",
        figure_dir,
        "module_dist",
    )
    _line_chart(
        summary.get("issue_trend", []),
        "Issue Trend",
        figure_dir,
        "issue_trend",
    )
    _pie_or_bar(
        [item["label"] for item in summary.get("feedback_dist", [])],
        [item["count"] for item in summary.get("feedback_dist", [])],
        "Feedback Distribution",
        figure_dir,
        "feedback_dist",
    )

    return {
        "export_dir": str(export_dir),
        "figure_dir": str(figure_dir),
        "summary": summary,
    }


if __name__ == "__main__":
    result = export_assets()
    print("export", {"export_dir": result["export_dir"], "figure_dir": result["figure_dir"]})
