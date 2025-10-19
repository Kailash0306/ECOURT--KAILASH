import requests
from bs4 import BeautifulSoup
from pathlib import Path
import datetime
import json


def fetch_pdf_links(url: str):
    """Fetch all PDF links from the given court cause list page."""
    print(f"[INFO] Fetching PDF links from: {url}")
    response = requests.get(url)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    # All <a> tags that end with .pdf
    links = [a["href"] for a in soup.select('a[href$=".pdf"]')]

    # Make relative URLs absolute
    pdf_links = []
    for link in links:
        if not link.startswith("http"):
            base = "https://newdelhi.dcourts.gov.in"
            link = base + link
        pdf_links.append(link)

    print(f"[INFO] Found {len(pdf_links)} PDF links")
    return pdf_links


def download_pdfs(links, save_dir="downloads"):
    """Download each PDF link into a subfolder"""
    Path(save_dir).mkdir(parents=True, exist_ok=True)

    for link in links:
        file_name = link.split("/")[-1].split("?")[0]
        dest = Path(save_dir) / file_name
        try:
            print(f"[INFO] Downloading {file_name} ...")
            pdf = requests.get(link, timeout=25)
            pdf.raise_for_status()
            dest.write_bytes(pdf.content)
            print(f"[SUCCESS] Saved: {dest}")
        except Exception as e:
            print(f"[ERROR] Failed to download {file_name}: {e}")


if __name__ == "__main__":
    print("=== eCourts Cause‑List Downloader ===\n")

    # Date selection
    date_input = input("Enter date (YYYY‑MM‑DD) or press ENTER for today: ").strip()
    if not date_input:
        date_input = datetime.date.today().strftime("%Y‑%m‑%d")

    # URL selection
    default_url = "https://newdelhi.dcourts.gov.in/cause-list-%e2%81%84-daily-board/"
    url = input(f"Enter cause‑list page URL (Press ENTER for default Delhi site): ").strip()
    if not url:
        url = default_url

    print(f"\n[INFO] Using URL: {url}")
    print(f"[INFO] Date: {date_input}\n")

    # Fetch and download
    pdf_links = fetch_pdf_links(url)
    target_folder = Path("downloads") / date_input
    download_pdfs(pdf_links, target_folder)

    # Save summary JSON
    summary = {
        "date": date_input,
        "source_url": url,
        "downloaded_files": [link.split("/")[-1] for link in pdf_links],
    }
    summary_file = target_folder / "summary.json"
    summary_file.parent.mkdir(parents=True, exist_ok=True)
    summary_file.write_text(json.dumps(summary, indent=4), encoding="utf-8")
    print(f"\n[INFO] Summary written to: {summary_file}")
    print("[DONE] All files downloaded successfully.")