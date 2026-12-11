"""CSV 로드와 데이터셋 기본 정보 요약."""
from pathlib import Path

import pandas as pd

ENCODINGS = ("utf-8", "utf-8-sig", "cp949")


def load_csv(path, sep=","):
    """CSV를 읽어 DataFrame으로 반환한다. 한글 CSV를 위해 여러 인코딩을 시도한다."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"파일을 찾을 수 없습니다: {path}")
    last_error = None
    for enc in ENCODINGS:
        try:
            return pd.read_csv(path, sep=sep, encoding=enc)
        except UnicodeDecodeError as e:
            last_error = e
    raise ValueError(f"지원하지 않는 인코딩입니다: {path}") from last_error


def column_kind(series):
    """컬럼을 numeric / categorical / datetime / boolean 중 하나로 분류한다."""
    if pd.api.types.is_bool_dtype(series):
        return "boolean"
    if pd.api.types.is_numeric_dtype(series):
        return "numeric"
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    return "categorical"


def overview(df):
    """행·열 수, 중복 행 수, 메모리 사용량, 컬럼별 타입을 요약한다."""
    columns = [
        {
            "name": col,
            "dtype": str(df[col].dtype),
            "kind": column_kind(df[col]),
            "unique": int(df[col].nunique(dropna=True)),
        }
        for col in df.columns
    ]
    return {
        "rows": int(len(df)),
        "cols": int(df.shape[1]),
        "duplicates": int(df.duplicated().sum()),
        "memory_kb": round(df.memory_usage(deep=True).sum() / 1024, 1),
        "columns": columns,
    }
