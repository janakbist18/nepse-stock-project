from nepse_pipeline.src.fetch_nepse import fetch_nepse_index

df = fetch_nepse_index("2016-12-01", "2016-12-31")
print(df.head())
print("Rows:", len(df))
print(df.columns.tolist())