"""
EnduroMetrics — PDF Text Extractor
Extracts text from all race PDFs and saves as .txt files alongside them.
"""
import os
import pdfplumber

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

# Priority PDFs to extract (most important for the project)
PRIORITY_PDFS = [
    "20_PitStops_Race_Hour_6.PDF",
    "12_LapChart_Race_Hour_6.PDF",
    "15_LeaderSequence_Race_Hour_6.PDF",
    "19_AnalysisByLap_Race_Hour_6.PDF",
    "16_DistanceSpeedAverage_Race_Hour_6.PDF",
    "07_FastestLapAfter_Race_Hour_6.PDF",
    "13_BestSectors_Race_Hour_6.PDF",
    "14_BestTopSpeed_Race_Hour_6.PDF",
    "15_EventMaximumSpeed_Race_Hour_6.PDF",
    "17_FastestLapSequence_Race_Hour_6.PDF",
    "26_Weather_Race_Hour_6.PDF",
    "01_Grid_Race_Final.PDF",
]


def extract_pdf_to_txt(pdf_path):
    """Extract all text from a PDF file, including table data."""
    txt_path = pdf_path.rsplit(".", 1)[0] + ".txt"

    if os.path.exists(txt_path):
        return txt_path, "skipped"

    try:
        all_text = []
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                all_text.append(f"--- PAGE {i + 1} ---")

                # Try extracting tables first (structured data)
                tables = page.extract_tables()
                if tables:
                    for table in tables:
                        for row in table:
                            cleaned = [str(cell).strip() if cell else "" for cell in row]
                            all_text.append(" | ".join(cleaned))
                        all_text.append("")
                else:
                    # Fallback to raw text extraction
                    text = page.extract_text()
                    if text:
                        all_text.append(text)

        with open(txt_path, "w", encoding="utf-8") as f:
            f.write("\n".join(all_text))

        return txt_path, "ok"

    except Exception as e:
        return pdf_path, f"error: {e}"


def main():
    print("=" * 60)
    print("EnduroMetrics - PDF Text Extractor")
    print("=" * 60)

    extracted = 0
    skipped = 0
    errors = 0

    for root, dirs, files in os.walk(DATA_DIR):
        for filename in sorted(files):
            if not filename.upper().endswith(".PDF"):
                continue

            pdf_path = os.path.join(root, filename)
            rel_path = os.path.relpath(pdf_path, DATA_DIR)

            result_path, status = extract_pdf_to_txt(pdf_path)

            if status == "ok":
                size_kb = os.path.getsize(result_path) / 1024
                priority = " <<<" if filename in PRIORITY_PDFS else ""
                print(f"  [OK] {rel_path} -> .txt ({size_kb:.1f} KB){priority}")
                extracted += 1
            elif status == "skipped":
                skipped += 1
            else:
                print(f"  [ERR] {rel_path}: {status}")
                errors += 1

    print(f"\nExtracted: {extracted} | Skipped: {skipped} | Errors: {errors}")


if __name__ == "__main__":
    main()
