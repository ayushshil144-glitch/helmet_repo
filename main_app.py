import streamlit as st
import cv2
import tempfile
import numpy as np
from ultralytics import YOLO
from paddleocr import PaddleOCR
from utils.detector import process_frame
from utils.tracker import ViolationTracker
from utils.database import initialize_database, LOG_FILE_PATH
# --- NEW: Fine system imports ---
from utils.vehicle_db import init_owner_db
from utils.fine_hook import process_pending_fines
# --------------------------------
import pandas as pd

# --- Streamlit Page Configuration ---
st.set_page_config(
    page_title="Helmet & Number Plate Detection System",
    page_icon="🏍️",
    layout="wide"
)

# --- Title and Description ---
st.title("🏍️ Helmet & Number Plate Detection System")
st.markdown("A professional dashboard to monitor helmet law violations in real-time using AI.")

# --- Model Caching ---
@st.cache_resource
def load_yolo_model():
    model = YOLO("models/best.pt")
    return model

@st.cache_resource
def load_ocr_model():
    ocr = PaddleOCR(use_angle_cls=True, lang='en', show_log=False)
    return ocr

# --- Load Models ---
with st.spinner('Loading AI models, please wait...'):
    yolo_model = load_yolo_model()
    ocr_model = load_ocr_model()

# --- Initialize Database and Tracker ---
initialize_database()
init_owner_db()  # --- NEW: ensure owners.csv / data folder exists ---
if 'tracker' not in st.session_state:
    st.session_state.tracker = ViolationTracker(cooldown_seconds=600) # 10 minute cooldown

# --- UI Layout ---
col1, col2 = st.columns([3, 2])

with col1:
    st.header("📹 Video / Image Feed")
    stframe = st.empty() # Placeholder for the video feed

with col2:
    st.header("📊 Live Violation Logs")
    log_placeholder = st.empty() # Placeholder for logs
    st.markdown("---")
    st.header("📂 View All Detected Violations")
    if st.button("Refresh Log Data"):
        pass # Just to trigger a rerun and refresh the data
    
    try:
        df_logs = pd.read_csv(LOG_FILE_PATH)
        st.dataframe(df_logs, height=300, use_container_width=True)
    except pd.errors.EmptyDataError:
        st.info("No violations have been logged yet.")
    except FileNotFoundError:
        st.error(f"Log file not found at {LOG_FILE_PATH}. Please ensure the 'data' directory exists.")

# --- Sidebar for Input Options ---
st.sidebar.header("⚙️ Configuration")
source_option = st.sidebar.radio("Select Input Source", ["Upload Image", "Upload Video", "Live Camera"], index=0)

video_path = None

# --- 1. IMAGE UPLOAD LOGIC ---
if source_option == "Upload Image":
    uploaded_image = st.sidebar.file_uploader("Choose an image file", type=["jpg", "jpeg", "png"])
    if uploaded_image is not None:
        # Convert uploaded file to OpenCV format
        file_bytes = np.asarray(bytearray(uploaded_image.read()), dtype=np.uint8)
        image_frame = cv2.imdecode(file_bytes, 1)
        
        with st.spinner("Processing Image..."):
            # Process the image
            annotated_frame, new_logs = process_frame(image_frame, yolo_model, ocr_model, st.session_state.tracker)
            
            # Display (Fixed to use_column_width for older Streamlit)
            stframe.image(annotated_frame, channels="BGR", use_column_width=True)
            
            if new_logs:
                process_pending_fines()  # --- NEW: send fine emails for new violations ---
                with log_placeholder.container():
                    st.write("New Violation Detected:")
                    for log in new_logs:
                        st.json(log)
            else:
                st.info("Image processed. No new valid violations found (or duplicate).")

# --- 2. VIDEO UPLOAD LOGIC ---
elif source_option == "Upload Video":
    uploaded_file = st.sidebar.file_uploader("Choose a video file", type=["mp4", "avi", "mov"])
    if uploaded_file is not None:
        tfile = tempfile.NamedTemporaryFile(delete=False)
        tfile.write(uploaded_file.read())
        video_path = tfile.name
    else:
        st.info("Please upload a video file to begin processing.")

# --- 3. LIVE CAMERA LOGIC ---
elif source_option == "Live Camera":
    camera_id = st.sidebar.number_input("Enter Camera ID", value=0, min_value=0)
    video_path = camera_id

# --- Main Video Processing Loop ---
if video_path is not None:
    cap = cv2.VideoCapture(video_path)
    stop_button_pressed = st.sidebar.button("Stop Processing")

    if cap.isOpened():
        st.sidebar.success("Video source connected successfully.")
        
        while cap.isOpened() and not stop_button_pressed:
            success, frame = cap.read()
            if not success:
                st.warning("Video stream ended.")
                break

            # Process the frame
            annotated_frame, new_logs = process_frame(frame, yolo_model, ocr_model, st.session_state.tracker)

            # Display the annotated frame 
            stframe.image(annotated_frame, channels="BGR", use_column_width=True)
            
            # Update live logs
            if new_logs:
                process_pending_fines()  # --- NEW: send fine emails for new violations ---
                with log_placeholder.container():
                    st.write("New Violation Detected:")
                    for log in new_logs:
                        st.json(log)
            
            if stop_button_pressed:
                break
        
        cap.release()
        cv2.destroyAllWindows()
        st.sidebar.info("Processing stopped.")
    else:
        st.sidebar.error("Failed to open video source. Please check the path or camera ID.")
#python -m streamlit run main_app.py
#.\venv\Scripts\activate
#streamlit run main_app.py