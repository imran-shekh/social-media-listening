from pydantic import BaseModel

class UserCreate(BaseModel):
    name: str
    email: str
    password: str

class KeywordCreate(BaseModel):
    keyword: str
    platform: str

class AccountCreate(BaseModel):
    handle: str
    platform: str
