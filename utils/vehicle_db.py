import pandas as pd
import os

OWNERS_CSV = "data/owners.csv"

def init_owner_db():
    # Just ensures the data folder exists; owner data is now in owners.csv
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(OWNERS_CSV):
        # Create empty template if missing
        df = pd.DataFrame(columns=["plate", "owner_name", "email"])
        df.to_csv(OWNERS_CSV, index=False)

def get_owner(plate):
    try:
        df = pd.read_csv(OWNERS_CSV)
        row = df[df["plate"].astype(str).str.upper() == str(plate).upper()]
        if not row.empty:
            return {
                "name": row.iloc[0]["owner_name"],
                "email": row.iloc[0]["email"]
            }
    except Exception as e:
        print(f"Owner DB read error: {e}")
    return None