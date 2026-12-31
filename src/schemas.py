from pydantic import BaseModel, Field
from datetime import date


class ParserSchema(BaseModel):
    policy_id: str
    policy_title: str
    policy_category: str
    last_updated: date
    content: str

class ResponseSchema(BaseModel):
    reason: str = Field(description="1-2 lines: dates checked, math, or refusal reason.")
    answered: bool = Field(description="True if covered by active policies; False otherwise.")
    source_ids: list[str] = Field(description="Active policy IDs used, or [] if answered is False.")
    answer: str = Field(description="1-3 concise sentences in the user's language/script.")

class UserQuery(BaseModel):
    query: str = Field(max_length=500)