"""Deterministic checkout calculation; no payment processing."""
from decimal import Decimal, ROUND_HALF_UP
from typing import Literal
from pydantic import BaseModel, Field

Money = Decimal
def cents(x):
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

class CartLine(BaseModel):
    sku: str = Field(min_length=1,max_length=100)
    quantity: int = Field(ge=1,le=10000)
    unit_price: Decimal = Field(ge=0,le=1000000,decimal_places=2)

class CheckoutInput(BaseModel):
    lines: list[CartLine] = Field(min_length=1,max_length=100)
    currency: Literal["USD","GBP","EUR","PKR","AED","CAD","AUD","SAR"]="USD"
    discount_type: Literal["percent","fixed"]="percent"
    discount: Decimal = Field(default=Decimal("0"),ge=0,le=1000000,decimal_places=2)
    tax_rate: Decimal = Field(default=Decimal("0"),ge=0,le=100,decimal_places=2)
    tax_mode: Literal["inclusive","exclusive"]="exclusive"
    shipping: Decimal = Field(default=Decimal("0"),ge=0,le=1000000,decimal_places=2)
    shipping_taxable: bool = False

def quote(cart: CheckoutInput):
    if cart.discount_type=="percent" and cart.discount>100:
        raise ValueError("Percentage discount cannot exceed 100")
    subtotal=sum((line.unit_price*line.quantity for line in cart.lines),Decimal(0))
    discount=cents(min(subtotal,subtotal*cart.discount/100 if cart.discount_type=="percent" else cart.discount))
    net=subtotal-discount
    base=net+(cart.shipping if cart.shipping_taxable else Decimal(0))
    rate=cart.tax_rate/100
    tax=cents(base*rate/(1+rate) if cart.tax_mode=="inclusive" else base*rate)
    total=net+cart.shipping+(tax if cart.tax_mode=="exclusive" else Decimal(0))
    return {"currency":cart.currency,**{k:format(cents(v),".2f") for k,v in {"subtotal":subtotal,"discount":discount,"tax":tax,"shipping":cart.shipping,"total":total}.items()},"tax_mode":cart.tax_mode,"payment_status":"not_processed","scope":"Estimate only; prices and tax rules require merchant-side validation."}
