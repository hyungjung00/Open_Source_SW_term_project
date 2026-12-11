"""분석 결과를 모아 하나의 HTML 리포트로 렌더링한다."""
from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from . import __version__
from .loader import overview
from .missing import missing_summary, total_missing_ratio
from .plots import build_plots, heatmap, missing_bar
from .stats import categorical_stats, correlation, numeric_stats

TEMPLATE_DIR = Path(__file__).parent / "templates"


def analyze(df, corr_threshold=0.5, plots=True):
    """DataFrame 하나에 대한 분석 결과를 dict로 모은다."""
    info = overview(df)
    missing = missing_summary(df)
    corr, strong_pairs = correlation(df, threshold=corr_threshold)
    result = {
        "overview": info,
        "missing": missing,
        "missing_total": total_missing_ratio(df),
        "numeric": numeric_stats(df),
        "categorical": categorical_stats(df),
        "strong_pairs": strong_pairs,
        "corr_threshold": corr_threshold,
        "plots": [],
        "missing_img": None,
        "heatmap_img": None,
    }
    if plots:
        result["plots"] = build_plots(df)
        result["missing_img"] = missing_bar(missing)
        result["heatmap_img"] = heatmap(corr)
    return result


def render_html(result, title="QuickEDA Report", source=""):
    env = Environment(
        loader=FileSystemLoader(TEMPLATE_DIR),
        autoescape=select_autoescape(["html", "j2"]),
    )
    template = env.get_template("report.html.j2")
    return template.render(
        r=result,
        title=title,
        source=source,
        generated=datetime.now().strftime("%Y-%m-%d %H:%M"),
        version=__version__,
    )


def save_report(df, out_path, title="QuickEDA Report", source="", corr_threshold=0.5):
    result = analyze(df, corr_threshold=corr_threshold)
    html = render_html(result, title=title, source=source)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    return out_path
