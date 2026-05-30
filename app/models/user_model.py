from dataclasses import dataclass
from typing import Optional


@dataclass
class UserModel:
    id: int
    username: str
    email: str
    role: str
    theme_preference: str = "light"
    is_active: bool = True
    created_at: Optional[str] = None
    last_login: Optional[str] = None
