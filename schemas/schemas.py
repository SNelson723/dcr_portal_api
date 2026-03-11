from pydantic import BaseModel
from typing import Optional

class LoginRequest(BaseModel):
    username: str
    password: str
    
class Employee(BaseModel):
    firstname: str
    lastname: str
    role: str
    userid: int
    password: str
    dcr_email: str
    employee_level: int
    dob: str
    
class Token(BaseModel):
    access_token: str
    token_type: str
    
class TokenData(BaseModel):
    username: Optional[str] = None