# weather_analysis_with_graphs.py

from pyspark.sql import SparkSession
from pyspark.sql.functions import avg, max, min
from pymongo import MongoClient
import matplotlib.pyplot as plt

# -------------------------------
# 1️⃣ Start Spark Session
# -------------------------------
spark = SparkSession.builder \
    .appName("Weather Data Analysis with Graphs") \
    .getOrCreate()

# -------------------------------
# 2️⃣ Load CSV Data
# -------------------------------
df = spark.read.csv("data/weather.csv", header=True, inferSchema=True)
print("Original Weather Data:")
df.show()

# -------------------------------
# 3️⃣ Compute statistics per city
# -------------------------------
stats = df.groupBy("city").agg(
    avg("temperature").alias("avg_temp"),
    max("temperature").alias("max_temp"),
    min("temperature").alias("min_temp")
)

print("City-wise Temperature Stats:")
stats.show()

# -------------------------------
# 4️⃣ Store stats into MongoDB
# -------------------------------
client = MongoClient("mongodb://localhost:27017/")
db = client["weatherDB"]
collection = db["temperature_stats"]

collection.insert_many(stats.toPandas().to_dict("records"))
print("Data successfully inserted into MongoDB!")

# -------------------------------
# 5️⃣ Visualization
# -------------------------------
# Convert Spark DataFrame to Pandas
pdf = stats.toPandas()
cities = pdf['city'].tolist()
avg_temps = pdf['avg_temp'].tolist()
max_temps = pdf['max_temp'].tolist()
min_temps = pdf['min_temp'].tolist()

# ---------- Bar Chart ----------
plt.figure(figsize=(8,5))
plt.bar(cities, avg_temps, color='skyblue')
plt.title('Average Temperature per City')
plt.xlabel('City')
plt.ylabel('Average Temperature (°C)')
plt.show()

# ---------- Line Chart ----------
plt.figure(figsize=(8,5))
plt.plot(cities, max_temps, marker='o', label='Max Temp', color='red')
plt.plot(cities, min_temps, marker='o', label='Min Temp', color='blue')
plt.plot(cities, avg_temps, marker='o', label='Avg Temp', color='green')
plt.title('Temperature Trend per City')
plt.xlabel('City')
plt.ylabel('Temperature (°C)')
plt.legend()
plt.grid(True)
plt.show()

# ---------- Pie Chart ----------
plt.figure(figsize=(6,6))
plt.pie(avg_temps, labels=cities, autopct='%1.1f%%', startangle=140, colors=['#ff9999','#66b3ff','#99ff99'])
plt.title('Average Temperature Distribution')
plt.show()

# -------------------------------
# 6️⃣ Stop Spark
# -------------------------------
spark.stop()
