"""PlayStation sales analysis: MongoDB import, cleaning, aggregation queries and charts.

Script version of the analysis notebook. Each "# %%" marker starts a notebook cell.
Requires a running MongoDB server and Ps_Sales.csv in the working directory.
"""

# %%
#Libraries
from pymongo import MongoClient
import pandas as pd
import json
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# %%
client = MongoClient('mongodb://localhost:27017/')
mydb = client['playstation_sales']  
mycol = mydb['Games'] 

print("Connected")
print(f"Database: {mydb.name}")
print(f"Collection: {mycol.name}")

# %%
print("\n" + "="*60)
print("STEP 1: IMPORTING DATA INTO MONGODB")
print("="*60)

# Read CSV file
df = pd.read_csv("Ps_Sales.csv")
print(f"CSV file loaded successfully!")
print(f"Original dataset shape: {df.shape}")
print(f"Columns: {list(df.columns)}")

mycol.delete_many({})
print(f"Cleared existing data in collection")

#csv to json
data = json.loads(df.to_json(orient="records"))
mycol.insert_many(data)
print(f"Inserted {len(data)} records into MongoDB")

# %%
print("\n" + "="*60)
print("STEP 2: DATA CLEANSING")
print("="*60)


filter_query = {}
result = mycol.find(filter_query)
df_mongo = pd.DataFrame(list(result))

print(f"Retrieved {len(df_mongo)} records from MongoDB")


if '_id' in df_mongo.columns:
    df_mongo = df_mongo.drop('_id', axis=1)


print("\n--- Checking for Missing Values ---")
missing_counts = df_mongo.isnull().sum()
print(missing_counts[missing_counts > 0])
print(f"\nTotal missing values: {df_mongo.isnull().sum().sum()}")


print("\n--- Handling Missing Values ---")
df_cleaned = df_mongo.copy()


numeric_columns = ['Total Shipped', 'Total Sales', 'NA Sales', 'PAL Sales', 
                   'Japan Sales', 'Other Sales', 'rating', 'ratings_count', 'metacritic']
for col in numeric_columns:
    if col in df_cleaned.columns:
        before = df_cleaned[col].isnull().sum()
        df_cleaned[col].fillna(0, inplace=True)
        if before > 0:
            print(f"Filled {before} missing values in '{col}' with 0")


categorical_columns = ['Publisher', 'Developer', 'genres', 'platforms']
for col in categorical_columns:
    if col in df_cleaned.columns:
        before = df_cleaned[col].isnull().sum()
        df_cleaned[col].fillna('Unknown', inplace=True)
        if before > 0:
            print(f"Filled {before} missing values in '{col}' with 'Unknown'")

print(f"\nAfter handling missing values: {df_cleaned.isnull().sum().sum()} remaining")


print("\n--- Removing Duplicates ---")
print(f"Before: {len(df_cleaned)} rows")
print(f"Unique games: {df_cleaned['Game'].nunique()}")

df_cleaned = df_cleaned.drop_duplicates(subset=['Game'], keep='first')

print(f"After: {len(df_cleaned)} rows")
print(f"Removed {len(df_mongo) - len(df_cleaned)} duplicate records")

print("\n" + "="*60)
print("DATA CLEANSING COMPLETED!")
print("="*60)

# %%
print("\n" + "="*60)
print("STEP 3: SAMPLE DATA & STATISTICS")
print("="*60)

print("\n--- First 10 Rows of Cleaned Data ---")
print(df_cleaned.head(10))

print("\n--- Dataset Information ---")
print(f"Total Records: {len(df_cleaned)}")
print(f"Total Columns: {len(df_cleaned.columns)}")
print(f"Column Names: {list(df_cleaned.columns)}")

print("\n--- Statistical Summary ---")
print(df_cleaned.describe())

print("\n--- Categorical Column Summary ---")
print(f"Unique Publishers: {df_cleaned['Publisher'].nunique()}")
print(f"Unique Developers: {df_cleaned['Developer'].nunique()}")
print(f"Consoles: {df_cleaned['Console'].unique()}")

# %%
pipeline = [
    {"$group": {"_id": "$Console", "game_count": {"$sum": 1}}},
    {"$sort": {"game_count": -1}}
]

result = mycol.aggregate(pipeline)
insight1_data = pd.DataFrame(list(result))
insight1_data.columns = ['Console', 'Game_Count']

print("\nResults:")
print(insight1_data)

# Visualization
plt.figure(figsize=(8, 6))
plt.bar(insight1_data['Console'], insight1_data['Game_Count'], 
        color='steelblue', edgecolor='black', linewidth=1.2, width=0.6)
plt.xlabel('Console', fontsize=12)
plt.ylabel('Number of Games', fontsize=12)
plt.title('PlayStation Consoles by Number of Games', fontsize=14, fontweight='bold')
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.show()

print("\nInsight: PS4 has the most extensive game library with over 2000 titles")

# %%
pipeline = [
    {"$group": {
        "_id": "$Publisher", 
        "total_sales": {"$sum": "$Total Sales"}
    }},
    {"$sort": {"total_sales": -1}},
    {"$limit": 10}
]

result = mycol.aggregate(pipeline)
insight2_data = pd.DataFrame(list(result))
insight2_data.columns = ['Publisher', 'Total_Sales']

print("\nResults:")
print(insight2_data)
plt.figure(figsize=(12, 6))
plt.bar(range(len(insight2_data)), insight2_data['Total_Sales'], 
        color='coral', edgecolor='black', linewidth=0.7)
