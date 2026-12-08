
import pymupdf
from pathlib import Path

# Search for the PDF inside the papers folder
paper_folder = Path("papers")

pdf_files = list(
    paper_folder.rglob(
        "005_The_business_actor_and_business_management.pdf"
    )
)

if not pdf_files:
    print("PDF file not found!")
    print("Check your papers folder and filename.")

else:
    pdf_path = pdf_files[0]

    print("Found PDF:", pdf_path)

    doc = pymupdf.open(pdf_path)

    print("Pages:", len(doc))
    print("Encrypted:", doc.is_encrypted)
    print("Password required:", doc.needs_pass)

    for page_number, page in enumerate(doc, start=1):

        text = page.get_text("text")

        print(f"\nPage {page_number}")
        print("Text characters:", len(text))
        print("Images found:", len(page.get_images(full=True)))

    doc.close()
