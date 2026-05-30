from urllib.parse import urlparse

from app.config.database import get_connection
from app.repositories.news_source_repository import NewsSourceRepository
from app.utils.constants import CREDIBLE_SOURCES, UNRELIABLE_SOURCES


class SourceCredibilityService:
    def __init__(self, news_source_repo=None):
        self.news_source_repo = news_source_repo or NewsSourceRepository()
        self.credible_sources = CREDIBLE_SOURCES
        self.unreliable_sources = UNRELIABLE_SOURCES

    def extract_domain(self, url):
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            if domain.startswith("www."):
                domain = domain[4:]
            return domain
        except Exception:
            return None

    def verify_source(self, url):
        if not url:
            return None, "No URL provided"
        domain = self.extract_domain(url)
        if not domain:
            return None, "Invalid URL"
        if domain in self.credible_sources:
            score = self.credible_sources[domain]
            return score, f"Highly credible source (Score: {score}/100)"
        if domain in self.unreliable_sources:
            score = self.unreliable_sources[domain]
            return score, f"Known unreliable source (Score: {score}/100)"
        score = self.news_source_repo.get_credibility(domain)
        if score is not None:
            return score, f"Previously analyzed source (Score: {score}/100)"
        return 50, "Unknown source - manual verification recommended"


NewsSourceVerifier = SourceCredibilityService
