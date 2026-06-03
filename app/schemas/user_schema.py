from pydantic import BaseModel, EmailStr, Field

class RegisterBody(BaseModel): 
    email: EmailStr 
    password: str = Field( min_length=6, max_length=72 )

class LoginBody(BaseModel): 
    email: EmailStr 
    password: str = Field( min_length=6, max_length=72 )

class UserResponse(BaseModel): 
    id: int 

class UserDetailResponse(UserResponse):    
    email: EmailStr