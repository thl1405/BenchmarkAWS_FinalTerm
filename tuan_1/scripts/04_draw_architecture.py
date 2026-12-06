"""Generate a clean, minimalist system architecture diagram PNG matching WeatherAWS_FinalTerm style."""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


def draw_box(ax, x, y, w, h, title, line1, line2):
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=0.015",
        linewidth=1.6,
        edgecolor="#1E293B",
        facecolor="#FFFFFF",
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2,
        y + h * 0.72,
        title,
        ha="center",
        va="center",
        fontsize=12.0,
        fontweight="bold",
        fontfamily="serif",
        color="#0F172A",
    )
    ax.text(
        x + w / 2,
        y + h * 0.44,
        line1,
        ha="center",
        va="center",
        fontsize=9.8,
        fontfamily="serif",
        color="#1E293B",
    )
    ax.text(
        x + w / 2,
        y + h * 0.21,
        line2,
        ha="center",
        va="center",
        fontsize=9.5,
        fontfamily="serif",
        color="#334155",
    )


def draw_ortho_arrow(ax, points, label="", label_pos=None):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    if len(points) > 2:
        ax.plot(xs[:-1], ys[:-1], color="#1E293B", linewidth=1.4, solid_capstyle="butt")
    ax.annotate(
        "",
        xy=points[-1],
        xytext=points[-2],
        arrowprops=dict(
            arrowstyle="-|>,head_width=0.32,head_length=0.50",
            color="#1E293B",
            lw=1.4,
            shrinkA=0,
            shrinkB=0,
        ),
    )
    if label and label_pos:
        ax.text(
            label_pos[0],
            label_pos[1],
            label,
            ha="center",
            va="center",
            fontsize=9.2,
            fontfamily="serif",
            color="#1E293B",
            bbox=dict(boxstyle="square,pad=0.15", facecolor="#FFFFFF", edgecolor="none"),
        )


def main():
    out_path = Path(__file__).resolve().parents[2] / "docs" / "architecture.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(12.5, 9.2), dpi=180)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")

    # Title
    ax.text(
        0.5,
        0.955,
        "KIẾN TRÚC VÀ LUỒNG DỮ LIỆU",
        ha="center",
        va="center",
        fontsize=17,
        fontweight="bold",
        fontfamily="serif",
        color="#0F172A",
    )

    # Column geometry (3 equal columns)
    w = 0.28
    h = 0.145
    c1, c2, c3 = 0.04, 0.36, 0.68
    r1, r2, r3 = 0.74, 0.44, 0.14

    # Row 1: Raw Data -> S3 Raw -> Glue ETL
    draw_box(
        ax, c1, r1, w, h,
        "Tập dữ liệu gốc",
        "Giao dịch 12 cột (≤ 10 GB)",
        "CSV nguồn & mẫu baseline",
    )
    draw_box(
        ax, c2, r1, w, h,
        "Amazon S3 (Raw)",
        "benchmark-raw-24110275",
        "AES256 · Block Public Access",
    )
    draw_box(
        ax, c3, r1, w, h,
        "AWS Glue ETL (Tuần 2)",
        "PySpark · G.1X · LabRole",
        "Chuyển 5 định dạng × 3 nén",
    )

    # Row 2: Glue Catalog | S3 Processed | CloudWatch
    draw_box(
        ax, c1, r2, w, h,
        "AWS Glue Data Catalog",
        "Database: benchmark_formats_db",
        "Quản lý lược đồ & phân vùng",
    )
    draw_box(
        ax, c2, r2, w, h,
        "Amazon S3 (Processed)",
        "benchmark-processed-24110275",
        "CSV, JSON, Parquet, ORC, Avro",
    )
    draw_box(
        ax, c3, r2, w, h,
        "Amazon CloudWatch",
        "Logs, metrics thực thi",
        "Thời gian chạy & lỗi hệ thống",
    )

    # Row 3: S3 Results | Amazon Athena | Plain-text Learner Lab constraints
    draw_box(
        ax, c1, r3, w, h,
        "Amazon S3 (Results)",
        "benchmark-athena-results-24110275",
        "Lưu CSV kết quả truy vấn",
    )
    draw_box(
        ax, c2, r3, w, h,
        "Amazon Athena",
        "Workgroup: benchmark-wg (1 GiB)",
        "SQL → Time & Data Scanned",
    )

    ax.text(
        c3 + w / 2,
        r3 + h * 0.50,
        "Quy định AWS Learner Lab:\nVùng us-east-1 · IAM LabRole\n4 Tags (Project, Owner, ...)\nGiới hạn quét: 1 GiB / truy vấn",
        ha="center",
        va="center",
        fontsize=10.0,
        fontfamily="serif",
        color="#0F172A",
        linespacing=1.45,
    )

    # Clean orthogonal arrows (Row 1)
    draw_ortho_arrow(ax, [(c1 + w, r1 + h / 2), (c2, r1 + h / 2)])
    draw_ortho_arrow(ax, [(c2 + w, r1 + h / 2), (c3, r1 + h / 2)])

    # Row 1 -> Row 2 (parallel stepped arrows, zero crossings)
    draw_ortho_arrow(
        ax,
        [(c2 + w * 0.35, r1), (c2 + w * 0.35, 0.66), (c1 + w * 0.50, 0.66), (c1 + w * 0.50, r2 + h)],
        label="Lược đồ raw",
        label_pos=(c1 + w * 0.85, 0.66),
    )
    draw_ortho_arrow(
        ax,
        [(c3 + w * 0.35, r1), (c3 + w * 0.35, 0.66), (c2 + w * 0.50, 0.66), (c2 + w * 0.50, r2 + h)],
        label="Ghi dữ liệu",
        label_pos=(c2 + w * 0.85, 0.66),
    )
    draw_ortho_arrow(
        ax,
        [(c3 + w * 0.65, r1), (c3 + w * 0.65, r2 + h)],
    )

    # Row 2 horizontal: S3 Processed -> Glue Catalog
    draw_ortho_arrow(ax, [(c2, r2 + h / 2), (c1 + w, r2 + h / 2)])

    # Row 2 -> Row 3
    draw_ortho_arrow(
        ax,
        [(c1 + w * 0.50, r2), (c1 + w * 0.50, 0.36), (c2 + w * 0.30, 0.36), (c2 + w * 0.30, r3 + h)],
        label="Metadata",
        label_pos=(c1 + w * 0.85, 0.36),
    )
    draw_ortho_arrow(
        ax,
        [(c2 + w * 0.60, r2), (c2 + w * 0.60, r3 + h)],
        label="Đọc dữ liệu S3",
        label_pos=(c2 + w * 0.60, 0.36),
    )
    # Athena -> S3 Results
    draw_ortho_arrow(ax, [(c2, r3 + h / 2), (c1 + w, r3 + h / 2)])

    # Footer caption
    ax.text(
        0.5,
        0.045,
        "Luồng thiết kế; số liệu quan sát được trình bày trong các bảng báo cáo.",
        ha="center",
        va="center",
        fontsize=10.5,
        fontfamily="serif",
        color="#1E293B",
    )

    plt.tight_layout()
    plt.savefig(out_path, dpi=180, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    print(f"Saved clean minimalist architecture diagram to: {out_path}")


if __name__ == "__main__":
    main()
