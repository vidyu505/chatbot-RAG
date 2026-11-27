from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
class UserRegister(BaseModel) :
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    type: int = Field(ge=0, le=1)
    

class UserResponse(BaseModel) :
    id: int
    email: EmailStr
    type: int   

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
   

class AskQuestion(BaseModel) :
    context_id: int | None = None
    standard_id: int = Field(gt=0)
    subject_id: int =Field(gt=0)
    question: str = Field(min_length=1)


class ChatMessageResponse(BaseModel):
    role: str
    content: str
    created_at: datetime


class ChatHistoryResponse(BaseModel):
    context_id: int
    messages: list[ChatMessageResponse]


class SpeechToTextResponse(BaseModel) :
    text: str

class TextToSpeechRequest(BaseModel):
    text: str = Field(min_length=1)    