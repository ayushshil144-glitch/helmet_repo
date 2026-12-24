import os
import glob
import pandas as pd
from utils.database import LOG_FILE_PATH
from utils.vehicle_db import get_owner
from utils.email_sender import send_fine_email

FINE_LOG = "data/fines_sent.csv"

def find_rider_image(plate):
    matches = glob.glob(f"data/detected_plates/rider_{plate}_*.jpg")
    if matches:
        return max(matches, key=os.path.getmtime)
    return None

def process_pending_fines():
    try:
        df = pd.read_csv(LOG_FILE_PATH)
    except Exception:
        return []
    if df.empty:
        return []

    done = set()
    if os.path.exists(FINE_LOG):
        done = set(pd.read_csv(FINE_LOG)["PlateNumber"].astype(str))

    results = []
    for _, row in df.iterrows():
        plate = str(row["PlateNumber"])
        img = str(row["ImagePath"])
        if plate in done:
            continue
        
        owner = get_owner(plate)
        if not owner:
            continue

        rider_img = find_rider_image(plate)
        image_to_send = rider_img if rider_img else img

        try:
            cid = send_fine_email(owner["email"], owner["name"], plate, image_to_send)
            results.append({
                "PlateNumber": plate, 
                "ChallanID": cid,
                "Email": owner["email"], 
                "Status": "Sent"
            })
            done.add(plate)
        except Exception as e:
            results.append({
                "PlateNumber": plate, 
                "ChallanID": "N/A",
                "Email": owner["email"], 
                "Status": f"Failed: {e}"
            })

    if results:
        new = pd.DataFrame(results)
        if not os.path.exists(FINE_LOG):
            new.to_csv(FINE_LOG, index=False)
        else:
            new.to_csv(FINE_LOG, mode="a", header=False, index=False)
            
    return results