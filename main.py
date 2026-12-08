
from pathlib import Path
from time import sleep
from datetime import datetime
import re

from openpyxl import Workbook, load_workbook

from src.pdf_extractor import extract_pdf_text
from src.ai_extractor import extract_research_information


# 1. Folder configuration
PAPER_FOLDER = Path("papers")
OUTPUT_FOLDER = Path("output")
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

EXCEL_PATH = OUTPUT_FOLDER / "research_papers_master.xlsx"


# 2. Retry configuration
MAX_RETRIES = 5
DELAY_BETWEEN_PAPERS = 5


# 3. Excel columns
COLUMNS = [
    "Title",
    "Publication year",
    "Authors",
    "DOI / Source URL",
    "Application domain",
    "Research subdomain",
    "Abstract",
    "Keywords",
    "Research problem",
    "Methodology",
    "Dataset used",
    "Limitations",
    "Future work",
    "Country / Study location",
    "License",
]


# 4. Create or load workbook
if EXCEL_PATH.exists():

    workbook = load_workbook(EXCEL_PATH)
    worksheet = workbook["Research Papers"]

    print("Existing Excel workbook loaded.")

else:

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Research Papers"

    worksheet.append(COLUMNS)

    workbook.save(EXCEL_PATH)

    print("New Excel workbook created.")


# 5. Create a hidden tracking sheet
if "Processing State" in workbook.sheetnames:

    tracking_sheet = workbook["Processing State"]

else:

    tracking_sheet = workbook.create_sheet("Processing State")

    tracking_sheet.append([
        "PDF Path",
        "Status",
        "Last Updated",
        "Error"
    ])

tracking_sheet.sheet_state = "hidden"


# 6. Load already processed PDF paths
processed_papers = {}

for row in tracking_sheet.iter_rows(min_row=2, values_only=True):

    pdf_path, status, _, _ = row

    if pdf_path:
        processed_papers[pdf_path] = status


# 7. Retry helper functions

def get_retry_delay(error, attempt):

    error_message = str(error).lower()

    # 429: Use Google's suggested retry delay
    if "429" in error_message or "resource_exhausted" in error_message:

        patterns = [
            r"retry in ([\d.]+)\s*s",
            r'"retrydelay":\s*"([\d.]+)s"'
        ]

        for pattern in patterns:

            match = re.search(pattern, error_message)

            if match:
                return float(match.group(1)) + 5

        # Fallback if retry delay is unavailable
        return 60

    # 503 and connection errors: Exponential backoff
    return min(15 * (2 ** (attempt - 1)), 90)


def is_retryable_error(error):

    error_message = str(error).lower()

    retryable_errors = [
        "429",
        "resource_exhausted",
        "503",
        "unavailable",
        "500",
        "502",
        "504",
        "server disconnected",
        "connection reset",
        "connection error",
        "timed out",
        "timeout",
    ]

    return any(
        message in error_message
        for message in retryable_errors
    )


# 8. Update tracking information
def update_tracking(pdf_path, status, error=""):

    current_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    for row_number in range(2, tracking_sheet.max_row + 1):

        if tracking_sheet.cell(row_number, 1).value == pdf_path:

            tracking_sheet.cell(row_number, 2).value = status
            tracking_sheet.cell(row_number, 3).value = current_time
            tracking_sheet.cell(row_number, 4).value = error

            workbook.save(EXCEL_PATH)

            return

    tracking_sheet.append([
        pdf_path,
        status,
        current_time,
        error
    ])

    workbook.save(EXCEL_PATH)


# 9. Find all PDF files
pdf_files = sorted(PAPER_FOLDER.rglob("*.pdf"))

print(f"\nTotal PDF files found: {len(pdf_files)}")


# 10. Process research papers
for index, pdf_path in enumerate(pdf_files, start=1):

    relative_path = str(pdf_path.relative_to(PAPER_FOLDER))

    print(f"\n[{index}/{len(pdf_files)}] {relative_path}")

    # Skip papers already completed or confirmed empty
    previous_status = processed_papers.get(relative_path)

    if previous_status in ["SUCCESS", "SKIPPED_EMPTY"]:

        print(f"Already processed: {previous_status}")

        continue

    try:

        # Extract PDF text
        paper_text = extract_pdf_text(pdf_path)

        if not paper_text or not paper_text.strip():

            print("SKIPPED: No text extracted.")

            update_tracking(
                relative_path,
                "SKIPPED_EMPTY"
            )

            processed_papers[relative_path] = "SKIPPED_EMPTY"

            continue

        print(f"Extracted characters: {len(paper_text)}")

        # Gemini extraction with improved retry
        paper = None

        for attempt in range(1, MAX_RETRIES + 1):

            try:

                print(
                    f"Gemini request attempt "
                    f"{attempt}/{MAX_RETRIES}..."
                )

                paper = extract_research_information(paper_text)

                print("Gemini extraction successful.")

                break

            except Exception as error:

                print(f"API error: {error}")

                # Do not retry permanent errors
                if not is_retryable_error(error):

                    print("Non-retryable error detected.")

                    raise

                # Stop after maximum attempts
                if attempt == MAX_RETRIES:

                    print("Maximum retry attempts reached.")

                    raise

                wait_time = get_retry_delay(error, attempt)

                print(
                    f"Retryable error detected. "
                    f"Waiting {wait_time:.1f} seconds..."
                )

                sleep(wait_time)

        if paper is None:

            raise RuntimeError(
                "Gemini extraction failed after retry attempts."
            )

        # Convert Pydantic result into dictionary
        paper_data = paper.model_dump()

        # Match data with the 15 Excel columns
        row = [
            paper_data.get("title"),
            paper_data.get("publication_year"),
            paper_data.get("authors"),
            paper_data.get("doi_source_url"),
            paper_data.get("application_domain"),
            paper_data.get("research_subdomain"),
            paper_data.get("abstract"),
            paper_data.get("keywords"),
            paper_data.get("research_problem"),
            paper_data.get("methodology"),
            paper_data.get("dataset_used"),
            paper_data.get("limitations"),
            paper_data.get("future_work"),
            paper_data.get("country_study_location"),
            paper_data.get("license"),
        ]

        # Save extracted information
        worksheet.append([
            value if value is not None else ""
            for value in row
        ])

        # Save result and tracking status
        update_tracking(relative_path, "SUCCESS")

        processed_papers[relative_path] = "SUCCESS"

        print("SUCCESS: Saved to Excel.")

        # Wait before processing next paper
        sleep(DELAY_BETWEEN_PAPERS)

    except Exception as error:

        print(f"FAILED: {relative_path}")

        print(f"Reason: {error}")

        update_tracking(
            relative_path,
            "FAILED",
            str(error)
        )

        processed_papers[relative_path] = "FAILED"


# 11. Final summary
workbook.save(EXCEL_PATH)

success_count = sum(
    1 for status in processed_papers.values()
    if status == "SUCCESS"
)

failed_count = sum(
    1 for status in processed_papers.values()
    if status == "FAILED"
)

skipped_count = sum(
    1 for status in processed_papers.values()
    if status == "SKIPPED_EMPTY"
)


print("\n========== PROCESSING SUMMARY ==========")

print(f"Total PDFs found: {len(pdf_files)}")

print(f"Successful: {success_count}")

print(f"Failed: {failed_count}")

print(f"Skipped empty: {skipped_count}")

print(f"Excel file: {EXCEL_PATH}")

print("========================================")
