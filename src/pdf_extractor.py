
import pymupdf


def extract_pdf_text(pdf_path):

    try:
        document = pymupdf.open(pdf_path)

        # Skip empty PDFs
        if len(document) == 0:
            print(f"SKIPPED - Empty PDF: {pdf_path}")
            document.close()
            return ""

        extracted_text = []

        for page_number, page in enumerate(document, start=1):

            page_text = page.get_text("text")

            if page_text.strip():
                extracted_text.append(
                    f"\n--- Page {page_number} ---\n"
                    + page_text
                )

        document.close()

        return "\n".join(extracted_text)

    except Exception as error:

        print(f"ERROR reading {pdf_path}: {error}")
        return ""
