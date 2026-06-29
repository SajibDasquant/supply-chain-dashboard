import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)

SUPPLIERS = ["Alpha Corp", "Beta Industries", "Gamma Ltd", "Delta Supply", "Epsilon Co"]
CATEGORIES = ["Electronics", "Packaging", "Raw Materials", "Components", "MRO"]
WAREHOUSES = ["Warehouse A", "Warehouse B", "Warehouse C", "Warehouse D"]


def generate_orders(n: int = 500, days: int = 180) -> pd.DataFrame:
    start = datetime.now() - timedelta(days=days)
    dates = [start + timedelta(days=int(np.random.randint(0, days))) for _ in range(n)]

    df = pd.DataFrame({
        "order_id": [f"ORD-{10000 + i}" for i in range(n)],
        "date": dates,
        "supplier": np.random.choice(SUPPLIERS, n),
        "category": np.random.choice(CATEGORIES, n),
        "warehouse": np.random.choice(WAREHOUSES, n),
        "quantity_ordered": np.random.randint(10, 500, n),
        "unit_cost": np.round(np.random.uniform(5, 500, n), 2),
        "promised_days": np.random.randint(3, 21, n),
        "defect_rate": np.round(np.random.uniform(0, 0.08, n), 4),
    })

    df["date"] = pd.to_datetime(df["date"])
    df["actual_days"] = (
        df["promised_days"] + np.random.choice([-2, -1, 0, 0, 0, 1, 2, 3, 5, 8], n)
    ).clip(lower=1)
    df["quantity_received"] = (
        df["quantity_ordered"] * np.random.uniform(0.90, 1.0, n)
    ).round().astype(int)
    df["on_time"] = df["actual_days"] <= df["promised_days"]
    df["fill_rate"] = (df["quantity_received"] / df["quantity_ordered"]).round(4)
    df["perfect_order"] = df["on_time"] & (df["fill_rate"] >= 0.98) & (df["defect_rate"] < 0.02)
    df["total_cost"] = df["quantity_received"] * df["unit_cost"]
    df["month"] = df["date"].dt.to_period("M").dt.to_timestamp()

    return df.sort_values("date")


def generate_inventory(n_skus: int = 80) -> pd.DataFrame:
    df = pd.DataFrame({
        "sku": [f"SKU-{1000 + i}" for i in range(n_skus)],
        "category": np.random.choice(CATEGORIES, n_skus),
        "warehouse": np.random.choice(WAREHOUSES, n_skus),
        "units_on_hand": np.random.randint(0, 1000, n_skus),
        "reorder_point": np.random.randint(50, 200, n_skus),
        "max_capacity": np.random.randint(500, 2000, n_skus),
        "unit_cost": np.round(np.random.uniform(5, 500, n_skus), 2),
        "avg_daily_demand": np.round(np.random.uniform(1, 30, n_skus), 1),
    })
    df["days_of_supply"] = (df["units_on_hand"] / df["avg_daily_demand"]).round(1)
    df["utilization"] = (df["units_on_hand"] / df["max_capacity"]).round(3)
    df["below_reorder"] = df["units_on_hand"] < df["reorder_point"]
    df["inventory_value"] = df["units_on_hand"] * df["unit_cost"]
    return df
