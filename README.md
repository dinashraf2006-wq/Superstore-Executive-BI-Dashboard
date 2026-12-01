# Superstore Executive BI Dashboard

An interactive Streamlit dashboard for exploring the Sample Superstore dataset.

## Features
- Five KPI cards: Sales, Profit, Orders, Units Sold, and Profit Margin
- Interactive filters for region, category, customer segment, shipping mode, and order date
- Plotly visuals: monthly sales trend, regional comparison, category/sub-category profitability, and discount vs. profit
- Automated business insight callouts
- Filtered CSV download
- Empty-state handling when filters return no records

## Dataset
Place `Sample - Superstore.csv` inside the `data/` folder. The included dataset contains 9,994 rows and 21 columns.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Push this repository to GitHub.
2. Open https://share.streamlit.io and sign in with GitHub.
3. Choose **Create app**, select this repository, branch `main`, and file `app.py`.
4. Deploy. Copy the public app URL into your submission form.

## Repository structure
```text
.
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml
└── data/
    └── Sample - Superstore.csv
```

## Business recommendations to validate against the filtered dashboard
1. Review sub-categories with negative total profit before increasing their sales promotions.
2. Compare profit outcomes across discount levels and set discount limits where higher discounts coincide with weaker profit.
3. Prioritize regions and categories that combine strong sales with positive profit, rather than using sales volume alone.

## Important
The public deployment URL is created only after you deploy the app through your own GitHub/Streamlit accounts. Add that live URL to this README and to the assignment form after deployment.
