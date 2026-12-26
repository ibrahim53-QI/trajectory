from typing import Literal

from pydantic import BaseModel, ConfigDict


class DefinitionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    description: str
    category: str
    source: Literal["curated_example"] = "curated_example"


class RequirementRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    skill: DefinitionRead
    importance: Literal["high", "medium", "low"]
    proficiency_level: Literal["foundation", "working", "advanced"]
    is_required: bool
    source: Literal["curated_example"] = "curated_example"
