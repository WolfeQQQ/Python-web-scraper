from typing import Dict, List, Optional
from pydantic import BaseModel, Field

class Product(BaseModel):
    id: str
    url: str
    name: str = Field(min_length=2)
    price: float = Field(gt=0)
    vat: float 
    category: str = Field(min_length=2)
    subcategory: str = Field(min_length=2)
    description: str = Field(min_length=2)
    attributes: Dict[str, str] = Field(default_factory=dict)
    weight_kg: Optional[float] = None
    images: List[str] = Field(min_length=1)