# 📊 PCCOE Attendance Tracker

<div align="center">
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit Badge">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python Badge">
  <img src="https://img.shields.io/badge/Selenium-43B02A?style=for-the-badge&logo=selenium&logoColor=white" alt="Selenium Badge">
</div>

A simple, secure, and visually appealing web application built with **Streamlit** and **Selenium** to fetch, analyze, and visualize your PCCOE ERP attendance data in real-time.

## ✨ Features

* **Real-time Data Fetching:** Uses **Selenium** to securely log into the PCCOE ERP portal (`learner.pceterp.in`) and extract your latest attendance.
* **Overall Summary:** Displays your current overall attendance percentage and total classes attended.
* **Bunk/To-Attend Calculator:** Clearly indicates the number of lectures you can **afford to miss** (if $\ge 75\%$) or the minimum you **must attend** (if $< 75\%$) to maintain compliance.
* **Detailed Breakdown:** Presents a subject-wise breakdown in a sortable table, complete with a clear **Risk** indicator.
* **Visualization:** Generates an informative bar chart using **Matplotlib** for a quick visual comparison of subject percentages.

---

## 🚀 Setup & Installation

To run this application, you'll need **Python 3.x** installed on your system.

### 1. Clone the Repository

First, clone this project to your local machine:

```bash
git clone https://github.com/atharv2196/attendancetrack.git
cd pccoe-attendance-tracker

2. Set Up a Virtual Environment (Recommended)
Create and activate a virtual environment to isolate the project dependencies:

Bash

# Create the environment
python -m venv venv

# Activate on Windows
.\venv\Scripts\activate

# Activate on macOS/Linux
source venv/bin/activate
3. Install Dependencies
Install all required packages listed in the requirements.txt file:

Bash

pip install -r requirements.txt
🏃 How to Run
Once setup is complete, you can start the web application using Streamlit:

Bash

streamlit run app.py


The app will automatically open in your default web browser (usually at http://localhost:8501).

🔒 Usage
Find the ERP Login section in the sidebar.

Enter your PCCOE ERP Username (PRN) and Password.

Click the "Fetch Attendance" button.

The application will use a headless browser (which you won't see) to log in and scrape the data, then display your results!

⚠️ Notes on Scraping
This tool uses Selenium for web scraping, which interacts with the ERP website's code.

The script uses a headless browser and webdriver-manager, so you will not see a Chrome window pop up, and no manual driver installation is needed.

If the PCCOE ERP website's design (HTML/CSS structure) changes, the scraping logic may need to be updated.