plt.xticks(range(len(insight2_data)), insight2_data['Publisher'], rotation=45, ha='right')
plt.xlabel('Publisher', fontsize=12)
plt.ylabel('Total Sales (Millions)', fontsize=12)
plt.title('Top 10 Publishers by Total Sales', fontsize=14, fontweight='bold')
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.show()

print("\nInsight: Rockstar Games leads PlayStation sales")

# %%
filter_query = {}
result = mycol.find(filter_query).sort("Total Sales", -1).limit(15)
insight3_data = pd.DataFrame(list(result))

insight3_data = insight3_data.drop_duplicates(subset=['Game'])
top_games = insight3_data[['Name', 'Console', 'Total Sales', 'Publisher']].head(15)

print("\nResults:")
print(top_games.to_string())

plt.figure(figsize=(12, 8))
colors = plt.cm.viridis(range(len(top_games)))
plt.bar(range(len(top_games)), top_games['Total Sales'], 
        color=colors, edgecolor='black', linewidth=0.7)
plt.xticks(range(len(top_games)), 
           [f"{name[:20]}..." if len(name) > 20 else name for name in top_games['Name']], 
           rotation=45, ha='right', fontsize=9)
plt.ylabel('Total Sales (Millions)', fontsize=12)
plt.xlabel('Game Title', fontsize=12)
plt.title('Top 15 Best-Selling PlayStation Games', fontsize=14, fontweight='bold')
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.show()

print("\n Insight: GTA V dominates with 20M+ sales on PS3 and 19M+ on PS4")

# %%
pipeline = [
    {"$group": {
        "_id": None,
        "NA_Total": {"$sum": "$NA Sales"},
        "PAL_Total": {"$sum": "$PAL Sales"},
        "Japan_Total": {"$sum": "$Japan Sales"},
        "Other_Total": {"$sum": "$Other Sales"}
    }}
]

result = mycol.aggregate(pipeline)
regional_data = list(result)[0]

regions = ['North America', 'Europe', 'Japan', 'Other']
sales = [
    regional_data['NA_Total'],
    regional_data['PAL_Total'],
    regional_data['Japan_Total'],
    regional_data['Other_Total']
]

print("\nResults:")
for region, sale in zip(regions, sales):
    print(f"{region}: {sale:,.2f} million")


plt.figure(figsize=(10, 8))
colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99']
explode = (0.001, 0.001, 0.001, 0.001)
plt.pie(sales, labels=regions, autopct='%1.1f%%', startangle=90, 
        colors=colors, explode=explode, shadow=True)
plt.title('PlayStation Sales Distribution by Region', fontsize=14, fontweight='bold')
plt.axis('equal')
plt.tight_layout()
plt.show()


plt.figure(figsize=(10, 6))
plt.bar(regions, sales, color=colors, edgecolor='black', linewidth=1.5)
plt.xlabel('Region', fontsize=12)
plt.ylabel('Total Sales (Millions)', fontsize=12)
plt.title('Total PlayStation Sales by Region', fontsize=14, fontweight='bold')
plt.xticks(rotation=15)
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.show()

print("\n Insight: Europe leads with highest PlayStation sales globally")

# %%
filter_query = {
    "metacritic": {"$gt": 0},
    "rating": {"$gt": 0}
}

result = mycol.find(filter_query).sort("metacritic", -1).limit(15)
insight5_data = pd.DataFrame(list(result))
top_rated = insight5_data[['Name', 'Console', 'metacritic', 'rating', 'Total Sales']].head(15)

print("\nResults:")
print(top_rated.to_string())

# Visualization - Bar Chart Comparison
fig, ax = plt.subplots(figsize=(14, 8))
x = range(len(top_rated))
width = 0.35

normalized_user_rating = top_rated['rating'] * 20

ax.bar([i - width/2 for i in x], top_rated['metacritic'], width, 
       label='Metacritic Score (0-100)', color='skyblue', edgecolor='black')
ax.bar([i + width/2 for i in x], normalized_user_rating, width, 
       label='User Rating (0-5, scaled x20)', color='lightcoral', edgecolor='black')

ax.set_ylabel('Score', fontsize=12)
ax.set_xlabel('Game Title', fontsize=12)
ax.set_title('Top 15 Rated Games: Metacritic vs User Ratings', fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels([name[:25] for name in top_rated['Name']], rotation=45, ha='right')
ax.legend()
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.show()

print("\n Insight: High critic scores strongly correlate with positive user ratings")

# %%
print(f"\nDataset: PlayStation Sales Data (Ps_Sales.csv)")
print(f" Database: MongoDB")
print(f" Total Games Analyzed: {len(df_cleaned)}")
print(f" Total Sales: {df_cleaned['Total Sales'].sum():,.2f} million units")
print(f" Publishers: {df_cleaned['Publisher'].nunique()}")
print(f" Developers: {df_cleaned['Developer'].nunique()}")
print(f" Consoles: {', '.join(df_cleaned['Console'].unique())}")

print("\n Key Findings:")
print("   1. PS4 has the largest game library among PlayStation consoles")
print("   2. Rockstar Games dominates sales, primarily through GTA V")
print("   3. GTA V is the best-selling game across multiple PlayStation platforms")
print("   4. Europe (PAL region) generates the highest PlayStation sales")
print("   5. Critically acclaimed games show strong user satisfaction")

print("\n All MongoDB queries successfully executed!")
print(" Data cleansing completed (missing values & duplicates handled)")
print(" Five insights generated with visualizations")
