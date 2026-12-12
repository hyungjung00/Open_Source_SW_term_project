import numpy as np
import pandas as pd
import pytest

from cli import main
from quickeda.loader import column_kind, load_csv, overview
from quickeda.missing import missing_summary, total_missing_ratio
from quickeda.report import analyze, render_html
from quickeda.stats import categorical_stats, correlation, count_outliers, numeric_stats


@pytest.fixture
def df():
    return pd.DataFrame({
        "x": [1, 2, 3, 4, 100],
        "y": [2, 4, 6, 8, 200],
        "c": ["a", "b", "a", None, "a"],
        "z": [1.0, np.nan, np.nan, 4.0, 5.0],
    })


def test_load_csv_cp949(tmp_path):
    p = tmp_path / "k.csv"
    p.write_bytes("이름,점수\n홍길동,90\n".encode("cp949"))
    loaded = load_csv(p)
    assert list(loaded.columns) == ["이름", "점수"]


def test_load_csv_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_csv(tmp_path / "none.csv")


def test_overview(df):
    info = overview(df)
    assert info["rows"] == 5 and info["cols"] == 4
    assert column_kind(df["x"]) == "numeric"
    assert column_kind(df["c"]) == "categorical"


def test_missing(df):
    m = {r["name"]: r for r in missing_summary(df)}
    assert m["z"]["count"] == 2 and m["z"]["ratio"] == 40.0
    assert missing_summary(df)[0]["name"] == "z"
    assert total_missing_ratio(df) == 15.0


def test_numeric_stats_and_outliers(df):
    s = {r["name"]: r for r in numeric_stats(df)}
    assert s["x"]["max"] == 100 and s["x"]["median"] == 3
    assert count_outliers(df["x"]) == 1
    assert s["x"]["outliers"] == 1


def test_categorical_stats(df):
    c = categorical_stats(df)[0]
    assert c["name"] == "c" and c["top"][0] == ("a", 3)


def test_correlation(df):
    corr, pairs = correlation(df, threshold=0.9)
    assert pairs[0]["a"] == "x" and pairs[0]["b"] == "y" and pairs[0]["r"] == 1.0


def test_correlation_single_numeric():
    corr, pairs = correlation(pd.DataFrame({"a": [1, 2], "b": ["x", "y"]}))
    assert corr.empty and pairs == []


def test_render_html(df):
    html = render_html(analyze(df), title="테스트")
    assert "<title>테스트</title>" in html
    assert "data:image/png;base64," in html


def test_cli(tmp_path):
    csv = tmp_path / "d.csv"
    pd.DataFrame({"a": [1, 2, 3], "b": [3, 2, 1]}).to_csv(csv, index=False)
    out = tmp_path / "r.html"
    assert main([str(csv), "-o", str(out)]) == 0
    assert out.exists()
    assert main([str(tmp_path / "none.csv")]) == 1
    assert main([str(csv), "--corr", "2"]) == 2
