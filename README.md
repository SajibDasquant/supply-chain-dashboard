# Supply Chain Dashboard

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-FF4B4B?logo=streamlit)
![License](https://img.shields.io/badge/License-MIT-green)
![Fiverr](https://img.shields.io/badge/Hire%20me-Fiverr-1DBF73?logo=fiverr)

An interactive browser-based dashboard for visualizing supply chain KPIs — built with Streamlit and Plotly.

---

## Live Demo

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://sajibdasquant-supply-chain-dashboard-dashboard.streamlit.app)

---

## KPIs tracked

| KPI | Description |
|---|---|
| On-Time Delivery Rate | % of orders delivered by promised date |
| Order Fill Rate | % of ordered quantity actually received |
| Perfect Order Rate | On-time + full quantity + no defects |
| Average Lead Time | Mean days from order to receipt |
| Total Spend | Total procurement cost in period |
| Defect Rate | Average defect % across all orders |
| Stockouts | SKUs with zero inventory |
| Below Reorder Point | SKUs needing replenishment |

---

## Charts included

- On-Time Delivery trend over time
- Supplier performance comparison
- Monthly spend by category (stacked bar)
- Lead time distribution (on-time vs late)
- Warehouse utilization (with 80% alert line)
- Inventory value by category (donut chart)
- SKU alert table (items below reorder point)

---

## Quickstart

```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

Opens in your browser at `http://localhost:8501`

---

## Use your own data

Replace the `generate_orders()` call in `dashboard.py` with:

```python
import pandas as pd
orders = pd.read_csv("your_orders.csv")
```

Required columns: `date`, `supplier`, `category`, `warehouse`, `quantity_ordered`, `quantity_received`, `promised_days`, `actual_days`, `defect_rate`, `unit_cost`

---

## Project structure

```
supply-chain-dashboard/
├── dashboard.py       # Streamlit app
├── data_generator.py  # Synthetic data engine
└── requirements.txt
```

---

## Hire me on Fiverr

Want this dashboard built with your real data? [Order on Fiverr →](https://www.fiverr.com/SajibDasquant)
