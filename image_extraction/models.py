from datetime import date
from pydantic import BaseModel, Field
from typing import List

class LineItems(BaseModel):
    sku: str
    description: str
    quantity: int
    unit: str
    unit_net_price: float
    discount: float = Field(..., description="Discount as a percentage applied to this line item")
    vat_percentage: float = Field(..., description="VAT as a percentage applied to this line item")
    line_net_price: float

class Address(BaseModel):
    street: str
    zipcode: str
    city: str
    country: str
    address_specification: str
    district: str
    additional_name: str

class Customer(BaseModel):
    company_name: str
    contact_salutation: str
    contact_first_name: str
    contact_last_name: str
    customer_alias: str
    email: str
    phone: str

class Payment(BaseModel):
    payment_method: str
    payment_method_description: str
    paid_status: bool
    payment_date: date

class InvoiceData(BaseModel):
    order_date: date
    external_reference: str
    customer: Customer
    billing_address: Address
    delivery_address: Address
    order_level_discount: float
    order_level_shipping_cost: float
    net_total: float
    vat_total: float
    gross_total: float
    payment: Payment
    line_items: List[LineItems]
