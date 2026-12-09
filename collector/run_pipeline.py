
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

scripts = [
    "collector/api_client.py",
    "collector/cleaner.py",
    "collector/skill_extractor.py",
    "collector/skill_summary.py",
    "collector/city_summary.py",
    "collector/company_summary.py",
]

print("=" * 60)
print("TALENT INTELLIGENCE HUB")
print("Automated Job Market Data Pipeline")
print("=" * 60)

for script in scripts:

    print(f"\nRunning {script} ...", flush=True)

    subprocess.run(
        [sys.executable, str(BASE_DIR / script)],
        cwd=BASE_DIR,
        check=True,
    )

print("\nPipeline completed successfully!")
