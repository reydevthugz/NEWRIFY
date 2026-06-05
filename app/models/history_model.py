from dataclasses import dataclass
from typing import Optional


@dataclass
class HistoryModel:
    text_content: str
    prediction_score: float
    prediction_label: str
    source_url: Optional[str]
    source_credibility: Optional[float]
    analyzed_at: str
