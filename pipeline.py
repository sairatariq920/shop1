(print
("Hello, World!"))
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
 
customers = pd.read_csv("data/raw/customers.csv")
orders = pd.read_csv("data/raw/orders.csv")
 
print("Customers:", len(customers))
print("Orders:", len(orders))
print(orders[["order_id", "category", "qty", "price", "rating"]].head(3))
print(orders.isna().sum())
print("Copies:", orders.duplicated().sum())
raw_count = len(orders)
orders = orders.drop_duplicates()
copies = raw_count - len(orders)
print("After removing copies:", len(orders))

orders["category"] = orders["category"].str.strip().str.title()
orders["category"] = orders["category"].replace(
    {"Electronic": "Electronics", "Clothes": "Clothing"})
print(orders["category"].unique())
orders["price"] = orders["price"].str.replace("Rs", "").str.replace(",", "").str.strip()
orders["price"] = pd.to_numeric(orders["price"])
print(orders["price"].head(3))
orders["order_date"] = pd.to_datetime(
    orders["order_date"], format="%Y-%m-%d", errors="coerce")
print("Wrong dates:", orders["order_date"].isna().sum())
orders["reason"] = ""
orders.loc[orders["qty"].isna(), "reason"] = "qty is missing"
orders.loc[orders["qty"] < 1, "reason"] = "qty is below 1"
orders.loc[orders["price"] > 100000, "reason"] = "price is too high"
orders.loc[orders["order_date"].isna(), "reason"] = "date does not exist"
 
rejected = orders[orders["reason"] != ""]
orders = orders[orders["reason"] == ""].drop(columns="reason")
print(rejected[["order_id", "reason"]])
print("Clean orders:", len(orders))
print(raw_count, "-", copies, "-", len(rejected), "=", len(orders))
assert raw_count - copies - len(rejected) == len(orders)
customers = customers.drop_duplicates()
customers["city"] = customers["city"].str.strip().str.title().fillna("Unknown")
print(len(customers), "customers")
print(customers["city"].unique())
orders["total"] = orders["qty"] * orders["price"]
print("Total sales:", orders["total"].sum())
con = sqlite3.connect("data/shop.db")
customers.to_sql("customers", con, if_exists="replace", index=False)
orders.to_sql("orders", con, if_exists="replace", index=False)
print("Saved in shop.db")
query = """
SELECT orders.*, COALESCE(customers.city, 'Unknown') AS city
FROM orders
LEFT JOIN customers ON orders.customer_id = customers.customer_id
"""
data = pd.read_sql_query(query, con)
con.close()
print("Rows after join:", len(data))
data.to_csv("data/clean/orders_clean.csv", index=False)
rejected.to_csv("data/clean/rejected_orders.csv", index=False)
print("Files saved")
by_category = data.groupby("category")["total"].sum().sort_values(ascending=False)
print(by_category)
 
plt.figure()
plt.bar(by_category.index, by_category.values)
plt.title("Electronics earns the most")
plt.xlabel("Category")
plt.ylabel("Sales (Rs)")
plt.tight_layout()
plt.savefig("charts/1_category.png")
data["month"] = data["order_date"].str[:7]
by_month = data.groupby("month")["total"].sum()
print(by_month)
 
plt.figure()
plt.plot(by_month.index, by_month.values, marker="o")
plt.ylim(bottom=0)
plt.title("Sales per month")
plt.xlabel("Month")
plt.ylabel("Sales (Rs)")
plt.tight_layout()
plt.savefig("charts/2_month.png")
fast = data.loc[data["delivery_days"] <= 2, "rating"].mean()
slow = data.loc[data["delivery_days"] >= 5, "rating"].mean()
print("Fast:", round(fast, 2), " Slow:", round(slow, 2))
 
plt.figure()
plt.scatter(data["delivery_days"], data["rating"])
plt.title("Slower delivery goes with lower ratings")
plt.xlabel("Delivery days")
plt.ylabel("Rating")
plt.tight_layout()
plt.savefig("charts/3_rating.png")
print(data.groupby("city")["delivery_days"].median().sort_values())
with open("quality_report.txt", "w") as report:
    report.write(f"Raw orders: {raw_count}\n")
    report.write(f"Copies removed: {copies}\n")
    report.write(f"Rejected: {len(rejected)}\n")
    report.write(f"Clean orders: {len(orders)}\n\n")
    report.write(rejected[["order_id", "reason"]].to_string(index=False))
print("Report saved")
