import pandas as pd
import plotly.express as px

sales = pd.read_csv("store_sales_india.csv", parse_dates=["order_date"])
coords = pd.read_csv("city_coordinates.csv")

state = sales.groupby("state").agg(
    sales_inr=("sales_inr","sum"),
    profit_inr=("profit_inr","sum"),
    orders=("order_id","nunique"),
    customers=("customer_id","nunique")
).reset_index()
state["sales_per_customer"] = state.sales_inr / state.customers
state["profit_margin_pct"] = state.profit_inr / state.sales_inr * 100
yearly = sales.assign(year=sales.order_date.dt.year).pivot_table(
    index="state", columns="year", values="sales_inr", aggfunc="sum", fill_value=0
)
state = state.merge(yearly.reset_index(), on="state")
state["sales_growth_2025_pct"] = (state[2025] - state[2024]) / state[2024] * 100

city = sales.groupby(["city","state"], as_index=False).agg(
    sales_inr=("sales_inr","sum"), profit_inr=("profit_inr","sum"),
    orders=("order_id","nunique"), customers=("customer_id","nunique")
).merge(coords[["city","latitude","longitude"]], on="city")

# Interactive bubble map: colour and size show sales; colour legend is automatic.
fig = px.scatter_geo(city, lat="latitude", lon="longitude",
    size="sales_inr", color="sales_inr", hover_name="city",
    hover_data=["state","profit_inr","orders","customers"],
    scope="asia", title="Sales by city, India (2024–2025)",
    color_continuous_scale="YlOrRd", size_max=35)
fig.update_geos(fitbounds="locations")
fig.write_html("india_city_sales_map.html")
fig.show()

# Presence = distinct customers; demand = sales per customer.
state["sales_per_customer"] = state.sales_inr / state.customers
median_presence = state.customers.median()
median_demand = state.sales_per_customer.median()
print(state.sort_values("sales_inr", ascending=False))
print("Median customers:", median_presence, "Median sales/customer:", median_demand)
