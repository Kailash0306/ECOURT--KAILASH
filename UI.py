import streamlit as st
import requests
from bs4 import BeautifulSoup
from pathlib import Path
import datetime
import json

# ---------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------
BASE_URL = "https://services.ecourts.gov.in/ecourtindia_v6"

# ---------------------------------------------------------------------
# HELPER FUNCTIONS
# ---------------------------------------------------------------------

def get_states():
    """Fetch list of states dynamically from eCourts portal.
    If it fails, fall back to a static list of major states.
    """
    try:
        res = requests.get(f"{BASE_URL}/?p=court_complex", timeout=10)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
        options = soup.select("#sbx_state option")
        states = {o.text.strip(): o["value"] for o in options if o["value"]}
        if not states:
            st.warning("Could not fetch states dynamically. Using fallback list.")
            states = {
                "Delhi": "7",
                "Maharashtra": "13",
                "Uttar Pradesh": "26",
                "Tamil Nadu": "31",
                "Karnataka": "29",
            }
        return states
    except Exception as e:
        st.error(f" Failed to fetch states: {e}")
        return {
            "Delhi": "7",
            "Maharashtra": "13",
            "Uttar Pradesh": "26",
            "Tamil Nadu": "31",
            "Karnataka": "29",
        }

def get_districts(state_code):
    """Fetch list of districts for the selected state."""
    try:
        url = f"{BASE_URL}/core.php"
        payload = {"action": "get_district_list", "state_code": state_code}
        res = requests.post(url, data=payload, timeout=10)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
        districts = {op.text.strip(): op["value"] for op in soup.select("option") if op["value"]}
        return districts or {"New Delhi": "1"}
    except Exception as e:
        st.error(f" Failed to fetch districts: {e}")
        return {"New Delhi": "1"}

def get_complexes(state_code, district_code):
    """Fetch list of court complexes for the selected district."""
    try:
        url = f"{BASE_URL}/core.php"
        payload = {
            "action": "get_court_complex_list",
            "state_code": state_code,
            "dist_code": district_code,
        }
        res = requests.post(url, data=payload, timeout=10)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
        complexes = {op.text.strip(): op["value"] for op in soup.select("option") if op["value"]}
        return complexes or {"Saket Courts Complex": "1"}
    except Exception as e:
        st.error(f"Failed to fetch court complexes: {e}")
        return {"Saket Courts Complex": "1"}

def fetch_judge_links(state_code, dist_code, complex_code, date_str):
    """Use Delhi District Court cause‑list site as data source."""
    try:
        url = "https://newdelhi.dcourts.gov.in/cause-list-%e2%81%84-daily-board/"
        res = requests.get(url, timeout=15)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
        links = [a["href"] for a in soup.select('a[href$=".pdf"]')]
        full_links = [l if l.startswith("http") else "https://newdelhi.dcourts.gov.in" + l for l in links]
        return full_links
    except Exception as e:
        st.error(f"Could not fetch PDF links: {e}")
        return []
def download_pdfs(links, folder):
    """Download all PDFs to the given folder."""
    Path(folder).mkdir(parents=True, exist_ok=True)
    downloaded = []
    for link in links:
        fname = link.split("/")[-1].split("?")[0]
        path = Path(folder) / fname
        try:
            pdf = requests.get(link, timeout=25)
            pdf.raise_for_status()
            path.write_bytes(pdf.content)
            downloaded.append(fname)
        except Exception as e:
            st.error(f"Failed: {fname} → {e}")
    return downloaded

# ---------------------------------------------------------------------
# STREAMLIT UI
# ---------------------------------------------------------------------

st.set_page_config(page_title="eCourts Downloader", page_icon="⚖️", layout="centered")
st.title("eCourts Cause‑List Downloader")
st.markdown("#### Select Court Details")

# State Selection
states = get_states()
state_name = st.selectbox("State", list(states.keys()))
if not state_name:
    st.stop()

state_code = states[state_name]

#  District Selection
districts = get_districts(state_code)
district_name = st.selectbox("District", list(districts.keys()))
if not district_name:
    st.stop()

district_code = districts[district_name]

#  Court Complex Selection
complexes = get_complexes(state_code, district_code)
complex_name = st.selectbox("Court Complex", list(complexes.keys()))
if not complex_name:
    st.stop()

complex_code = complexes[complex_name]

#  Date Input
date_val = st.date_input("Select Date", datetime.date.today())
date_str = date_val.strftime("%Y-%m-%d")

# Download Button
if st.button(" Download Cause List PDFs"):
    st.info("Fetching PDF links – please wait...")
    pdf_links = fetch_judge_links(state_code, district_code, complex_code, date_str)
    if not pdf_links:
        st.warning("No PDFs found for the selected court/date.")
    else:
        folder = Path("downloads") / date_str
        downloaded_files = download_pdfs(pdf_links, folder)

        # Save summary JSON
        summary = {
            "state": state_name,
            "district": district_name,
            "court_complex": complex_name,
            "date": date_str,
            "downloaded_files": downloaded_files,
        }
        with open(folder / "summary.json", "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=4)

        st.success(f" Downloaded {len(downloaded_files)} PDFs to {folder}")
        st.json(summary)

st.markdown("---")
st.caption("Built for the eCourts Scraper Internship - © Your Name")