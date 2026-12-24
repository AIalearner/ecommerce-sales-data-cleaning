import pandas as pd


def clean_date(df):
    """Apply this stage to a DataFrame without writing files."""
    df = df.copy()
    keys = ["order_id", "line_id"]
    missing_rows = df[df["order_date"].isna()]
    print(f"[START] Dates | rows={len(df)} | missing dates={len(missing_rows)}")

    # 通过同一订单的其他明细恢复缺失日期。
    for index, row in missing_rows.iterrows():
        order_id, line_id = row["order_id"], row["line_id"]
        candidates = df[
            (df["order_id"] == order_id)
            & (df["line_id"] != line_id)
            & df["order_date"].notna()
        ]
        unique_dates = candidates["order_date"].unique()
        if len(unique_dates) == 1:
            confirmed_date = unique_dates[0]
            df.loc[index, "order_date"] = confirmed_date
            print(f"[CHANGE] {order_id} | Line {line_id} | N/A -> {confirmed_date}")
        else:
            print(f"[REVIEW] {order_id} | Line {line_id} | Candidate dates: {len(unique_dates)}")
            if len(unique_dates) > 1:
                print(candidates[["line_id", "order_date"]].to_string(index=False))

    # 当前模拟客户确认的日期。
    mask = (
        (df["order_id"] == "ORD-1005")
        & (df["line_id"] == 1)
        & df["order_date"].isna()
    )
    if mask.sum() == 1:
        df.loc[mask, "order_date"] = "2026-10-10"
        print("[CHANGE] ORD-1005 | Line 1 | N/A -> 2026-10-10 (client confirmed)")

    # 按已确认的日期格式解析并检查报告期间。
    original_dates = df["order_date"].copy()
    formats = ["%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y", "%d-%b-%y", "%b %d, %Y"]
    parsed_dates = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")

    for fmt in formats:
        converted = pd.to_datetime(original_dates, format=fmt, errors="coerce")
        parsed_dates = parsed_dates.fillna(converted)

    invalid = parsed_dates.isna()
    start_date = pd.Timestamp("2026-10-01")
    end_date = pd.Timestamp("2026-11-30")
    out_of_range = parsed_dates.notna() & (
        (parsed_dates < start_date) | (parsed_dates > end_date)
    )
    valid = ~invalid & ~out_of_range

    if invalid.any():
        print("[REVIEW] Invalid or unsupported dates:")
        print(df.loc[invalid, keys + ["order_date"]].to_string(index=False))
    if out_of_range.any():
        print("[REVIEW] Out-of-range dates:")
        print(df.loc[out_of_range, keys + ["order_date"]].to_string(index=False))

    df.loc[valid, "order_date"] = parsed_dates[valid].dt.strftime("%Y-%m-%d")
    changed = valid & original_dates.ne(df["order_date"]).fillna(False)
    for index, row in df.loc[changed].iterrows():
        print(f"[CHANGE] {row['order_id']} | Line {row['line_id']} | Date format {original_dates.loc[index]!r} -> {row['order_date']}")

    # 只使用已验证合法的同订单日期修复非法日期。
    for index, row in df.loc[invalid].iterrows():
        order_id, line_id = row["order_id"], row["line_id"]
        candidates = df[
            (df["order_id"] == order_id)
            & (df["line_id"] != line_id)
            & valid
        ]
        unique_dates = candidates["order_date"].unique()
        if len(unique_dates) == 1:
            confirmed_date = unique_dates[0]
            df.loc[index, "order_date"] = confirmed_date
            print(f"[CHANGE] {order_id} | Line {line_id} | {row['order_date']} -> {confirmed_date}")
        else:
            print(f"[REVIEW] {order_id} | Line {line_id} | Manual review required")

    # 最终日期验证与同订单日期一致性检查。
    final_dates = pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="coerce")
    remaining_invalid = final_dates.isna()
    remaining_out_of_range = final_dates.notna() & (
        (final_dates < start_date) | (final_dates > end_date)
    )
    if remaining_invalid.any():
        print("[REVIEW] Remaining invalid dates:")
        print(df.loc[remaining_invalid, keys + ["order_date"]].to_string(index=False))
    if remaining_out_of_range.any():
        print("[REVIEW] Remaining out-of-range dates:")
        print(df.loc[remaining_out_of_range, keys + ["order_date"]].to_string(index=False))

    date_counts = df.groupby("order_id")["order_date"].nunique()
    conflict_ids = date_counts[date_counts > 1].index
    if len(conflict_ids):
        print("[REVIEW] Orders with conflicting dates:")
        print(df.loc[df["order_id"].isin(conflict_ids), keys + ["order_date"]]
              .sort_values(keys).to_string(index=False))

    print(f"[END] rows={len(df)} | invalid dates={remaining_invalid.sum()} | out-of-range dates={remaining_out_of_range.sum()} | conflicting orders={len(conflict_ids)}")
    return df


if __name__ == "__main__":
    df = pd.read_csv("cleaned_sales_v2.csv")
    df = clean_date(df)
    df.to_csv("cleaned_sales_v3.csv", index=False)
    print("[SAVE] cleaned_sales_v3.csv")
