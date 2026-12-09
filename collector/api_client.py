
import json
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

APP_ID = os.getenv("ADZUNA_APP_ID")
APP_KEY = os.getenv("ADZUNA_APP_KEY")

if not APP_ID or not APP_KEY:
    raise SystemExit(
        "Missing Adzuna API credentials."
    )

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = RAW_DIR / "jobs_raw.json"

COUNTRY = "in"

SEARCH_TERMS = [
    "Data Scientist",
    "Machine Learning Engineer",
    "Data Analyst",
    "Data Engineer",
    "AI Engineer",
    "GenAI Engineer",
    "LLM Engineer",
    "NLP Engineer",
    "MLOps Engineer",
    "Business Analyst",
]

PAGES_PER_ROLE = 5
RESULTS_PER_PAGE = 50

all_jobs = []

with requests.Session() as session:

    for search_term in SEARCH_TERMS:

        print(f"\n===== {search_term} =====")

        for page in range(1, PAGES_PER_ROLE + 1):

            url = (
                "https://api.adzuna.com/v1/api/jobs/"
                f"{COUNTRY}/search/{page}"
            )

            params = {
                "app_id": APP_ID,
                "app_key": APP_KEY,
                "results_per_page": RESULTS_PER_PAGE,
                "what": search_term,
                "sort_by": "date",
                "content-type": "application/json",
            }

            print(f"Downloading page {page}...")

            try:
                response = session.get(
                    url,
                    params=params,
                    timeout=60,
                )

            except requests.RequestException:
                raise SystemExit(
                    f"Network error: {search_term}, page {page}"
                ) from None

            if response.status_code != 200:
                raise SystemExit(
                    f"API request failed: HTTP "
                    f"{response.status_code} "
                    f"for {search_term}, page {page}"
                )

            try:
                data = response.json()
            except ValueError:
                raise SystemExit(
                    "Invalid JSON response from Adzuna."
                ) from None

            jobs = data.get("results")

            if not isinstance(jobs, list):
                raise SystemExit(
                    "Unexpected API response structure."
                )

            print(f"Found {len(jobs)} jobs.")

            if not jobs:
                break

            for job in jobs:

                if not job.get("id"):
                    continue

                job["search_term"] = search_term

                all_jobs.append(job)

            time.sleep(1)


# Remove duplicate job postings

unique_jobs = {}

for job in all_jobs:

    unique_jobs[job["id"]] = job

final_data = {
    "results": list(unique_jobs.values())
}

if not final_data["results"]:
    raise SystemExit(
        "No jobs collected. Existing dataset will not be replaced."
    )


# Save only after successful collection

temp_file = OUTPUT_FILE.with_suffix(".tmp")

with open(temp_file, "w", encoding="utf-8") as file:

    json.dump(
        final_data,
        file,
        indent=4,
        ensure_ascii=False,
    )

temp_file.replace(OUTPUT_FILE)

print("\nDownload completed successfully!")

print(
    f"Total unique jobs collected: "
    f"{len(final_data['results'])}"
)
