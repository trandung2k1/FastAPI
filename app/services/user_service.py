from fastapi import HTTPException, status 
from sqlalchemy.orm import Session 
from app.models.user_model import User 
from app.schemas.user_schema import RegisterBody 
from app.core.security import ( hash_password, verify_password )

def register_user( body: RegisterBody, db: Session ): 
    user = db.query(User).filter( User.email == body.email ).first() 
    if user: raise HTTPException( status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists" ) 
    hashed_password = hash_password( body.password ) 
    new_user = User( email=body.email, password=hashed_password ) 
    db.add(new_user) 
    db.commit() 
    db.refresh(new_user) 
    return { 
        "id": new_user.id, 
        "email": new_user.email 
        }


def login_user( email: str, password: str, db: Session ): 
    user = db.query(User).filter( User.email == email ).first()
    
    if not user: 
        raise HTTPException( status_code=400, detail="Invalid email or password" )
    
    is_valid = verify_password( password, user.password ) 
    if not is_valid: 
        raise HTTPException( status_code=400, detail="Invalid email or password" )
    
    return { 
        "id": user.id, 
        "email": user.email 
        }


def get_users(
    db: Session
):
    users = db.query(User).all()
    return  [
            {
                "id": user.id,
                "email": user.email
            }
            for user in users
        ]



def get_user_detail(
    user_id: int,
    db: Session
):
   
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "id": user.id,
        "email": user.email
    }



def delete_user(
    user_id: int,
    db: Session
):

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    db.delete(user)

    db.commit()

    return {
        "id": user.id,
        "email": user.email
    }