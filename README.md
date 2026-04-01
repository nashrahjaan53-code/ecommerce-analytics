# 🛒 E-commerce Sales Analytics Dashboard

A professional e-commerce analytics platform featuring SQL-based data warehousing, advanced segmentation, and interactive Streamlit dashboard.

## 📊 Features

- **RFM Segmentation:** Customer lifetime value analysis
- **Sales Trends:** Time-series analysis of revenue, orders, products
- **Product Analytics:** Best/worst sellers, profit margins
- **Customer Cohort Analysis:** Retention by signup month
- **Geographic Analysis:** Sales by country & region
- **Interactive Dashboard:** Real-time filters & KPIs

## 🛠️ Tech Stack

- **Database:** SQLite with optimized queries
- **Analytics:** Pandas, NumPy, Scikit-learn
- **Visualization:** Plotly, Seaborn
- **Dashboard:** Streamlit

## 📁 Project Structure

```
ecommerce_analytics/
├── data/
│   ├── ecommerce.db          # SQLite database
│   └── sample_data.csv        # Sample dataset
├── src/
│   ├── database.py            # SQL operations
│   ├── analytics.py           # RFM, cohort, segmentation
│   ├── utils.py              # Helper functions
│   └── __init__.py
├── dashboard/
│   └── app.py                # Streamlit dashboard
├── SQL/
│   └── queries.sql           # Optimized queries
├── main.py                   # Data pipeline
└── requirements.txt
```

## 🚀 Quick Start

```bash
cd ecommerce_analytics
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
streamlit run dashboard/app.py
```

## 📈 Key Metrics

- **Total Revenue:** $XXX,XXX
- **Total Orders:** X,XXX
- **Avg Order Value:** $XX
- **Customer Retention:** XX%
- **Product Success Rate:** XX%
- **Geographic Diversity:** XX countries

## 🎯 Business Insights

1. **Customer Segmentation:** Champions, Loyal, Potential, At-Risk, Lost
2. **RFM Analysis:** Recency, Frequency, Monetary value scoring
3. **Cohort Retention:** Month-over-month retention curves
4. **Product Performance:** Profit margin analysis
5. **Seasonality:** Revenue patterns by month/quarter

## 📊 Dashboard Tabs

1. **Overview:** KPIs, revenue trends
2. **Customer Analysis:** RFM segmentation, cohorts
3. **Product Intelligence:** Top sellers, margins, categories
4. **Geographic:** Sales by country/region
5. **Advanced Analytics:** Churn prediction, recommendations

## 💼 Portfolio Value

- SQL expertise (data warehousing)
- Business analytics (RFM, cohort analysis)
- Python data manipulation
- Interactive visualization
- Production-grade dashboard

**Perfect for:** Data Analyst, Business Analyst, Product Manager roles
