"""기술통계와 상관관계."""
import pandas as pd


def numeric_stats(df):
    """숫자형 컬럼의 기술통계(개수, 평균, 표준편차, 최소, 사분위, 최대, 왜도)."""
    num = df.select_dtypes(include="number")
    rows = []
    for col in num.columns:
        s = num[col].dropna()
        if s.empty:
            continue
        rows.append({
            "name": col,
            "count": int(s.count()),
            "mean": float(s.mean()),
            "std": float(s.std()) if len(s) > 1 else 0.0,
            "min": float(s.min()),
            "q1": float(s.quantile(0.25)),
            "median": float(s.median()),
            "q3": float(s.quantile(0.75)),
            "max": float(s.max()),
            "skew": float(s.skew()) if len(s) > 2 else 0.0,
            "outliers": int(count_outliers(s)),
        })
    return rows


def count_outliers(series):
    """IQR 규칙(Q1 - 1.5*IQR, Q3 + 1.5*IQR 밖)으로 이상치 개수를 센다."""
    q1, q3 = series.quantile(0.25), series.quantile(0.75)
    iqr = q3 - q1
    return ((series < q1 - 1.5 * iqr) | (series > q3 + 1.5 * iqr)).sum()


def categorical_stats(df, top_n=5):
    """범주형 컬럼의 고유값 수와 상위 빈도값."""
    cat = df.select_dtypes(exclude=["number", "bool", "datetime"])
    rows = []
    for col in cat.columns:
        counts = cat[col].value_counts(dropna=True)
        rows.append({
            "name": col,
            "unique": int(counts.size),
            "top": [(str(k), int(v)) for k, v in counts.head(top_n).items()],
        })
    return rows


def correlation(df, threshold=0.5):
    """숫자형 컬럼 간 피어슨 상관행렬과, |r| >= threshold 인 강한 상관 쌍 목록."""
    num = df.select_dtypes(include="number")
    if num.shape[1] < 2:
        return pd.DataFrame(), []
    corr = num.corr()
    pairs = []
    cols = list(corr.columns)
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            r = corr.iloc[i, j]
            if pd.notna(r) and abs(r) >= threshold:
                pairs.append({"a": cols[i], "b": cols[j], "r": round(float(r), 3)})
    pairs.sort(key=lambda p: abs(p["r"]), reverse=True)
    return corr, pairs
