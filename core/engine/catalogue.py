"""Validated catalogue and authoritative demo cart pricing."""
from decimal import Decimal
from pydantic import BaseModel, Field, model_validator
from commerce import CheckoutInput, CartLine, quote

class Variant(BaseModel):
    sku: str = Field(min_length=1,max_length=100)
    label: str = Field(min_length=1,max_length=200)
    price: Decimal = Field(ge=0,le=1000000,decimal_places=2)
    stock: int = Field(ge=0,le=1000000)

class Product(BaseModel):
    name: str = Field(min_length=1,max_length=200)
    category: str = Field(min_length=1,max_length=100)
    description: str = Field(default="",max_length=2000)
    variants: list[Variant] = Field(min_length=1,max_length=100)

class Catalogue(BaseModel):
    products: list[Product] = Field(max_length=500)
    @model_validator(mode="after")
    def unique_skus(self):
        skus=[v.sku.casefold() for p in self.products for v in p.variants]
        if len(skus)!=len(set(skus)):
            raise ValueError("Duplicate SKU")
        return self

class Selection(BaseModel):
    sku: str = Field(min_length=1,max_length=100)
    quantity: int = Field(ge=1,le=10000)

def price_cart(catalogue: Catalogue, selections: list[Selection], **options):
    if not 1<=len(selections)<=100:
        raise ValueError("Select 1–100 cart lines")
    variants={v.sku:v for p in catalogue.products for v in p.variants}
    quantities={}
    for item in selections:
        quantities[item.sku]=quantities.get(item.sku,0)+item.quantity
    lines=[]
    for sku,quantity in quantities.items():
        v=variants.get(sku)
        if v is None:
            raise ValueError("Unknown SKU")
        if quantity>v.stock:
            raise ValueError("Insufficient stock")
        lines.append(CartLine(sku=sku,quantity=quantity,unit_price=v.price))
    return quote(CheckoutInput(lines=lines,**options))
