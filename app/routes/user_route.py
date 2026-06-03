from fastapi import APIRouter, Depends 
from sqlalchemy.orm import Session 
from app.schemas.user_schema import ( RegisterBody, LoginBody ) 
from app.dependencies.database import get_db 
from app.services.user_service import ( register_user, login_user, get_users, get_user_detail, delete_user ) 
router = APIRouter( prefix="/users", tags=["Users"] )

@router.post("/register") 
def register( body: RegisterBody, db: Session = Depends(get_db) ):
    user = register_user( body, db )         
    return { "success": True, "message": "Register success", "data": user } 

@router.post("/login") 
def login( body: LoginBody, db: Session = Depends(get_db) ):
    user = login_user( body.email, body.password, db ) 
    return { "success": True, "message": "Login success", "data": user }



@router.get("/users") 
def get_all_user(db: Session = Depends(get_db) ):
    users = get_users( db ) 
    return { "success": True, "message": "Get all user success", "data": users }



@router.get("/users/{user_id}")
def get_user_by_id(user_id: int, db: Session = Depends(get_db) ):
    user = get_user_detail(user_id, db ) 
    return { "success": True, "message": "Get user detail success", "data": user }



@router.delete("/users/{user_id}")
def delete_user_by_id(user_id: int, db: Session = Depends(get_db) ):
    user = delete_user(user_id, db ) 
    return { "success": True, "message": "Delete user success", "data": user }
