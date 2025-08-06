# upload_to_mongo.py

import pandas as pd
import pymongo

# Load the CSV
df = pd.read_csv("layoffs.csv")

# Clean column names
df.columns = [col.strip().lower().replace(' ', '_') for col in df.columns]

# Optional: Rename columns if they are inconsistent
if 'date_' in df.columns:
    df.rename(columns={'date_': 'date'}, inplace=True)
if 'date(yyyy-mm-dd)' in df.columns:
    df.rename(columns={'date(yyyy-mm-dd)': 'date'}, inplace=True)

# Connect to local MongoDB (Compass)
client = pymongo.MongoClient("mongodb://localhost:27017/")
db = client["layoffs_db"]
collection = db["layoff_data"]

# Clean collection before inserting
collection.delete_many({})
collection.insert_many(df.to_dict(orient="records"))

print("✅ Successfully uploaded cleaned data to MongoDB Compass!")
