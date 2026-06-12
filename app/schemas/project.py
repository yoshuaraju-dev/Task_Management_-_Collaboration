from pydantic import BaseModel, Field, field_validator, EmailStr
from datetime import datetime
from bson import ObjectId
from typing import Literal

ProjectRole = Literal[
    "Owner",
    "Admin",
    "Member",
    "Viewer"
]

class ProjectCreateSchema(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: str | None = Field(None, max_length=500)

    @field_validator("name")
    def validate_name(cls, v):
        if not v.strip():
            raise ValueError("Project name cannot be empty ")
        return v.strip()
    
class InviteCollaboratorSchema(BaseModel):
    email: EmailStr
    role: ProjectRole