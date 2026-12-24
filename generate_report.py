"""Generate monthly sales summaries and charts from cleaned order-line data."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Generate PNG files without opening GUI windows.
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import StrMethodFormatter


def generate_report(df, output_dir):
    """Generate a CSV summary and PNG charts from a cleaned DataFrame."""
    df = df.copy()
    output_dir = Path(output_dir)
    if df.empty:
        raise ValueError("No order records available for reporting.")

    # 只在报表的内存数据中去除订单 ID 首尾空格，不覆盖清洗后的 CSV。
    df["order_id"] = df["order_id"].str.strip()
    keys = ["order_id", "line_id"]

    if df[keys].isna().any().any() or df["order_id"].eq("").any():
        raise ValueError("Missing order keys. Review the cleaned data.")
    if df.duplicated(subset=keys).any():
        raise ValueError("Duplicate order lines after ID trimming. Review the cleaned data.")

    dates = pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="raise")
    if dates.isna().any():
        raise ValueError("Missing order dates. Review the cleaned data.")
    df["month"] = dates.dt.to_period("M").astype(str)

    # 校验订单日期一致性，避免去重后的订单数跨月份重复计算。
    if df.groupby("order_id")["order_date"].nunique().gt(1).any():
        raise ValueError("Conflicting order dates after ID trimming. Review the cleaned data.")

    # 检查报表所需字段，不自动猜测或填充异常数据。
    quantity = pd.to_numeric(df["quantity"], errors="raise")
    price = pd.to_numeric(df["unit_price"], errors="raise")
    if not np.isfinite(quantity).all() or (quantity <= 0).any() or (quantity % 1 != 0).any():
        raise ValueError("Invalid quantities. Review the cleaned data.")
    if not np.isfinite(price).all() or (price < 0).any():
        raise ValueError("Invalid unit prices. Review the cleaned data.")
    if not np.allclose(price * 100, (price * 100).round(), rtol=0, atol=1e-6):
        raise ValueError("Unit prices must have no more than two decimal places.")
    if not df["currency"].eq("USD").all():
        raise ValueError("Only USD is supported by this report.")
    if df["shipping_country"].isna().any() or df["shipping_country"].str.strip().eq("").any():
        raise ValueError("Missing shipping countries. Review the cleaned data.")

    df["quantity"] = quantity.astype("int64")
    # 金额暂时采用整数美分进行计算，避免浮点累加误差。
    df["sales_cents"] = (price * 100).round().astype("int64") * df["quantity"]

    # 从全部已清洗记录自动提取真实存在的月份和国家。
    months = sorted(df["month"].unique())
    countries = sorted(df["shipping_country"].unique())

    # 客户确认的有效销售状态。
    sales_statuses = ["COMPLETED", "SHIPPED"]
    known_statuses = sales_statuses + ["PENDING", "CANCELLED", "REFUNDED"]
    if not df["order_status"].isin(known_statuses).all():
        raise ValueError("Unrecognized order status. Review the cleaned data.")

    sales = df[df["order_status"].isin(sales_statuses)].copy()

    print(f"[START] rows={len(df)} | months={len(months)} | countries={len(countries)}")
    print(f"[FILTER] included order lines={len(sales)} | excluded order lines={len(df) - len(sales)}")

    # 1. 月度统计：按月累加金额、统计不重复订单及商品数量。
    monthly = sales.groupby("month").agg(
        sales_cents=("sales_cents", "sum"),
        orders=("order_id", "nunique"),
        units_sold=("quantity", "sum"),
    ).reindex(months, fill_value=0)

    summary = pd.DataFrame({
        "total_sales_usd": monthly["sales_cents"] / 100,
        "total_orders": monthly["orders"],
        "units_sold": monthly["units_sold"],
        # 没有任何有效订单时，平均订单金额无定义，保留空值。
        "average_order_value_usd": (
            monthly["sales_cents"] / 100 / monthly["orders"].where(monthly["orders"] > 0)
        ).round(2),
    })
    summary.index.name = "month"

    # 2. 国家销售额：按月份与国家分组，并保留零销售额国家。
    country_sales = sales.groupby(["month", "shipping_country"])["sales_cents"].sum()
    country_sales = country_sales.unstack(fill_value=0).reindex(
        index=months, columns=countries, fill_value=0
    )

    # 3. 核对每个月的国家金额之和与月度金额完全一致。
    if not country_sales.sum(axis=1).eq(monthly["sales_cents"]).all():
        raise ValueError("Country sales do not reconcile with monthly sales.")

    output_dir.mkdir(exist_ok=True)
    summary.to_csv(output_dir / "monthly_sales_summary.csv", float_format="%.2f")
    print("\nMonthly sales summary:")
    print(summary.to_string(float_format=lambda value: f"{value:.2f}"))

    # 4. 自动生成月度销售额柱状图。
    fig, ax = plt.subplots(figsize=(max(7, len(months) * 0.72 + 2), 4.6))
    amounts = summary["total_sales_usd"]
    bars = ax.bar(months, amounts, width=0.62, color="#3978B7")
    ax.set_title("Monthly Sales")
    ax.set_xlabel("Month")
    ax.set_ylabel("Sales (USD)")
    ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
    ax.bar_label(bars, labels=[f"${amount:,.2f}" for amount in amounts], padding=4, fontsize=9)
    ax.set_ylim(0, max(float(amounts.max()) * 1.20, 1))
    ax.grid(axis="y", alpha=0.2)
    ax.set_axisbelow(True)
    if len(months) > 6:
        ax.tick_params(axis="x", labelrotation=45)
    fig.tight_layout()
    fig.savefig(output_dir / "monthly_sales.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # 5. 每个月生成一张国家横向柱状图，按金额从高到低排列。
    for month in months:
        amounts = country_sales.loc[month].sort_values(ascending=False) / 100

        fig, ax = plt.subplots(figsize=(8, max(3.8, len(countries) * 0.52 + 1.8)))
        bars = ax.barh(amounts.index, amounts.values, color="#29856B")
        ax.invert_yaxis()  # 最大销售额位于最上方。
        ax.set_title("Sales by Country")
        ax.set_xlabel("Sales (USD)")
        ax.xaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
        ax.bar_label(bars, labels=[f"${amount:,.2f}" for amount in amounts], padding=5, fontsize=9)
        ax.set_xlim(0, max(float(amounts.max()) * 1.25, 1))
        ax.grid(axis="x", alpha=0.2)
        ax.set_axisbelow(True)
        fig.text(0.97, 0.015, month, ha="right", fontsize=10)
        fig.tight_layout(rect=(0, 0.06, 1, 1))
        fig.savefig(output_dir / f"sales_by_country_{month}.png", dpi=180, bbox_inches="tight")
        plt.close(fig)
        print(f"[CHART] sales_by_country_{month}.png")

    print(f"[END] months={len(months)} | total sales=${monthly['sales_cents'].sum() / 100:,.2f}")
    print(f"Reports saved to: {output_dir}")


if __name__ == "__main__":
    project_dir = Path(__file__).resolve().parent
    df = pd.read_csv(project_dir / "cleaned_sales_final.csv")
    generate_report(df, project_dir / "reports")
