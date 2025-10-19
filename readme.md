🏛️eCourts Cause‑List Downloader
A Python project that downloads daily cause‑list PDFs (court schedules) directly from Indian District Court websites.
The tool has both a CLI script and a Streamlit web UI.

Project Overview
The system fetches cause‑lists based on court details (State → District → Court Complex → Date).
It then:

Finds all judge‑wise PDF links
Downloads each as a file
Creates a summary.json containing metadata for the run
You can run it:

Via Command Line (CLI) → python scraper.py
Through a web browser (UI) → streamlit run ui.py
Both methods store outputs in a structured downloads/<date>/ folder.

Setup Instructions

Install Python
Ensure you have Python 3.10 or later installed and added to PATH.

Check by:

bash
python --version
Download or Clone the Repository
Option A: Clone directly from GitHub

bash
git clone https://github.com/<your‑username>/ecourts_scraper.git
cd ecourts_scraper
Option B: Download ZIP → Extract → open the folder in Command Prompt.

Install Dependencies
bash
pip install ‑r requirements.txt
(This installs requests, beautifulsoup4, streamlit, and supporting libraries.)

Usage Guide
Option 1 – Run with Streamlit (UI Version)
Launch the interactive web dashboard:

bash
streamlit run ui.py
Then:

1. Wait for browser to open at http://localhost:8501
2. Select
•  State    – (e.g. Delhi)
•  District – (New Delhi)
•  Court Complex – (Saket Courts Complex)
•  Date    – (Today or any available date)
3. Click “Download Cause List PDFs”

The app fetches and downloads available cause‑list PDFs.
Progress and results appear directly on the page.

Output files are created in:

text
downloads/<selected‑date>/
   
    └── summary.json

Example summary.json:

json
{
  "state": "Delhi",
  "district": "New Delhi",
  "court_complex": "Saket Courts Complex",
  "date": "2025‑10‑20",
  "downloaded_files": ["JudgeA.pdf", "JudgeB.pdf"]
}

Option 2 – Run from CLI (Command Line)
If you prefer terminal mode without UI:

bash
python scraper.py
The script:
1. Fetches all PDF links from the Delhi District Courts site
2. Downloads each file
3. Creates summary.json inside downloads/<today‑date>/

Project Structure

text
ecourts_scraper/
├── scraper.py          # CLI version – direct Python script
├── ui.py               # Streamlit UI version
├── requirements.txt    # Dependencies list
├── README.md           # Documentation
└── downloads/
    └── <date>/         # Auto‑generated output folders
        ├── *.pdf
        └── summary.json
Error Handling & Fallbacks
If the official eCourts API responds with HTTP 400 (Bad Request) the tool uses predefined fallback data (Delhi court defaults).
Network or permission errors are caught gracefully and displayed in the console / UI.

Testing Data Download (Basic Check)
To verify the downloader works:

bash
python scraper.py
Then open:

text
C:\Users\<YourName>\Documents\ecourts_scraper\downloads\<today‑date>\
and check for the PDF and summary file.

Open a PDF:

bash
start JudgeA.pdf
or view summary:

bash
type summary.json
