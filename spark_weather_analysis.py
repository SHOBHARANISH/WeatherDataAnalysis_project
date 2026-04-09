from pyspark.sql import SparkSession
from pyspark.sql.functions import avg, max, min, sum
from pymongo import MongoClient

# 1️⃣ Start Spark Session
spark = SparkSession.builder \
    .appName("Weather Data Analysis") \
    .getOrCreate()

# 2️⃣ Load CSV
df = spark.read.csv("data/weather.csv", header=True, inferSchema=True)
print("Weather Data:")
df.show()

# 3️⃣ Aggregations

# Average temperature per city
avg_temp = df.groupBy("city").agg(avg("temperature").alias("avg_temp"))
print("Average Temperature per City:")
avg_temp.show()

# Max temperature per city
max_temp = df.groupBy("city").agg(max("temperature").alias("max_temp"))
print("Maximum Temperature per City:")
max_temp.show()

# Total rainfall per city
total_rainfall = df.groupBy("city").agg(sum("rainfall").alias("total_rainfall"))
print("Total Rainfall per City:")
total_rainfall.show()

# 4️⃣ Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["weatherDB"]

# 5️⃣ Insert results into collections
db["avg_temperature"].insert_many(avg_temp.toPandas().to_dict("records"))
db["max_temperature"].insert_many(max_temp.toPandas().to_dict("records"))
db["total_rainfall"].insert_many(total_rainfall.toPandas().to_dict("records"))

print("Data successfully inserted into MongoDB!")

# 6️⃣ Stop Spark
spark.stop()
