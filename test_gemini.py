
from pathlib import Path

from src.pdf_extractor import extract_pdf_text
from src.ai_extractor import extract_research_information


# Select one research paper
PDF_PATH = Path("papers/business/001_Business_Management.pdf")


def main():

    print("Starting research paper extraction...")

    # 1. Extract text from PDF
    paper_text = extract_pdf_text(PDF_PATH)

    if not paper_text:
        print("No text extracted from PDF.")
        return

    print(f"PDF text extracted: {len(paper_text)} characters")

    # 2. Send extracted text to Gemini
    print("\nSending paper to Gemini...")

    result = extract_research_information(paper_text)

    # 3. Display extracted information
    print("\n========== EXTRACTION RESULT ==========\n")

    for field, value in result.model_dump().items():

        print(f"{field}:")
        print(value if value else "Not available")
        print("-" * 60)


if __name__ == "__main__":
    main()
