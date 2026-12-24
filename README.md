markdown
# 🏍️ Helmet & Number Plate Detection System with Automated E-Challan

An AI-powered traffic monitoring dashboard built with **Streamlit**, **YOLO (Ultralytics)**, and **PaddleOCR**. It detects motorcycle riders without helmets, extracts the number plate, looks up the vehicle owner, and automatically sends an official-style **PDF E-Challan** via email.

## ✨ Features
- **Real-time Detection:** Detects `with helmet`, `without helmet`, `rider`, and `number plate`.
- **OCR:** Extracts number plate text using PaddleOCR.
- **Full Bike Evidence:** Saves both the cropped plate and a padded full-rider/bike photo as evidence.
- **10-Minute Cooldown:** Prevents duplicate violation logs/spam for the same plate within 10 minutes.
- **Owner Lookup:** Matches detected plates against `data/owners.csv`.
- **Automated E-Challan:** Generates a formatted PDF challan (with evidence photo) and emails it via Gmail SMTP.
- **Input Sources:** Supports **Upload Image**, **Upload Video**, and **Live Camera**.
- **Live Dashboard:** Shows annotated video feed and live violation logs.

## 📁 Project Structure
```text
helmet_repo/
├── .streamlit/              # Streamlit config
├── models/
│   └── best.pt              # Trained YOLO model (download separately - see below)
├── utils/
│   ├── __init__.py
│   ├── database.py          # CSV & image logging
│   ├── detector.py          # YOLO detection + violation logic + rider crop
│   ├── email_sender.py      # PDF e-challan generator + Gmail sender
│   ├── fine_hook.py         # Reads violation log & triggers emails
│   ├── ocr.py               # PaddleOCR plate reader
│   ├── tracker.py           # 10-min duplicate cooldown + Indian plate validation
│   └── vehicle_db.py        # Reads owner data from owners.csv
├── data/                    # Auto-created on run (logs, challans)
    |___owner.csv            #frormat(plate,owner_name,email
                                     WB24X9876,Rahul Sharma,example@gmail.com)
├── clean_csv.py             # Optional utility to clean logged plate text
├── main_app.py              # Streamlit entry point
├── requirements.txt         # Python dependencies
├── .env.example             # Template for email credentials
└── .gitignore
🚀 Setup & Installation
1. Prerequisites
Python 3.10 or 3.11 (recommended)

Internet connection on first run (PaddleOCR downloads models once)

A Gmail account with 2-Step Verification enabled

2. Clone the repository
bash
git clone https://github.com/your-username/helmet_repo.git
cd helmet_repo
3. Create a virtual environment & install dependencies
bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Mac/Linux:
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt
(If you have no GPU and torch takes too long, install CPU wheels first: pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu)

4. Add the trained model
Place your trained YOLO weights file at:

text
models/best.pt
(If hosted externally, download it from: <PUT YOUR GOOGLE DRIVE LINK HERE>)

5. Configure Email Credentials (.env)
Copy .env.example to .env:

bash
cp .env.example .env
Edit .env and add your Gmail and App Password (16 characters, NOT your normal password):

env
SENDER_EMAIL=your_email@gmail.com
APP_PASSWORD=xxxx xxxx xxxx xxxx
How to get a Gmail App Password:
Google Account → Security → Turn ON 2-Step Verification → App Passwords → Generate for "Mail".

6. Run the App
bash
streamlit run main_app.py
Open http://localhost:8501 in your browser.

📄 Owner Database Format (data/owners.csv)
When the app runs for the first time, it creates data/owners.csv with headers:

csv
plate,owner_name,email
WB24X9876,Rahul Sharma,example@gmail.com
Add vehicle plates (uppercase, no spaces) to match what the OCR detects.

⚙️ How It Works
YOLO detects the rider, helmet status, and number plate.

If without helmet + number plate are inside the rider box, PaddleOCR reads the plate.

tracker.py checks Indian plate format (AA00AA0000) and 10-min cooldown.

database.py logs the violation to data/violations_log.csv and saves the plate crop.

detector.py also saves a padded full rider/bike crop (rider_<plate>_<time>.jpg).

fine_hook.py checks the log, finds the owner in owners.csv, and calls email_sender.py.

email_sender.py creates data/challan_CH-XXXXXXXX.pdf (with the bike photo) and emails it.

Sent fines are recorded in data/fines_sent.csv so they aren't sent twice.

⚠️ Important Notes
Never commit .env — it is listed in .gitignore.

Live Camera uses the local computer's webcam (cv2.VideoCapture), so it only works when running locally.

First run may take 1–2 minutes while PaddleOCR downloads its models.

The terminal warning torch.classes ... __path__._path is harmless and can be ignored.

Without a helmet fine amount defaults to Rs. 1000 (configurable in utils/email_sender.py).

📜 License
For educational/project use. Ensure compliance with local traffic laws and privacy regulations before deploying in production.

text

---

**Quick note on the "Model Download" link:** 
In section 4, there's `<PUT YOUR GOOGLE DRIVE LINK HERE>`. When you upload your `best.pt` to Google Drive, replace that placeholder with the actual link so your friend/teacher can download it.

Create this file, save it, then run `git status` in your terminal and paste the output.
