"""One-click cleaning and reporting pipeline for Project 001."""

from pathlib import Path

import pandas as pd

from clean_01_price import clean_price
from clean_02_quantity import clean_quantity
from clean_03_date import clean_date
from clean_04_category import clean_category
from generate_report import generate_report


def main():
    project_dir = Path(__file__).resolve().parent
    raw_file = project_dir / "raw_sales_export.csv"
    final_file = project_dir / "cleaned_sales_final.csv"

    # 主程序只读取一次原始数据，各阶段直接传递 DataFrame。
    df = pd.read_csv(raw_file)
    print(f"[PIPELINE START] Input: {raw_file.name}")

    df = clean_price(df)
    df = clean_quantity(df).reset_index(drop=True)
    df = clean_date(df)
    df = clean_category(df)

    # 生成报表并执行其既有检查；异常会直接停止程序。
    generate_report(df, project_dir / "reports")

    # 只有报表正常生成后才保存最终清洗结果。
    df.to_csv(final_file, index=False)
    print(f"[PIPELINE END] Final CSV: {final_file.name} | shape={df.shape}")


if __name__ == "__main__":
    main()
