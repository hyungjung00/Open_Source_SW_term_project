"""QuickEDA 명령행 실행 파일.

사용 예:
    python cli.py samples/students.csv
    python cli.py data.csv -o out/report.html --title "내 데이터" --corr 0.6
"""
import argparse
import sys
from pathlib import Path

from quickeda.loader import load_csv
from quickeda.missing import total_missing_ratio
from quickeda.report import save_report


def build_parser():
    p = argparse.ArgumentParser(prog="quickeda", description="CSV 파일로 EDA HTML 리포트를 생성합니다.")
    p.add_argument("csv", help="분석할 CSV 파일 경로")
    p.add_argument("-o", "--output", help="리포트 저장 경로 (기본: <파일명>_report.html)")
    p.add_argument("-t", "--title", default=None, help="리포트 제목")
    p.add_argument("-s", "--sep", default=",", help="구분자 (기본: ,)")
    p.add_argument("--corr", type=float, default=0.5, help="강한 상관관계 기준 |r| (기본: 0.5)")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if not 0 <= args.corr <= 1:
        print("오류: --corr 값은 0과 1 사이여야 합니다.", file=sys.stderr)
        return 2
    try:
        df = load_csv(args.csv, sep=args.sep)
    except (FileNotFoundError, ValueError) as e:
        print(f"오류: {e}", file=sys.stderr)
        return 1

    src = Path(args.csv)
    out = Path(args.output) if args.output else src.with_name(f"{src.stem}_report.html")
    title = args.title or f"{src.name} EDA 리포트"
    save_report(df, out, title=title, source=src.name, corr_threshold=args.corr)

    print(f"[QuickEDA] {src.name}: {df.shape[0]}행 x {df.shape[1]}열, 결측 {total_missing_ratio(df)}%")
    print(f"[QuickEDA] 리포트 저장 완료 -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
