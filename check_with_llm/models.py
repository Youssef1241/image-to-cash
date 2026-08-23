from pydantic import BaseModel, Field
from typing import List


class AddressEntry(BaseModel):
    first_name: str
    last_name: str = Field(..., description="Will be under Name")
    zipcode: str
    city: str

class Addresses(BaseModel):
    addresses: List[AddressEntry]