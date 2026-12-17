"""Request and response models."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints

from backend.labels import Label, canonical_labels

ApprovalStatus = Literal["pending", "approved", "rejected"]
ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
MemoryText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
LabelList = Annotated[list[Label], AfterValidator(canonical_labels)]


def _unique_terms(values: list[str]) -> list[str]:
    seen: dict[str, None] = {}
    for value in values:
        seen.setdefault(value, None)
    return list(seen)


TermList = Annotated[list[ShortText], Field(max_length=50), AfterValidator(_unique_terms)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ClassifyRequest(Strict):
    memory_text: MemoryText


class Prediction(BaseModel):
    labels: list[Label]
    scores: dict[str, float]
    needs_review: bool


class ProfileCreate(Strict):
    display_name: ShortText
    form_of_address: ShortText = Field(description="How cards address the person, e.g. 'Anne' or 'Ahmet Bey'.")
    interests: TermList = []
    excluded_topics: TermList = Field(default=[], description="Memories mentioning these are never used for cards.")


class ProfileUpdate(Strict):
    display_name: ShortText | None = None
    form_of_address: ShortText | None = None
    interests: TermList | None = None
    excluded_topics: TermList | None = None


class Profile(BaseModel):
    id: int
    display_name: str
    form_of_address: str
    interests: list[str]
    excluded_topics: list[str]
    memory_count: int
    created_at: str
    updated_at: str


class MemoryCreate(Strict):
    memory_text: MemoryText
    sensitive: bool = False
    labels: LabelList | None = Field(default=None, description="Caregiver labels; omit to keep the suggestion.")
    approval_status: ApprovalStatus = "pending"


class MemoryUpdate(Strict):
    memory_text: MemoryText | None = None
    labels: LabelList | None = None
    approval_status: ApprovalStatus | None = None
    sensitive: bool | None = None


class Photo(BaseModel):
    id: int
    memory_id: int
    url: str = Field(description="Path of the image on this API, e.g. /photos/3.")
    content_type: str
    caption: str | None
    created_at: str


class PhotoCreate(Strict):
    image_base64: Annotated[str, StringConstraints(min_length=1)] = Field(
        description="JPEG, PNG or WebP as base64, optionally as a data: URL. At most 6 MB.")
    caption: Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)] | None = None


class Memory(BaseModel):
    id: int
    profile_id: int
    memory_text: str
    labels: list[Label]
    label_source: Literal["model", "caregiver"]
    suggestion: Prediction
    approval_status: ApprovalStatus
    sensitive: bool
    source_id: str | None
    is_synthetic: bool
    photos: list[Photo] = Field(default=[], description="Photos the family attached, oldest first.")
    created_at: str
    updated_at: str


class EligibleMemories(BaseModel):
    profile_id: int
    category: Label | None
    memories: list[Memory]


class MemoryEligibility(BaseModel):
    memory_id: int
    eligible: bool
    reasons: list[Literal["not_approved", "sensitive", "excluded_topic", "category_mismatch"]]


MemoryIds = Annotated[list[int], Field(min_length=1, max_length=3), AfterValidator(_unique_terms)]


class CardRequest(Strict):
    category: Label | None = Field(default=None, description="Pick a source from this category.")
    memory_ids: MemoryIds | None = Field(default=None, description="Caregiver-selected sources; omit to pick one.")


class Card(BaseModel):
    profile_id: int
    category: Label
    opener: str
    question: str
    choices: list[str]
    source_ids: list[int]
    sources: list[Memory]
    origin: Literal["gemini", "template"]
    needs_review: bool = Field(description="True when the shape checks flagged the card.")
    flags: list[str]
    draft_rejections: list[str] = Field(description="Why a Gemini draft was not used; empty for a Gemini card.")
