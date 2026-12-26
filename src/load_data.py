"""Load all Olist CSV files from the data/ folder into the olist_store MySQL database."""
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

# Connection to the olist-mysql Docker container (port 3308).
# Later we will move this password into a .env file.
engine = create_engine("mysql+pymysql://root:olistpass@127.0.0.1:3308/olist_store")

# The data/ folder sits next to src/, one level up from this file
data_folder = Path(__file__).parent.parent / "data"

for csv_file in sorted(data_folder.glob("*.csv")):
    # Turn the file name into a short table name:
    # olist_orders_dataset.csv -> orders
    table_name = csv_file.stem.replace("olist_", "").replace("_dataset", "")

    df = pd.read_csv(csv_file)

    # Turn date columns from text into real dates
    for column in df.columns:
        if "date" in column or "timestamp" in column or column.endswith("_at"):
            df[column] = pd.to_datetime(df[column])

    df.to_sql(table_name, engine, if_exists="replace", index=False, chunksize=10000)

    
    print(f"Loaded {table_name}: {len(df):,} rows")

print("Done! All tables are in olist_store.")