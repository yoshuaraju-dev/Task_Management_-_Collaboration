from pydantic import (
    BaseModel,
    EmailStr
)

class User(BaseModel):
    username: str
    email: str


class UserInDB(User):
    hashed_password: str


class Token(BaseModel):
    access_token: str
    token_type: str
