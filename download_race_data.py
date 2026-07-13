"""
EnduroMetrics — Al Kamel Race Data Downloader
Downloads ALL race files from the 6H São Paulo 2026 organized by hour/session.
"""
import os
import time
import requests
from urllib.parse import unquote

BASE_URL = "https://fiawec.alkamelsystems.com/Results/15_2026/04_SAO%20PAULO/666_FIA%20WEC"
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

# ============================================================
# FILE MAP — All files organized by session/hour
# ============================================================

FILES = {
    # --- EVENT INFO ---
    "00_event_info": [
        ("Circuit Map.pdf", "/00_Event%20Info/Circuit%20Map.pdf", True),
        ("Provisional Entry List v1.pdf", "/00_Event%20Info/Provisional%20Entry%20List%20v1.pdf", True),
        ("Timetable v3.pdf", "/00_Event%20Info/Timetable%20v3.pdf", True),
    ],

    # --- RACE HOUR 1 ---
    "race/01_hour_1": [
        ("03_Classification_Race_Hour_1.PDF", "/202607121130_Race/01_Hour%201/03_Classification_Race_Hour%201.PDF", True),
        ("03_Classification_Race_Hour_1.CSV", "/202607121130_Race/01_Hour%201/03_Classification_Race_Hour%201.CSV", False),
        ("05_ClassificationByCategory_Race_Hour_1.PDF", "/202607121130_Race/01_Hour%201/05_ClassificationByCategory_Race_Hour%201.PDF", True),
    ],

    # --- RACE HOUR 2 ---
    "race/02_hour_2": [
        ("03_Classification_Race_Hour_2.PDF", "/202607121130_Race/02_Hour%202/03_Classification_Race_Hour%202.PDF", True),
        ("03_Classification_Race_Hour_2.CSV", "/202607121130_Race/02_Hour%202/03_Classification_Race_Hour%202.CSV", False),
        ("05_ClassificationByCategory_Race_Hour_2.PDF", "/202607121130_Race/02_Hour%202/05_ClassificationByCategory_Race_Hour%202.PDF", True),
    ],

    # --- RACE HOUR 3 ---
    "race/03_hour_3": [
        ("03_Classification_Race_Hour_3.PDF", "/202607121130_Race/03_Hour%203/03_Classification_Race_Hour%203.PDF", True),
        ("03_Classification_Race_Hour_3.CSV", "/202607121130_Race/03_Hour%203/03_Classification_Race_Hour%203.CSV", False),
        ("05_ClassificationByCategory_Race_Hour_3.PDF", "/202607121130_Race/03_Hour%203/05_ClassificationByCategory_Race_Hour%203.PDF", True),
    ],

    # --- RACE HOUR 4 ---
    "race/04_hour_4": [
        ("03_Classification_Race_Hour_4.PDF", "/202607121130_Race/04_Hour%204/03_Classification_Race_Hour%204.PDF", True),
        ("03_Classification_Race_Hour_4.CSV", "/202607121130_Race/04_Hour%204/03_Classification_Race_Hour%204.CSV", False),
        ("05_ClassificationByCategory_Race_Hour_4.PDF", "/202607121130_Race/04_Hour%204/05_ClassificationByCategory_Race_Hour%204.PDF", True),
    ],

    # --- RACE HOUR 5 ---
    "race/05_hour_5": [
        ("03_Classification_Race_Hour_5.PDF", "/202607121130_Race/05_Hour%205/03_Classification_Race_Hour%205.PDF", True),
        ("03_Classification_Race_Hour_5.CSV", "/202607121130_Race/05_Hour%205/03_Classification_Race_Hour%205.CSV", False),
        ("05_ClassificationByCategory_Race_Hour_5.PDF", "/202607121130_Race/05_Hour%205/05_ClassificationByCategory_Race_Hour%205.PDF", True),
    ],

    # --- RACE HOUR 6 (FINAL — ALL FILES) ---
    "race/06_hour_6": [
        # Starting Grid
        ("01_Grid_Race_Final.PDF", "/202607121130_Race/01_Grid_Race%20Final.PDF", True),
        # Classification
        ("03_Classification_Race_Hour_6_Final.PDF", "/202607121130_Race/06_Hour%206/03_Classification_Race_Hour%206%20Final.PDF", True),
        ("03_Classification_Race_Hour_6.CSV", "/202607121130_Race/06_Hour%206/03_Classification_Race_Hour%206.CSV", False),
        # Classification by Category
        ("05_ClassificationByCategory_Race_Hour_6_Final.PDF", "/202607121130_Race/06_Hour%206/05_ClassificationByCategory_Race_Hour%206%20Final.PDF", True),
        # Fastest Lap
        ("07_FastestLapAfter_Race_Hour_6.PDF", "/202607121130_Race/06_Hour%206/07_FastestLapAfter_Race_Hour%206.PDF", True),
        ("07_FastestLapByDriverAfterByCategory_Race_Hour_6.PDF", "/202607121130_Race/06_Hour%206/07_FastestLapByDriverAfterByCategory_Race_Hour%206.PDF", True),
        ("07_FastestLapByDriver_Race_Hour_6.PDF", "/202607121130_Race/06_Hour%206/07_FastestLapByDriver_Race_Hour%206.PDF", True),
        # Lap Chart
        ("12_LapChart_Race_Hour_6.PDF", "/202607121130_Race/06_Hour%206/12_LapChart_Race_Hour%206.PDF", True),
        # Best Sectors
        ("13_BestSectors_Race_Hour_6.PDF", "/202607121130_Race/06_Hour%206/13_BestSectors_Race_Hour%206.PDF", True),
        # Best Top Speed
        ("14_BestTopSpeed_Race_Hour_6.PDF", "/202607121130_Race/06_Hour%206/14_BestTopSpeed_Race_Hour%206.PDF", True),
        # Event Maximum Speed
        ("15_EventMaximumSpeed_Race_Hour_6.PDF", "/202607121130_Race/06_Hour%206/15_EventMaxiumSpeed_Race_Hour%206.PDF", True),
        # Leader Sequence
        ("15_LeaderSequence_Race_Hour_6.PDF", "/202607121130_Race/06_Hour%206/15_LeaderSequence_Race_Hour%206.PDF", True),
        # Distance and Speed Average
        ("16_DistanceSpeedAverage_Race_Hour_6.PDF", "/202607121130_Race/06_Hour%206/16_DistanceSpeedAverage_Race_Hour%206.PDF", True),
        # Fastest Lap Sequence
        ("17_FastestLapSequence_Race_Hour_6.PDF", "/202607121130_Race/06_Hour%206/17_FastestLapSequence_Race_Hour%206.PDF", True),
        # Analysis By Lap
        ("19_AnalysisByLap_Race_Hour_6.PDF", "/202607121130_Race/06_Hour%206/19_AnalysisByLap_Race_Hour%206.PDF", True),
        # Pit Stop Analysis
        ("20_PitStops_Race_Hour_6.PDF", "/202607121130_Race/06_Hour%206/20_PitStops_Race_Hour%206.PDF", True),
        # Full Analysis (CSV + PDF)
        ("23_Analysis_Race_Hour_6.PDF", "/202607121130_Race/06_Hour%206/23_Analysis_Race_Hour%206.PDF", True),
        ("23_Analysis_Race_Hour_6.CSV", "/202607121130_Race/06_Hour%206/23_Analysis_Race_Hour%206.CSV", False),
        # Weather
        ("26_Weather_Race_Hour_6.PDF", "/202607121130_Race/06_Hour%206/26_Weather_Race_Hour%206.PDF", True),
        ("26_Weather_Race_Hour_6.CSV", "/202607121130_Race/06_Hour%206/26_Weather_Race_Hour%206.CSV", False),
        # Track Limits
        ("99_TrackLimits_Race_Hour_6.PDF", "/202607121130_Race/06_Hour%206/99_TrackLimits_Race_Hour%206.PDF", True),
        ("99_TrackLimits_Race_Hour_6.CSV", "/202607121130_Race/06_Hour%206/99_TrackLimits_Race_Hour%206.CSV", False),
    ],

    # --- CHAMPIONSHIP STANDINGS ---
    "championship": [
        ("01_Hypercar_Drivers_Championship.pdf", "/Final%20Championship%20Points/01_2026_Hypercar_World_Endurance_Drivers_Championship_After_SaoPaulo.pdf", True),
        ("02_Hypercar_Manufacturers_Championship.pdf", "/Final%20Championship%20Points/02_2026_Hypercar_World_Endurance_Manufacturers_Championship_After_SaoPaulo.pdf", True),
        ("04_LMGT3_Drivers_Trophy.pdf", "/Final%20Championship%20Points/04_2026_FIA_Endurance_Trophy_for_LMGT3_Drivers_After_SaoPaulo.pdf", True),
        ("05_LMGT3_Teams_Trophy.pdf", "/Final%20Championship%20Points/05_2026_FIA_Endurance_Trophy_for_LMGT3_Teams_After_SaoPaulo.pdf", True),
    ],
}


