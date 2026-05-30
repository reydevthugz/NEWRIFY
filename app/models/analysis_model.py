from dataclasses import dataclass
from typing import Optional


@dataclass
class AnalysisModel:
    user_id: int
    text_content: str
    prediction_score: float
    prediction_label: str
    source_url: Optional[str] = None
    source_credibility: Optional[float] = None
    model_used: Optional[str] = None
