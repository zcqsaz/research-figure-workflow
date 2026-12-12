"""Paper-size Matplotlib settings and a paired comparison using synthetic observations.

Run with Python 3.10+, Matplotlib 3.6+ and NumPy. Pass a new output stem, e.g.
python scripts/figure_style.py output/paired
"""
from argparse import ArgumentParser
from pathlib import Path

import matplotlib as mpl
from matplotlib import font_manager
import numpy as np

INK, GRAY, BLUE, RED = "#1A1A1A", "#BDC5CA", "#46677A", "#A65647"


def paper_style(*, cjk=None, latin=None):
    """Use as a context manager. Font settings apply only inside the with block."""
    available = {font.name for font in font_manager.fontManager.ttflist}
    western = latin or next(name for name in
                            ("Times New Roman", "Liberation Serif", "DejaVu Serif")
                            if name in available)
    han = cjk or next((name for name in ("SimSun", "Songti SC", "Noto Serif CJK SC",
                                        "Source Han Serif SC", "Noto Sans CJK SC")
                       if name in available), None)
    if not han or han not in available or western not in available:
        raise ValueError("请安装宋体或思源宋体等中文字体，或用 cjk 和 latin 指定已安装的字体族名。")
    return mpl.rc_context({
        "font.family": [western, han], "font.size": 9, "mathtext.fontset": "stix",
        "axes.labelsize": 9.5, "axes.grid": False, "axes.linewidth": 0.7,
        "axes.edgecolor": INK, "axes.labelcolor": INK, "text.color": INK,
        "axes.facecolor": "white", "figure.facecolor": "white",
        "xtick.direction": "out", "ytick.direction": "out",
        "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
        "xtick.color": INK, "ytick.color": INK,
        "xtick.major.size": 3, "ytick.major.size": 3,
        "xtick.major.width": 0.7, "ytick.major.width": 0.7,
        **{f"axes.spines.{side}": True for side in ("top", "bottom", "left", "right")},
        "xtick.top": False, "ytick.right": False,
        "lines.linewidth": 1.15, "lines.markersize": 4.2,
        "legend.frameon": False, "legend.fontsize": 8.5,
        "pdf.fonttype": 42, "svg.fonttype": "none",
        "savefig.bbox": None, "savefig.facecolor": "white", "savefig.transparent": False,
    })


def mm(width, height):
    """Return the exact figsize in inches, without implicit trimming on export."""
    return width / 25.4, height / 25.4


def panel(ax, letter):
    """Reserve space above the upper left corner of each subplot."""
    return ax.text(0, 1.035, f"({letter})", transform=ax.transAxes, ha="left",
                   va="bottom", fontsize=10, fontweight="bold", fontfamily=mpl.rcParams["font.family"][0])


def legend_below(ax, columns, offset=0.27):
    """Use one legend for a group by calling this on the axis that owns its labels."""
    return ax.legend(loc="upper center", bbox_to_anchor=(0.5, -offset), ncols=columns,
                     borderaxespad=0, columnspacing=1.0, handlelength=1.8,
                     handletextpad=0.4, borderpad=0)


def export_pair(fig, stem, dpi=450):
    """Write a vector PDF and a matching raster into a chosen directory."""
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(stem.parent / f"{stem.name}.{ext}", dpi=dpi)


def example():
    """Synthetic monthly temperatures. No files, network requests or project data."""
    import matplotlib.pyplot as plt

    month = np.arange(1, 9)
    obs = np.array([5, 8, 13, 16, 19, 23, 26, 24])
    base = np.array([9, 11, 14, 14, 16, 19, 24, 21])
    new = np.array([7, 5, 11, np.nan, 18, 22, 23, 22])
    gain = np.abs(base - obs) - np.abs(new - obs)

    fig, (series, delta) = plt.subplots(1, 2, figsize=mm(146, 75),
                                       width_ratios=(1.22, 1), layout="none")
    fig.subplots_adjust(left=0.098, right=0.98, bottom=0.275, top=0.875, wspace=0.38)
    panel(series, "a")
    panel(delta, "b")
    series.plot(month, obs, color=INK, marker="o", label="观测")
    series.plot(month, base, color=BLUE, linestyle="--", marker="s",
                markerfacecolor="white", label="方法甲")
    series.plot(month, new, color=RED, linestyle="-.", marker="^", label="方法乙")
    series.set(xlim=(0.6, 8.4), xticks=month, xlabel="月份", ylabel="月均气温（℃）",
               ylim=(2, 29), yticks=[5, 10, 15, 20, 25])
    legend_below(series, 3, 0.305)

    delta.axvline(0, linewidth=0.8, color="#62696E", linestyle="--", zorder=0)
    for mask, color, shape, label in ((gain > 0, "#34745D", "o", "降低"),
                                      (gain < 0, INK, "s", "升高")):
        delta.hlines(month[mask], 0, gain[mask], color=color, linewidth=1.2)
        delta.plot(gain[mask], month[mask], color=color, marker=shape,
                   linestyle="none", markersize=5, label=label)
    tied = month[gain == 0]
    delta.plot(np.zeros_like(tied), tied, color=INK, marker="D", linestyle="none",
               markerfacecolor="white", markersize=4.3, label="持平")
    for missing in month[~np.isfinite(gain)]:
        delta.text(0.2, missing, "乙无预测", fontsize=8.5, va="center")
    delta.set(ylim=(8.6, 0.4), yticks=month, xlim=(-1.65, 3.65), xticks=range(-1, 4),
              ylabel="月份", xlabel="绝对误差降幅（℃）")
    legend_below(delta, 3, 0.305)
    return fig


if __name__ == "__main__":
    parser = ArgumentParser(description="绘制模拟月均气温与配对绝对误差降幅。")
    parser.add_argument("stem", type=Path, help="输出目录和文件名前缀，不带扩展名。")
    parser.add_argument("--cjk", help="本机已安装的中文字体族名")
    parser.add_argument("--latin", help="本机已安装的西文字体族名")
    args = parser.parse_args()
    mpl.use("Agg")
    with paper_style(cjk=args.cjk, latin=args.latin):
        print("绘图字体", " / ".join(mpl.rcParams["font.family"]))
        export_pair(example(), args.stem)
