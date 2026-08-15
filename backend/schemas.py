from pydantic import BaseModel, field_validator

class ChatRequest(BaseModel):
    prompt: str

    @field_validator("prompt")
    @classmethod
    def check_not_empty(cls, value: str) -> str:
        """Globally validates all incoming prompts before they reach any API logic."""
        if not value.strip():
            raise ValueError("Prompt must not be empty or blank.")
        return value