def download_file(url, filepath, is_binary=True):
    """Download a single file with retry logic."""
    for attempt in range(3):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=30)
            resp.raise_for_status()

            mode = "wb" if is_binary else "w"
            encoding = None if is_binary else "utf-8"

            with open(filepath, mode, encoding=encoding) as f:
                if is_binary:
                    f.write(resp.content)
                else:
                    f.write(resp.text)

            size_kb = os.path.getsize(filepath) / 1024
            print(f"  ✅ {os.path.basename(filepath)} ({size_kb:.1f} KB)")
            return True

        except requests.exceptions.RequestException as e:
            if attempt < 2:
                print(f"  ⚠️  Retry {attempt + 1}/3 for {os.path.basename(filepath)}: {e}")
                time.sleep(2)
            else:
                print(f"  ❌ FAILED: {os.path.basename(filepath)} — {e}")
                return False


def main():
    print("=" * 60)
    print("EnduroMetrics — Al Kamel Race Data Downloader")
    print("6 Hours of São Paulo 2026")
    print("=" * 60)

    total_files = sum(len(files) for files in FILES.values())
    downloaded = 0
    failed = 0

    for folder, files in FILES.items():
        folder_path = os.path.join(DATA_DIR, folder)
        os.makedirs(folder_path, exist_ok=True)

        print(f"\n📁 {folder}/ ({len(files)} files)")
        print("-" * 40)

        for filename, url_path, is_binary in files:
            filepath = os.path.join(folder_path, filename)
            url = BASE_URL + url_path

            if os.path.exists(filepath):
                print(f"  ⏭️  {filename} (already exists)")
                downloaded += 1
                continue

            success = download_file(url, filepath, is_binary)
            if success:
                downloaded += 1
            else:
                failed += 1

            # Rate limiting — be respectful to the server
            time.sleep(0.5)

    print("\n" + "=" * 60)
    print(f"✅ Downloaded: {downloaded}/{total_files}")
    if failed:
        print(f"❌ Failed: {failed}")
    print(f"📂 Data saved to: {DATA_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
