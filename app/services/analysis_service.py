import re
from urllib.parse import urlparse

import requests

from app.repositories.analysis_repository import AnalysisRepository
from app.services.ml_service import MLService
from app.services.source_credibility_service import SourceCredibilityService


class AnalysisService:
    def __init__(self, ml_service=None, source_service=None, analysis_repo=None):
        self.ml_service = ml_service or MLService()
        self.source_service = source_service or SourceCredibilityService()
        self.analysis_repo = analysis_repo or AnalysisRepository()

    def extract_article_text_from_url(self, url):
        try:
            response = requests.get(
                url,
                timeout=12,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
                },
            )
            response.raise_for_status()
            html_content = response.text
            try:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(html_content, "html.parser")
                for tag in soup(["script", "style", "noscript"]):
                    tag.decompose()
                article = soup.find("article")
                if article:
                    raw_text = article.get_text(" ", strip=True)
                else:
                    paragraph_texts = [
                        p.get_text(" ", strip=True)
                        for p in soup.find_all("p")
                        if p.get_text(" ", strip=True)
                    ]
                    raw_text = " ".join(paragraph_texts)
            except Exception:
                stripped_html = re.sub(r"<script.*?>.*?</script>", " ", html_content, flags=re.I | re.S)
                stripped_html = re.sub(r"<style.*?>.*?</style>", " ", stripped_html, flags=re.I | re.S)
                raw_text = re.sub(r"<[^>]+>", " ", stripped_html)
            clean_text = re.sub(r"\s+", " ", raw_text).strip()
            if len(clean_text) < 120:
                return None, "Unable to extract article text from this URL. Please paste the full article text."
            return clean_text, None
        except Exception:
            return None, "Unable to extract article text from this URL. Please paste the full article text."

    @staticmethod
    def is_listing_or_category_url(url):
        lowered = url.lower()
        listing_patterns = ["/category/", "/categories/", "/tag/", "/tags/", "/search", "/latest", "/news/"]
        if any(pattern in lowered for pattern in listing_patterns):
            return True
        try:
            parsed = urlparse(url)
            path_parts = [part for part in parsed.path.split("/") if part]
            return len(path_parts) <= 1
        except Exception:
            return False

    def analyze(self, user_id, text=None, url=None, model_name=None):
        input_text = (text or "").strip()
        input_url = (url or "").strip()
        url_warning = None

        if not input_text and input_url:
            extracted_text, extraction_error = self.extract_article_text_from_url(input_url)
            if extraction_error:
                return False, extraction_error, None
            input_text = extracted_text
            if self.is_listing_or_category_url(input_url):
                url_warning = "This looks like a listing/category page. A direct article URL is recommended."

        if not input_text:
            return False, "Please enter a complete news article text", None

        selected_model = None if model_name in (None, "auto") else model_name

        if len(input_text) < 80:
            result = {
                "verdict": "Insufficient Text - Please enter a complete news article.",
                "combined_score": 50.0,
                "text_score_display": 50.0,
                "confidence": 0.0,
                "source_score": None,
                "source_verdict": None,
                "model_used": selected_model or self.ml_service.best_model or "Auto",
                "explanation": "The submitted text is too short for reliable linguistic analysis.",
                "input_text": input_text,
                "input_url": input_url or None,
                "url_warning": url_warning,
            }
        else:
            if not self.ml_service.is_trained:
                return False, "Models not trained", {"needs_training": True}

            prediction = self.ml_service.predict(input_text, selected_model)
            if prediction.get("error"):
                return False, prediction["error"], None

            text_real_score = prediction["real_score"]
            confidence = prediction["confidence"]
            model_used = prediction["model_name"] or (selected_model or self.ml_service.best_model)
            source_score = None
            source_verdict = None

            if input_url:
                source_score, source_verdict = self.source_service.verify_source(input_url)

            source_is_known = (
                source_score is not None
                and source_verdict is not None
                and "Unknown source" not in source_verdict
            )
            combined_score = (text_real_score * 0.80) + (source_score * 0.20) if source_is_known else text_real_score

            if confidence < 0.52:
                verdict = "Uncertain - Needs Verification"
            elif combined_score >= 50:
                verdict = "Likely True / Real News"
            else:
                verdict = "Likely Fake News"

            if confidence >= 0.65:
                confidence_note = "High confidence"
            elif confidence >= 0.55:
                confidence_note = "Moderate confidence - please verify with reliable sources"
            else:
                confidence_note = "Low confidence - verification is strongly recommended"

            source_reason = (
                "Source credibility was unknown/neutral, so the decision was based mainly on text analysis."
                if source_score is None or not source_is_known
                else f"Source credibility ({source_score:.1f}%) was used as a supporting factor."
            )
            explanation = (
                f"The model predicted {'real' if text_real_score >= 50 else 'fake'} patterns in the article text. "
                f"{source_reason} {confidence_note}."
            )
            result = {
                "verdict": verdict,
                "combined_score": combined_score,
                "text_score_display": text_real_score,
                "confidence": confidence,
                "source_score": source_score,
                "source_verdict": source_verdict,
                "model_used": model_used,
                "explanation": explanation,
                "input_text": input_text,
                "input_url": input_url or None,
                "url_warning": url_warning,
            }

        self.analysis_repo.save(
            user_id,
            result["input_text"],
            result["combined_score"],
            result["verdict"],
            result["input_url"],
            result["source_score"],
        )
        return True, None, result

    def save_analysis(self, user_id, text, score, label, url=None, source_cred=None):
        self.analysis_repo.save(user_id, text, score, label, url, source_cred)
