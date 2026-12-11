"""결측치 분석."""


def missing_summary(df):
    """컬럼별 결측치 개수와 비율(%)을 결측치가 많은 순으로 반환한다."""
    total = len(df)
    result = []
    for col in df.columns:
        count = int(df[col].isna().sum())
        ratio = round(count / total * 100, 2) if total else 0.0
        result.append({"name": col, "count": count, "ratio": ratio})
    result.sort(key=lambda r: r["count"], reverse=True)
    return result


def total_missing_ratio(df):
    """전체 셀 중 결측 셀의 비율(%)."""
    cells = df.size
    return round(float(df.isna().sum().sum()) / cells * 100, 2) if cells else 0.0
