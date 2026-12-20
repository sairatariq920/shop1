import pandas as pd
import streamlit as st
 
data = pd.read_csv("data/clean/orders_clean.csv")
data["month"] = data["order_date"].str[:7]
st.title("Shop sales dashboard")
cities = sorted(data["city"].unique())
chosen_cities = st.sidebar.multiselect("City", cities, default=cities)
 	
categories = sorted(data["category"].unique())
chosen_categories = st.sidebar.multiselect("Category", categories, default=categories)
 
view = data[data["city"].isin(chosen_cities) & data["category"].isin(chosen_categories)]
a, b, c = st.columns(3)
a.metric("Total sales (Rs)", f"{view['total'].sum():,.0f}")
b.metric("Orders", len(view))
c.metric("Average rating", round(view["rating"].mean(), 2))
st.subheader("Sales by category")
st.bar_chart(view.groupby("category")["total"].sum())
 
st.subheader("Sales per month")
st.line_chart(view.groupby("month")["total"].sum())
 
st.subheader("Delivery days and rating")
st.scatter_chart(view, x="delivery_days", y="rating")
 
st.subheader("Orders")
st.dataframe(view)
