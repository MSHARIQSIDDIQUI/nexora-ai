"""Structured client briefs and deterministic design recommendations."""
from urllib.parse import urlsplit
from pydantic import BaseModel, Field, field_validator
from typing import Literal
from design_intelligence import catalog
import re

class ClientBrief(BaseModel):
    business: str = Field(min_length=1,max_length=200)
    niche: str = Field(default="",max_length=100)
    audience: str = Field(default="",max_length=500)
    objective: str = Field(default="",max_length=1000)
    mode: Literal["recommended","client-directed","reference-inspired","hybrid"]="hybrid"
    instructions: str = Field(default="",max_length=12000)
    mandatory: list[str] = Field(default_factory=list,max_length=50)
    optional: list[str] = Field(default_factory=list,max_length=50)
    references: list[str] = Field(default_factory=list,max_length=10)
    colors: dict[Literal["text","background","accent"],str] = Field(default_factory=dict)
    heading_font: str = Field(default="",max_length=100)
    body_font: str = Field(default="",max_length=100)
    acceptance: list[str] = Field(default_factory=list,max_length=50)

    @field_validator("references")
    @classmethod
    def validate_references(cls, values):
        for value in values:
            parsed=urlsplit(value)
            if len(value)>2048 or parsed.scheme not in ("https","http") or not parsed.hostname or parsed.username or parsed.password:
                raise ValueError("References must be ordinary HTTP(S) URLs")
        return values

    @field_validator("colors")
    @classmethod
    def validate_colors(cls, values):
        if any(not re.fullmatch(r"#[0-9a-fA-F]{6}",v) for v in values.values()):
            raise ValueError("Colors must be six-digit hexadecimal values")
        return values

    @field_validator("mandatory","optional","acceptance")
    @classmethod
    def validate_items(cls, values):
        if any(not v.strip() or len(v)>1000 for v in values):
            raise ValueError("Each requirement must contain 1–1000 characters")
        return values

def prepare_brief(brief: ClientBrief):
    presets=catalog(brief.niche)
    matches=[p for p in presets if p["match"]]
    candidates=matches or presets[:3]
    concepts=[]
    for p in candidates[:3]:
        colors={**p["colors"],**brief.colors}
        fonts={**p["fonts"]}
        if brief.heading_font: fonts["heading"]=brief.heading_font
        if brief.body_font: fonts["body"]=brief.body_font
        concepts.append({"preset":p["id"],"colors":colors,"fonts":fonts,"layout":p["layout"],"status":"proposed"})
    warnings=["Free-text instructions require human or AI interpretation before generation."]
    if brief.references: warnings.append("Reference URLs are recorded only; their contents have not been fetched or analyzed.")
    if not matches: warnings.append("No exact niche match; review generic suggestions.")
    if brief.mode in ("client-directed","reference-inspired"): warnings.append("Client approval is required before selecting a suggested preset.")
    return {"brief":brief.model_dump(),"concepts":concepts,"requirements":[{"id":f"M{i+1}","text":v,"status":"pending"} for i,v in enumerate(brief.mandatory)]+[{"id":f"O{i+1}","text":v,"status":"pending"} for i,v in enumerate(brief.optional)],"acceptance":[{"text":v,"status":"untested"} for v in brief.acceptance],"warnings":warnings,"requires_approval":True}
