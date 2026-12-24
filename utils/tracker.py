import time
import re

class ViolationTracker:
    def __init__(self, cooldown_seconds=10):
        self.detected_plates = {} 
        self.cooldown = cooldown_seconds

    def is_new_violation(self, plate_text):
        current_time = time.time()
        
        # 1. Clean up the text (Fix O to 0, Z0 to ZD, etc.)
        plate_text = str(plate_text).upper().replace(" ", "")
        plate_text = plate_text.replace("O", "0").replace("I", "1").replace("Z0", "ZD")
        plate_text = re.sub(r'[^A-Z0-9]', '', plate_text)

        # 2. Reject garbage data instantly
        # Must match Indian format: 2 letters, 2 numbers, 1-2 letters, 4 numbers
        if not re.match(r"^[A-Z]{2}[0-9]{2}[A-Z]{1,2}[0-9]{4}$", plate_text):
            return False # It's garbage, don't log it

        # 3. Check for duplicates (we will use a 10-minute cooldown now)
        if plate_text in self.detected_plates:
            last_seen_time = self.detected_plates[plate_text]
            if current_time - last_seen_time < 600: # 600 seconds = 10 minutes
                return False
        
        # This is a new, valid violation
        self.detected_plates[plate_text] = current_time
        return True