"""Generate a clean, overlap-free system architecture diagram PNG."""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


def draw_box(ax, x, y, w, h, title, subtitle, facecolor, edgecolor="#1F3A52"):
    # Note: pad=0 so exact bounds are (x, y) to (x+w, y+h)
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=0.02",
        linewidth=1.8,
        edgecolor=edgecolor,
        facecolor=facecolor,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2,
        y + h * 0.68,
        title,
        ha="center",
        va="center",
        fontsize=10.5,
        fontweight="bold",
        color="#0F172A",
    )
    ax.text(
        x + w / 2,
        y + h * 0.30,
        subtitle,
        ha="center",
        va="center",
        fontsize=8.2,
        color="#334155",
        linespacing=1.35,
    )


def draw_arrow(ax, x1, y1, x2, y2, label="", dx_label=0.0, dy_label=0.02, rad=0.0):
    arrow = FancyArrowPatch(
        (x1, y1),
        (x2, y2),
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle="-|>,head_width=0.35,head_length=0.55",
        linewidth=1.6,
        color="#334155",
    )
    ax.add_patch(arrow)
    if label:
        ax.text(
            (x1 + x2) / 2 + dx_label,
            (y1 + y2) / 2 + dy_label,
            label,
            ha="center",
            va="center",
            fontsize=8.0,
            fontweight="semibold",
            color="#334155",
            bbox=dict(boxstyle="round,pad=0.18", facecolor="#FFFBF7", edgecolor="none", alpha=0.9),
        )


def main():
    out_path = Path(__file__).resolve().parents[2] / "docs" / "architecture.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(15, 8.2), dpi=180)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")

    # Title
    ax.text(
        0.5,
        0.955,
        "AWS Data Formats & Compression Benchmarking Architecture",
        ha="center",
        va="center",
        fontsize=15.5,
        fontweight="bold",
        color="#0F172A",
    )
    ax.text(
        0.5,
        0.918,
        "Tran Huu Loc (24110275)  |  Cloud Computing (Group: Data & Analytics)  |  S3 + AWS Glue + Amazon Athena",
        ha="center",
        va="center",
        fontsize=9.8,
        color="#475569",
    )

    # AWS Learner Lab boundary
    outer = FancyBboxPatch(
        (0.03, 0.04),
        0.94,
        0.84,
        boxstyle="round,pad=0.0,rounding_size=0.02",
        linewidth=1.5,
        linestyle="--",
        edgecolor="#EA580C",
        facecolor="#FFFBF7",
    )
    ax.add_patch(outer)
    ax.text(
        0.05,
        0.85,
        "AWS Academy Learner Lab  |  Region: us-east-1  |  IAM Role: LabRole  |  Tags: Project=BenchmarkDataFormats, Owner=24110275",
        fontsize=9.5,
        fontweight="bold",
        color="#C2410C",
        va="center",
    )

    # Row 1 (y=0.58, h=0.20)
    draw_box(ax, 0.05, 0.58, 0.17, 0.20, "1. Raw Dataset", "Single Dataset <= 10 GB\n(CSV Baseline)", "#E2E8F0", "#475569")
    draw_box(ax, 0.29, 0.58, 0.18, 0.20, "2. Amazon S3 (Raw)", "benchmark-raw-24110275\nAES256 + Block Public Access", "#DCFCE7", "#15803D")
    draw_box(ax, 0.54, 0.58, 0.18, 0.20, "3. AWS Glue ETL", "PySpark Jobs (G.1X, LabRole)\n5 Formats x 3 Compressions\n+ Partitioning (Week 2)", "#EDE9FE", "#6D28D9")
    draw_box(ax, 0.78, 0.58, 0.17, 0.20, "4. S3 (Processed)", "benchmark-processed-24110275\nCSV, JSON, Parquet, ORC, Avro", "#DCFCE7", "#15803D")

    draw_arrow(ax, 0.22, 0.68, 0.29, 0.68, "Upload", dy_label=0.025)
    draw_arrow(ax, 0.47, 0.68, 0.54, 0.68, "Read", dy_label=0.025)
    draw_arrow(ax, 0.72, 0.68, 0.78, 0.68, "Write", dy_label=0.025)

    # Row 2 (y=0.28, h=0.18)
    draw_box(ax, 0.29, 0.27, 0.18, 0.18, "5. Glue Data Catalog", "DB: benchmark_formats_db\nCrawler & Table Schemas", "#EDE9FE", "#6D28D9")
    draw_box(ax, 0.54, 0.27, 0.18, 0.18, "6. Amazon Athena", "Workgroup: benchmark-wg\nScan Limit: 1 GB / Query\n>= 8 SQL Queries", "#DBEAFE", "#1D4ED8")
    draw_box(ax, 0.78, 0.27, 0.17, 0.18, "7. S3 Query Results", "benchmark-athena-\nresults-24110275\nCSV Query Outputs", "#DCFCE7", "#15803D")

    # Row 3 (y=0.08, h=0.12)
    draw_box(ax, 0.54, 0.09, 0.41, 0.11, "8. CloudWatch Monitoring & Benchmark Analysis", "Execution Time (ms)  |  Data Scanned (Bytes)  |  S3 Storage Size  |  Estimated Cost", "#FEF3C7", "#B45309")

    # Clean non-crossing arrows from Row 1 to Row 2 & Row 3
    draw_arrow(ax, 0.38, 0.58, 0.38, 0.45, "Catalog Raw", dx_label=-0.045, dy_label=0.0)
    draw_arrow(ax, 0.865, 0.58, 0.66, 0.45, "Query Data", dx_label=0.03, dy_label=0.01)
    draw_arrow(ax, 0.63, 0.58, 0.44, 0.45, "Register Schema", dx_label=-0.02, dy_label=0.015)
    draw_arrow(ax, 0.47, 0.36, 0.54, 0.36, "Metadata", dy_label=0.025)
    draw_arrow(ax, 0.72, 0.36, 0.78, 0.36, "Save CSV", dy_label=0.025)
    draw_arrow(ax, 0.63, 0.27, 0.63, 0.20, "Metrics", dx_label=-0.035, dy_label=0.0)
    draw_arrow(ax, 0.865, 0.27, 0.865, 0.20, "Export CSV", dx_label=0.045, dy_label=0.0)

    # Governance note on bottom left
    ax.text(
        0.05,
        0.145,
        "Governance & Cost Control:\n- Enforced Scan Cutoff (1 GB/query)\n- S3 AES256 + Block Public Access\n- Glue Max Concurrency = 1 (G.1X)",
        ha="left",
        va="center",
        fontsize=8.3,
        color="#475569",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#F8FAFC", edgecolor="#CBD5E1"),
    )

    plt.tight_layout()
    plt.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved architecture diagram to: {out_path}")


if __name__ == "__main__":
    main()
