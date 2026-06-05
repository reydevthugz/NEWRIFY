from dataclasses import dataclass


@dataclass
class ModelPerformanceModel:
    name: str
    accuracy: float
    cv_mean: float
    cv_std: float
    is_best: bool = False
