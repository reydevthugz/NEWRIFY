from dataclasses import dataclass


@dataclass
class NewsSourceModel:
    domain: str
    credibility_score: float
    bias_rating: str = "unknown"
    verification_count: int = 0
