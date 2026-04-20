from src.fetch_nepse import fetch_nepse_index
import pandas as pd

def clean_data(df):
    df = df.rename(columns={
        "current": "close",
        "published_date": "date"
    })

    df["date"] = pd.to_datetime(df["date"])
    return df

all_data = []

for year in range(2016, 2027):
    print(f"Fetching {year}...")

    df = fetch_nepse_index(f"{year}-01-01", f"{year}-12-31")

    if not df.empty:
        df = clean_data(df)
        all_data.append(df)

final_df = pd.concat(all_data)
final_df.to_csv("nepse_10_year_data.csv", index=False)

print("✅ DONE")