from datetime import datetime
from enum import Enum

from pydantic import BaseModel, EmailStr, Field


class UserType(str, Enum):
    buyer = "buyer"
    supplier = "supplier"


class UserCreate(BaseModel):
    email: str = Field(..., max_length=255)
    company_name: str = Field(..., max_length=255)
    user_type: UserType
    description: str | None = None


class UserUpdate(BaseModel):
    company_name: str | None = Field(None, max_length=255)
    user_type: UserType | None = None
    description: str | None = None


class UserResponse(BaseModel):
    id: str
    email: str
    company_name: str
    user_type: UserType
    description: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
