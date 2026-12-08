import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types

from models.paper_schema import ResearchPaper


# 1. Load API key from .env
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "Gemini API key not found. Check your .env file."
    )


# 2. Initialize Gemini client
client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


# 3. Extraction instructions
EXTRACTION_PROMPT = """
You are an academic research paper information extraction assistant.

Your task is to extract information from the supplied research paper
and populate the provided structured schema.

IMPORTANT RULES:

1. Extract information only from the supplied paper.
2. Do not invent, assume, or fabricate information.
3. Preserve the original wording for textual information wherever possible.
4. Do not write your own abstract or create unsupported summaries.
5. If information is unavailable, return null.
6. Do not confuse author affiliations with the country where a study
   was conducted.
7. Only report a country or study location when the paper explicitly
   identifies it.
8. Only report a license when it is explicitly stated in the paper
   or supplied document metadata.
9. Accept equivalent headings for methodology, research methods,
   techniques, and approaches.
10. Use the title, abstract, keywords, and paper content to identify
    the application domain and research subdomain. Do not guess.
11. Keep DOI and source URLs exactly as they appear.
12. Do not confuse a paper's limitations with its future work.

FIELD GUIDANCE:

- title: Full research paper title.
- publication_year: Publication year.
- authors: Names of all authors.
- doi_source_url: DOI or source URL.
- application_domain: Main application domain.
- research_subdomain: More specific research area.
- abstract: Original abstract text.
- keywords: Keywords listed by the paper.
- research_problem: Problem or research gap addressed.
- methodology: Research methodology, methods, techniques,
  models, or approaches used.
- dataset_used: Dataset or data sources used.
- limitations: Limitations explicitly discussed.
- future_work: Future work explicitly discussed.
- country_study_location: Country or location of the study,
  if explicitly reported.
- license: Explicitly stated license.

Return only information supported by the paper.
"""


# 4. Extract research information
def extract_research_information(paper_text: str) -> ResearchPaper:

    if not paper_text or not paper_text.strip():
        raise ValueError("Paper text is empty.")

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=[
            EXTRACTION_PROMPT,
            "RESEARCH PAPER CONTENT:\n\n" + paper_text
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ResearchPaper,
            temperature=0.1,
        ),
    )

    # 5. Validate Gemini response using Pydantic
    if response.parsed is not None:
        if isinstance(response.parsed, ResearchPaper):
            return response.parsed

        return ResearchPaper.model_validate(response.parsed)

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    return ResearchPaper.model_validate_json(response.text)