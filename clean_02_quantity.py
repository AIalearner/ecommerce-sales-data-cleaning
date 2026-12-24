import pandas as pd


def clean_quantity(df):
    """Apply this stage to a DataFrame without writing files."""
    df = df.copy()
    keys = ["order_id", "line_id"]
    duplicates = df[df.duplicated(subset=keys, keep=False)]
    print(f"[START] Deduplication and quantity | rows={len(df)} | duplicate rows={len(duplicates)} | missing quantities={df['quantity'].isna().sum()} | zeros={(df['quantity'] == 0).sum()}")

    # 检查每组联合主键重复记录。
    drop_indices = []

    for key, group in duplicates.groupby(keys, sort=False):
        label = f"{key[0]} | Line {key[1]}"
        value_counts = group.nunique(dropna=True)
        conflicting_fields = value_counts[value_counts > 1].index.tolist()

        if conflicting_fields:
            print(f"[REVIEW] {label} | Conflicting fields: {conflicting_fields}")
            print(group[keys + conflicting_fields].to_string())
            continue

        non_null_counts = group.notna().sum(axis=1)
        keep_index = non_null_counts.idxmax()
        available_count = group.notna().any(axis=0).sum()

        if non_null_counts[keep_index] < available_count:
            print(f"[REVIEW] {label} | Complementary records; manual review required")
            partial_fields = group.columns[
                group.notna().any(axis=0) & group.isna().any(axis=0)
            ].tolist()
            print(group[keys + partial_fields].to_string())
            continue

        for index in group.index:
            if index != keep_index:
                drop_indices.append(index)
                print(f"[CHANGE] {label} | Keep row {keep_index}, remove row {index}")

    df = df.drop(index=drop_indices)

    # 当前模拟客户确认的冲突记录。
    wrong_record = (
        (df["order_id"] == "ORD-1060")
        & (df["line_id"] == 1)
        & (df["quantity"] == 2)
    )
    removed = int(wrong_record.sum())
    df = df.drop(index=df[wrong_record].index)
    if removed:
        print(f"[CHANGE] ORD-1060 | Line 1 | Removed {removed} incorrect record(s), quantity=2")
    else:
        print("[REVIEW] ORD-1060 | Line 1 | Expected incorrect record not found")

    # 当前模拟客户确认的缺失数量和零数量。
    confirmed_fixes = [
        ("ORD-1078", 1, None, 2),
        ("ORD-1065", 1, None, 3),
        ("ORD-1190", 1, 0, 2),
        ("ORD-1101", 2, 0, 1),
    ]

    for order_id, line_id, old_quantity, quantity in confirmed_fixes:
        mask = (
            (df["order_id"] == order_id)
            & (df["line_id"] == line_id)
        )
        if old_quantity is None:
            mask &= df["quantity"].isna()
        else:
            mask &= df["quantity"] == old_quantity

        if mask.sum() == 1:
            df.loc[mask, "quantity"] = quantity
            old_label = "N/A" if old_quantity is None else old_quantity
            print(f"[CHANGE] {order_id} | Line {line_id} | {old_label} -> {quantity}")
        else:
            print(f"[REVIEW] {order_id} | Line {line_id} | Expected exactly one matching record")

    # 删除客户确认不需要的两个字段。
    df = df.drop(columns=["customer_id", "customer_email"])
    print("[CHANGE] Removed columns: customer_id, customer_email")

    remaining_duplicate = df.duplicated(subset=keys, keep=False)
    remaining_quantity = df["quantity"].isna() | (df["quantity"] == 0)

    if remaining_duplicate.any():
        print("[REVIEW] Remaining duplicate keys:")
        print(df.loc[remaining_duplicate, keys + ["quantity"]].to_string(index=False))
    if remaining_quantity.any():
        print("[REVIEW] Remaining missing or zero quantities:")
        print(df.loc[remaining_quantity, keys + ["quantity"]].to_string(index=False))

    print(f"[END] shape={df.shape} | rows removed={len(drop_indices) + removed} | duplicate rows={remaining_duplicate.sum()} | missing quantities={df['quantity'].isna().sum()} | zeros={(df['quantity'] == 0).sum()}")
    return df


if __name__ == "__main__":
    df = pd.read_csv("cleaned_sales_v1.csv")
    df = clean_quantity(df)
    df.to_csv("cleaned_sales_v2.csv", index=False)
    print("[SAVE] cleaned_sales_v2.csv")
