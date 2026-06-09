from pydantic import (
    BaseModel,
    EmailStr
)
from datetime import date
from typing import Literal

class TaskCreateSchema(BaseModel):
    title: str
    description: str
    due_date: date
    priority: Literal[
        "Low",
        "Medium",
        "High"
    ]

class TaskAssignSchema(BaseModel):
    email: EmailStr

class TaskStatusUpdateSchema(BaseModel):
    status: Literal[
        "To Do",
        "In Progress",
        "Done"
    ]