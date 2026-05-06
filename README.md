# 🛒 Zepto Analytics Dashboard

An interactive multi-page analytics dashboard built with **Streamlit** and **Plotly** for exploring Zepto quick-commerce data across 6 relational tables.

## 📊 Dashboard Features

| Tab | Insights |
|-----|----------|
| 📈 Sales Overview | Monthly revenue trend, city-wise revenue, payment mode split, order status |
| 👥 Customer Insights | Gender & age distribution, top customers, state-wise reach |
| 📦 Product Analysis | Category revenue, sub-category units, top products, price distribution |
| 🚴 Delivery Performance | Delivery status, avg time by city, distance vs time scatter |
| ⭐ Ratings & Reviews | Rating distribution, ratings by category/city, rating vs delivery time |

## 🗂️ Dataset

`Zepto_Dataset.xlsx` — 6 sheets:
- **customer** (10,000 rows)
- **product** (1,200 rows)
- **order** (20,000 rows)
- **transaction** (50,000 rows)
- **rating** (20,000 rows)
- **delivery** (20,000 rows)

## 🚀 Run Locally

```bash
git clone https://github.com/kanhucharandas/zepto-dashboard.git
cd zepto-dashboard
pip install -r requirements.txt
streamlit run app.py
```

## ☁️ Deploy on Streamlit Cloud

1. Push this repo to GitHub (public)
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **New app** → select repo → set `app.py` as main file
4. Click **Deploy** ✅

## 🛠️ Tech Stack

- **Python** · **Streamlit** · **Pandas** · **Plotly** · **OpenPyXL**

---
Built by **Kanhu Charan Das** | Data Analyst Portfolio Project
