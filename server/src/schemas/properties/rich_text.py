from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Union


class RichTextObject(BaseModel):
    type: str = "text"
    content: str
    link: Optional[Dict[str, str]] = None
    annotations: Dict[str, Union[bool, int]] = Field(
        default_factory=lambda: {
            "bold": False,
            "italic": False,
            "underline": False,
            "text_size": 14,
        }
    )
    plain_text: str
    href: Optional[str] = None
