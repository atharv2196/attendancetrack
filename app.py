# ================================
# PCCOE Attendance Tracker - Clean Version
# ================================
# Requirements:
# pip install streamlit pandas matplotlib selenium webdriver-manager

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
import time
import re
import math

# ------------------------
# PAGE SETUP & THEME
# ------------------------
st.set_page_config(page_title="📊 PCCOE Attendance Tracker", layout="wide")

st.markdown("""
<style>
body {
    background: linear-gradient(135deg, #1a0033, #000000);
    font-family:'Segoe UI', sans-serif;
    color: #ffffff;
}
.main-header {
    font-size: 3rem;
    color: #FF80AB;
    text-align: center;
    margin-bottom: 1rem;
    font-weight: 900;
    text-transform: uppercase;
    letter-spacing: 2px;
    text-shadow: 2px 2px 6px rgba(255,0,150,0.6);
}
.sub-header {
    font-size: 1.5rem;
    color: #B388FF;
    margin-bottom: 0.5rem;
    font-weight: 600;
}
.stat-card {
    padding: 1.5rem;
    border-radius: 15px;
    background: rgba(40, 0, 60, 0.8);
    color: white;
    margin-bottom: 1rem;
    text-align: center;
    box-shadow: 0 8px 25px rgba(255,0,200,0.3);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255,255,255,0.15);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.stat-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 12px 35px rgba(255,0,200,0.4);
}
.stat-value {font-size: 2rem; font-weight: bold; color:#FF80AB;}
.stat-label {font-size: 1rem; color: #ddd;}
footer {text-align:center; margin-top:2rem; font-size:0.9rem; color:#aaa;}
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">📊 PCCOE Attendance Tracker</h1>', unsafe_allow_html=True)


# ------------------------
# HELPER FUNCTIONS
# ------------------------
def calculate_bunk(attended_hours, total_hours):
    n = 0
    while total_hours+n > 0 and (attended_hours/(total_hours+n)*100) >= 75:
        n += 1
    return n-1

def calculate_to_attend(attended_hours, total_hours):
    n = 0
    while total_hours+n > 0 and ((attended_hours+n)/(total_hours+n)*100) < 75:
        n += 1
    return n


# ------------------------
# FETCH ATTENDANCE VIA SELENIUM
# ------------------------
def fetch_attendance(username, password):
    try:
        options = webdriver.ChromeOptions()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")

        service = ChromeService(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)

        driver.get("https://learner.pceterp.in/")
        time.sleep(2)

        driver.find_element(By.XPATH,"//input[@type='text']").send_keys(username)
        driver.find_element(By.XPATH,"//input[@type='password']").send_keys(password)
        driver.find_element(By.XPATH,"//button[contains(@class,'v-btn') and contains(.,'Sign In')]").click()
        time.sleep(3)

        driver.get("https://learner.pceterp.in/attendance")
        time.sleep(3)

        try:
            student_name = driver.find_element(By.XPATH,"//span[contains(@class,'ml-3 font-weight-bold')]").text.strip()
        except:
            student_name="Unknown"

        subject_blocks = driver.find_elements(By.XPATH,"//div[contains(@class,'v-col-sm-4')]")

        attendance_records=[]
        total_attended=0
        total_lectures=0

        for block in subject_blocks:
            try:
                name = ""
                for xp in [
                    ".//div[contains(@class,'subject-name')]",
                    ".//div[contains(@class,'pb-5')]",
                    ".//div[contains(@class,'title')]",
                    ".//div[contains(@class,'subject')]",
                    ".//h4",
                    ".//h5",
                    ".//span[contains(@class,'subject')]",
                    ".//div"
                ]:
                    try:
                        candidate = block.find_element(By.XPATH, xp).text.strip()
                        if len(candidate) > 0:
                            name = candidate
                            break
                    except:
                        continue
                if name == "":
                    name = "Unknown"

                att_text = block.find_element(By.XPATH, ".//span[contains(text(),'/')]").text.strip()
                perc = block.find_element(By.XPATH, ".//div[contains(@class,'v-progress-circular__content')]").text.strip()

                try:
                    typ_el = block.find_element(By.XPATH, ".//div[contains(@class,'v-chip__content')]")
                    typ = typ_el.text.strip().split()[0]
                except:
                    typ = "Unknown"

                match = re.search(r'(\d+)\s*/\s*(\d+)', att_text)
                if match:
                    att, tot = map(int, match.groups())
                else:
                    att, tot = 0, 0

                if tot == 0:
                    continue

                total_attended += att
                total_lectures += tot

                attendance_records.append({
                    "Subject": name,
                    "Attended": att,
                    "Total": tot,
                    "Attendance": att_text,
                    "Percentage": float(perc.replace("%","")),
                    "Type": typ
                })
            except:
                continue

        driver.quit()

        if total_lectures == 0:
            st.error("No valid attendance data found.")
            return student_name, 0, [], 0, 0, 0, 0

        attendance_records.sort(key=lambda x: x["Percentage"])
        current_percentage = (total_attended / total_lectures) * 100
        lectures_to_bunk = calculate_bunk(total_attended, total_lectures) if current_percentage >= 75 else 0
        lectures_to_attend = calculate_to_attend(total_attended, total_lectures) if current_percentage < 75 else 0

        return student_name, current_percentage, attendance_records, lectures_to_bunk, lectures_to_attend, total_attended, total_lectures

    except Exception as e:
        st.error(f"Error fetching attendance: {e}")
        return None, 0, [], 0, 0, 0, 0


# ------------------------
# CHARTS
# ------------------------

def generate_bar(subjects):
    names = [s["Subject"] for s in subjects]
    percs = [s["Percentage"] for s in subjects]
    colors = ['#00E676' if p >= 75 else '#FF1744' for p in percs]
    fig, ax = plt.subplots(figsize=(7,4))
    bars = ax.bar(names, percs, color=colors)
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x()+bar.get_width()/2, h+1, f"{h:.1f}%", ha='center', fontsize=9, color="white")
    ax.axhline(y=75, color='blue', linestyle='--', label='Minimum 75%')
    ax.set_ylabel("Attendance %", color="white")
    ax.set_title("Subject-wise Attendance", color="white")
    plt.xticks(rotation=45, ha='right')
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#000000")
    return fig


# ------------------------
# SIDEBAR
# ------------------------
with st.sidebar:
    st.markdown("### ERP Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    fetch_btn = st.button("Fetch Attendance")

# ------------------------
# FETCH ATTENDANCE
# ------------------------
attendance_data = []
if fetch_btn and username and password:
    st.info("Fetching attendance...")
    student_name, current_percentage, attendance_data, lectures_to_bunk, lectures_to_attend, total_attended, total_lectures = fetch_attendance(username, password)
    if attendance_data:
        st.success(f"Attendance fetched for {student_name}")
    else:
        st.error("Failed to fetch attendance.")


# ------------------------
# SUMMARY CARDS
# ------------------------
if attendance_data:
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f'<div class="stat-card"><div class="stat-value">{current_percentage:.2f}%</div><div class="stat-label">Overall Attendance</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="stat-card"><div class="stat-value">{total_attended}/{total_lectures}</div><div class="stat-label">Classes Attended</div></div>', unsafe_allow_html=True)
    with col3:
        if current_percentage < 75:
            st.markdown(f'<div class="stat-card"><div class="stat-value">{lectures_to_attend}</div><div class="stat-label">Classes to Attend</div></div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="stat-card"><div class="stat-value">{lectures_to_bunk}</div><div class="stat-label">Classes Can Miss</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="stat-card"><div class="stat-value">{len(attendance_data)}</div><div class="stat-label">Subjects</div></div>', unsafe_allow_html=True)


# ------------------------
# TAB VIEW
# ------------------------
if attendance_data:
    tab1, tab2 = st.tabs(["📊 Details", "📉 Charts"])
    with tab1:
        df = pd.DataFrame(attendance_data)
        df['Risk'] = df['Percentage'].apply(lambda x: "⚠️ Low" if x < 75 else "✅ Safe")
        st.dataframe(df[['Subject','Attended','Total','Percentage','Risk']], use_container_width=True)

    with tab2:
       
        st.pyplot(generate_bar(attendance_data))
