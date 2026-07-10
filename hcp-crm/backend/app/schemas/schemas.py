from pydantic import BaseModel
from typing import Optional, List, Literal
from datetime import date


class ProductMention(BaseModel):
    product_name: str
    sentiment: Optional[str] = "neutral"
    samples_given: int = 0
    notes: Optional[str] = None


class LogInteractionInput(BaseModel):
    hcp_id: Optional[int] = None
    hcp_name_raw: Optional[str] = None
    interaction_type: Literal["visit", "call", "email", "virtual"] = "visit"
    date: date
    products_discussed: List[ProductMention] = []
    key_discussion_points: str
    follow_up_required: bool = False
    follow_up_notes: Optional[str] = None
    source: Literal["form", "chat"] = "form"
    rep_id: int = 1


class EditInteractionInput(BaseModel):
    interaction_id: int
    patch: dict
    reason: Optional[str] = None


class ChatMessage(BaseModel):
    session_id: str
    message: str
