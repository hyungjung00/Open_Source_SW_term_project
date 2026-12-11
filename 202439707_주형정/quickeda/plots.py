"""그래프 생성. 결과는 HTML에 바로 넣을 수 있도록 base64 PNG 문자열로 반환한다."""
import base64
import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from matplotlib import font_manager  # noqa: E402

COLOR = "#3B6EA8"


def _set_korean_font():
    """OS에 설치된 한글 폰트를 찾아 그래프의 한글이 깨지지 않게 한다."""
    installed = {f.name for f in font_manager.fontManager.ttflist}
    for name in ("Malgun Gothic", "AppleGothic", "NanumGothic", "Noto Sans CJK KR", "Noto Sans KR"):
        if name in installed:
            plt.rcParams["font.family"] = name
            break
    plt.rcParams["axes.unicode_minus"] = False


_set_korean_font()


def _to_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=110, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def histogram(series, bins=20):
    fig, ax = plt.subplots(figsize=(4, 2.6))
    ax.hist(series.dropna(), bins=bins, color=COLOR, edgecolor="white")
    ax.set_title(str(series.name), fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    return _to_base64(fig)


def bar_top(series, top_n=10):
    counts = series.value_counts().head(top_n)[::-1]
    fig, ax = plt.subplots(figsize=(4, 2.6))
    ax.barh([str(i) for i in counts.index], counts.values, color=COLOR)
    ax.set_title(str(series.name), fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    return _to_base64(fig)


def missing_bar(missing_rows):
    rows = [r for r in missing_rows if r["count"] > 0]
    if not rows:
        return None
    fig, ax = plt.subplots(figsize=(6, max(1.6, 0.35 * len(rows))))
    ax.barh([r["name"] for r in rows][::-1], [r["ratio"] for r in rows][::-1], color="#C0504D")
    ax.set_xlabel("missing (%)")
    ax.spines[["top", "right"]].set_visible(False)
    return _to_base64(fig)


def heatmap(corr):
    if corr.empty:
        return None
    n = len(corr.columns)
    fig, ax = plt.subplots(figsize=(1 + 0.6 * n, 0.8 + 0.6 * n))
    im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(n), corr.columns, rotation=45, ha="right", fontsize=8)
    ax.set_yticks(range(n), corr.columns, fontsize=8)
    for i in range(n):
        for j in range(n):
            v = corr.values[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7,
                    color="white" if abs(v) > 0.6 else "black")
    fig.colorbar(im, ax=ax, shrink=0.8)
    return _to_base64(fig)


def build_plots(df, max_cols=12):
    """컬럼별 분포 그래프를 만든다. 고유값이 너무 많은 범주형(ID 등)은 건너뛴다."""
    plots = []
    for col in df.columns[:max_cols]:
        s = df[col]
        if s.dropna().empty:
            continue
        if s.dtype.kind in "iuf":
            plots.append({"name": col, "img": histogram(s)})
        elif s.nunique() <= 50:
            plots.append({"name": col, "img": bar_top(s)})
    return plots
