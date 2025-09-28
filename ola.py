import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import sqlite3
import plotly.express as px

file_path = "/content/56d3e6db-2de9-43a5-b65a-acf212b53253.xlsx"
df = pd.read_excel(file_path)

print("Dataset Loaded Successfully!")
print("Shape:", df.shape)
display(df.head())

df.columns = df.columns.str.strip().str.replace(" ", "_").str.replace("-", "_")
for col in df.select_dtypes(include=[np.number]).columns:
    df[col] = df[col].fillna(df[col].mean())
for col in df.select_dtypes(include=["object"]).columns:
    df[col] = df[col].fillna("Unknown")

if "Ride_Date" in df.columns:
    df["Ride_Date"] = pd.to_datetime(df["Ride_Date"], errors="coerce")

conn = sqlite3.connect(":memory:")
df.to_sql("ola_rides", conn, index=False, if_exists="replace")

queries = {
    "Q1. Successful Bookings": "SELECT * FROM ola_rides WHERE Ride_Status='Success';",
    "Q2. Avg Ride Distance per Vehicle": "SELECT Vehicle_Type, AVG(Ride_Distance) as avg_distance FROM ola_rides GROUP BY Vehicle_Type;",
    "Q3. Cancelled by Customers": "SELECT COUNT(*) as total_cancelled FROM ola_rides WHERE Ride_Status='Cancelled' AND Cancel_Reason LIKE '%Customer%';",
    "Q4. Top 5 Customers by Rides": "SELECT Customer_ID, COUNT(*) as rides FROM ola_rides GROUP BY Customer_ID ORDER BY rides DESC LIMIT 5;",
    "Q5. Driver Cancel Reasons": "SELECT COUNT(*) as driver_cancels FROM ola_rides WHERE Ride_Status='Cancelled' AND Cancel_Reason IN ('Personal Issues','Car Issues');",
    "Q6. Prime Sedan Ratings": "SELECT MAX(Driver_Rating) as max_rating, MIN(Driver_Rating) as min_rating FROM ola_rides WHERE Vehicle_Type='Prime Sedan';",
    "Q7. Payment by UPI": "SELECT * FROM ola_rides WHERE Payment_Method='UPI';",
    "Q8. Avg Customer Rating per Vehicle": "SELECT Vehicle_Type, AVG(Customer_Rating) as avg_rating FROM ola_rides GROUP BY Vehicle_Type;",
    "Q9. Total Booking Value (Success)": "SELECT SUM(Booking_Value) as total_value FROM ola_rides WHERE Ride_Status='Success';",
    "Q10. Incomplete Rides": "SELECT Ride_ID, Cancel_Reason FROM ola_rides WHERE Ride_Status!='Success';"
}

print("\n SQL RESULTS")
for name, q in queries.items():
    print(f"\n--- {name} ---")
    result = pd.read_sql(q, conn)
    display(result)

if "Ride_Date" in df.columns:
    plt.figure(figsize=(10,4))
    df.groupby("Ride_Date").size().plot(kind="line")
    plt.title("Ride Volume Over Time")
    plt.xlabel("Date")
    plt.ylabel("Number of Rides")
    plt.show()

plt.figure(figsize=(6,4))
sns.countplot(x="Ride_Status", data=df, order=df["Ride_Status"].value_counts().index)
plt.title("Booking Status Breakdown")
plt.show()

if "Vehicle_Type" in df.columns:
    vtype = df.groupby("Vehicle_Type")["Ride_Distance"].sum().nlargest(5).reset_index()
    sns.barplot(x="Vehicle_Type", y="Ride_Distance", data=vtype)
    plt.title("Top 5 Vehicle Types by Ride Distance")
    plt.show()

if "Customer_Rating" in df.columns:
    avg_rating = df.groupby("Vehicle_Type")["Customer_Rating"].mean().reset_index()
    sns.barplot(x="Vehicle_Type", y="Customer_Rating", data=avg_rating)
    plt.title("Average Customer Ratings by Vehicle Type")
    plt.show()

if "Booking_Value" in df.columns:
    rev = df.groupby("Payment_Method")["Booking_Value"].sum().reset_index()
    fig = px.pie(rev, names="Payment_Method", values="Booking_Value", title="Revenue by Payment Method")
    fig.show()

top_cust = df.groupby("Customer_ID")["Booking_Value"].sum().nlargest(5).reset_index()
sns.barplot(x="Customer_ID", y="Booking_Value", data=top_cust)
plt.title("Top 5 Customers by Total Booking Value")
plt.show()

if "Ride_Date" in df.columns:
    plt.figure(figsize=(10,4))
    sns.boxplot(x=df["Ride_Date"].dt.day, y="Ride_Distance", data=df)
    plt.title("Ride Distance Distribution Per Day")
    plt.show()

cancel_reasons = df[df["Ride_Status"]=="Cancelled"]["Cancel_Reason"].value_counts().reset_index()
sns.barplot(x="index", y="Cancel_Reason", data=cancel_reasons)
plt.title("Cancelled Rides Reasons")
plt.xticks(rotation=45)
plt.show()

plt.figure(figsize=(6,4))
sns.histplot(df["Driver_Rating"], bins=10, kde=True)
plt.title("Driver Ratings Distribution")
plt.show()

if "Customer_Rating" in df.columns and "Driver_Rating" in df.columns:
    plt.figure(figsize=(6,6))
    sns.scatterplot(x="Customer_Rating", y="Driver_Rating", data=df, alpha=0.6)
    plt.title("Customer vs Driver Ratings")
    plt.show()

print("\n All SQL + Power BI questions executed successfully!")
