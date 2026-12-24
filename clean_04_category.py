import pandas as pd


def clean_category(df):
    """Apply this stage to a DataFrame without writing files."""
    df = df.copy()
    columns = ["currency", "shipping_country", "order_status"]
    original = df[columns].copy()

    def show_counts(label):
        print(label)
        for column in columns:
            counts = df[column].value_counts(dropna=False)
            print(f"{column} | {df[column].nunique()} categories")
            for value, count in counts.items():
                print(f"  {value!r}: {count}")

    show_counts(f"[START] Categories | rows={len(df)}")

    # 现有业务归类规则。
    df["currency"] = df["currency"].str.upper()
    df["order_status"] = df["order_status"].str.upper().str.strip()

    country_map = {"CA": "Canada", "USA": "United States"}
    df["shipping_country"] = df["shipping_country"].replace(country_map)

    status_map = {"CANCELED": "CANCELLED", "COMPLETE": "COMPLETED"}
    df["order_status"] = df["order_status"].replace(status_map)

    # 只记录实际发生的分类变化，按原值和新值计数。
    for column in columns:
        changed = original[column].ne(df[column]).fillna(False)
        changes = pd.DataFrame({
            "before": original.loc[changed, column],
            "after": df.loc[changed, column]
        })
        for (before, after), count in changes.value_counts().items():
            print(f"[CHANGE] {column} | {before!r} -> {after!r} | {count} record(s)")

    valid_countries = ["Canada", "United States", "United Kingdom", "Australia"]
    invalid_country = ~df["shipping_country"].isin(valid_countries)
    if invalid_country.any():
        print("[REVIEW] Invalid country records:")
        print(df.loc[invalid_country, ["order_id", "line_id", "shipping_country"]].to_string(index=False))

    show_counts(f"[END] Categories | shape={df.shape} | invalid countries={invalid_country.sum()}")
    return df


if __name__ == "__main__":
    df = pd.read_csv("cleaned_sales_v3.csv")
    df = clean_category(df)
    df.to_csv("cleaned_sales_final.csv", index=False)
    print("[SAVE] cleaned_sales_final.csv")
