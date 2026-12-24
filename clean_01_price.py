import pandas as pd


def clean_price(df):
    """Apply this stage to a DataFrame without writing files."""
    df = df.copy()
    keys = ["order_id", "line_id"]

    print(f"[START] Price and SKU | rows={len(df)} | missing prices={df['unit_price'].isna().sum()}")

    # SKU 标准化；只记录实际发生的修改。
    original_sku = df["product_sku"].copy()
    df["product_sku"] = df["product_sku"].str.upper()
    sku_changed = original_sku.notna() & original_sku.ne(df["product_sku"]).fillna(False)
    for index, row in df.loc[sku_changed].iterrows():
        print(f"[CHANGE] {row['order_id']} | Line {row['line_id']} | SKU {original_sku.loc[index]!r} -> {row['product_sku']!r}")

    # 清除价格符号并识别转换异常。
    original_price = df["unit_price"].copy()
    missing = original_price.isna()
    price = original_price.str.replace(" ", "", regex=False)
    price = price.str.replace("$", "", regex=False).str.replace(",", "", regex=False)
    numeric_price = pd.to_numeric(price, errors="coerce").astype("float64")
    invalid = numeric_price.isna() & ~missing

    price_changed = original_price.notna() & original_price.ne(price).fillna(False)
    for index, row in df.loc[price_changed].iterrows():
        print(f"[CHANGE] {row['order_id']} | Line {row['line_id']} | Price format {original_price.loc[index]!r} -> {price.loc[index]!r}")

    if invalid.any():
        print("[REVIEW] Invalid price records:")
        print(df.loc[invalid, keys + ["product_sku", "unit_price"]].to_string(index=False))

    df["unit_price"] = numeric_price

    # 客户确认固定价格，仅存在唯一有效价格时才恢复。
    for index, row in df.loc[missing].iterrows():
        sku = row["product_sku"]
        candidates = df[
            (df["product_sku"] == sku) & df["unit_price"].notna()
        ]
        unique_prices = candidates["unit_price"].unique()
        label = f"{row['order_id']} | Line {row['line_id']} | {sku}"

        if len(unique_prices) == 1:
            confirmed_price = unique_prices[0]
            df.loc[index, "unit_price"] = confirmed_price
            print(f"[CHANGE] {label} | N/A -> {confirmed_price:.2f}")
        else:
            print(f"[REVIEW] {label} | Candidate prices: {len(unique_prices)}")
            if len(unique_prices) > 0:
                print(candidates[["order_date", "unit_price"]]
                      .drop_duplicates(subset=["unit_price"])
                      .to_string(index=False))

    remaining_missing = df["unit_price"].isna()
    if remaining_missing.any():
        print("[REVIEW] Unresolved prices:")
        print(df.loc[remaining_missing, keys + ["product_sku", "unit_price"]].to_string(index=False))

    print(f"[END] rows={len(df)} | missing prices={remaining_missing.sum()}")
    return df


if __name__ == "__main__":
    df = pd.read_csv("raw_sales_export.csv")
    df = clean_price(df)
    df.to_csv("cleaned_sales_v1.csv", index=False)
    print("[SAVE] cleaned_sales_v1.csv")
