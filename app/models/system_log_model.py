from dataclasses import dataclass
from typing import Optional


@dataclass
class SystemLogModel:
    user_id: Optional[int]
    action: str
    details: str = ""
