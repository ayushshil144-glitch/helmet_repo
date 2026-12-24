import pandas as pd
import re
import os

# 1. Load the CSV file (telling pandas there are no headers)
df = pd.read_csv("data/violations_log.csv", header=None, names=["Timestamp", "PlateNumber", "ImagePath"])

# 2. Fix common OCR mistakes and clean the text
def clean_plate_text(plate):
    if pd.isna(plate):
        return ""
    plate = str(plate).upper()
    
    # Fix common OCR errors (O to 0, I to 1, etc.)
    plate = plate.replace("O", "0").replace("I", "1").replace(" ", "")
    
    # Fix the specific error we saw: "Z0" should be "ZD"
    plate = plate.replace("Z0", "ZD")
    
    # Remove any character that is not A-Z or 0-9
    plate = re.sub(r'[^A-Z0-9]', '', plate)
    return plate

df["PlateNumber"] = df["PlateNumber"].apply(clean_plate_text)

# 3. Strict Indian Plate Validation
# Requires 2 letters, 2 numbers, 1-2 letters, 4 numbers (e.g., MP04ZD7116)
def is_valid_plate(plate):
    if pd.isna(plate) or len(plate) < 8:
        return False
    match = re.match(r"^[A-Z]{2}[0-9]{2}[A-Z]{1,2}[0-9]{4}$", plate)
    return bool(match)

initial_count = len(df)

# Remove the garbage data (like "04011", "MPO4C", "JAZUCE")
df = df[df["PlateNumber"].apply(is_valid_plate)]

# 4. Remove duplicates (keep only the first time we saw this bike)
df_clean = df.drop_duplicates(subset=["PlateNumber"], keep="first")

# 5. Save to a new file WITH a header this time
df_clean.to_csv("data/cleaned_violations.csv", index=False, header=["Timestamp", "PlateNumber", "ImagePath"])

print("=" * 40)
print("🧹 CLEANUP COMPLETE 🧹")
print("=" * 40)
print(f"Total original rows     : {initial_count}")
print(f"Garbage removed         : {initial_count - len(df)}")
print(f"Duplicates removed      : {len(df) - len(df_clean)}")
print(f"Total CLEAN violations  : {len(df_clean)}")
print("=" * 40)
print("Saved to: data/cleaned_violations.csv")