
from pydantic import BaseModel, Field
from typing import Optional


class ResearchPaper(BaseModel):

    title: Optional[str] = None

    publication_year: Optional[str] = None

    authors: Optional[str] = None

    doi_source_url: Optional[str] = None

    application_domain: Optional[str] = None

    research_subdomain: Optional[str] = None

    abstract: Optional[str] = None

    keywords: Optional[str] = None

    research_problem: Optional[str] = None

    methodology: Optional[str] = None

    dataset_used: Optional[str] = None

    limitations: Optional[str] = None

    future_work: Optional[str] = None

    country_study_location: Optional[str] = None

    license: Optional[str] = None
