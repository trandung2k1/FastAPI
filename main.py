
from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from passlib.context import CryptContext
from sqlalchemy.exc import SQLAlchemyError

from dotenv import load_dotenv
import os

# ==========================================
# LOAD ENV
# ==========================================

load_dotenv()

# ==========================================
# DATABASE CONFIG
# ==========================================

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise Exception("DATABASE_URL not found in .env")

engine = create_engine(
    DATABASE_URL,
    echo=True
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

# ==========================================
# PASSWORD HASH
# ==========================================

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


def hash_password(password: str):
    """
    Hash password
    """

    return pwd_context.hash(password[:72])


def verify_password(
    plain_password: str,
    hashed_password: str
):
    """
    Verify password
    """

    return pwd_context.verify(
        plain_password[:72],
        hashed_password
    )

# ==========================================
# MODEL
# ==========================================


class User(Base):
    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )

    password = Column(
        String(255),
        nullable=False
    )


# ==========================================
# CREATE TABLE
# ==========================================

Base.metadata.create_all(bind=engine)

# ==========================================
# FASTAPI
# ==========================================

app = FastAPI(
    title="FastAPI PostgreSQL Auth API",
    version="1.0.0"
)

# ==========================================
# SCHEMA
# ==========================================


class RegisterBody(BaseModel):
    email: EmailStr

    password: str = Field(
        min_length=6,
        max_length=72
    )


class LoginBody(BaseModel):
    email: EmailStr

    password: str = Field(
        min_length=6,
        max_length=72
    )


class UserResponse(BaseModel):
    id: int
    email: EmailStr


# ==========================================
# DATABASE DEPENDENCY
# ==========================================


def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


# ==========================================
# ROOT
# ==========================================


@app.get("/")
def root():

    return {
        "success": True,
        "message": "FastAPI PostgreSQL API Running"
    }


# ==========================================
# REGISTER
# ==========================================


@app.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    body: RegisterBody,
    db: Session = Depends(get_db)
):

    try:

        # check exists
        user = db.query(User).filter(
            User.email == body.email
        ).first()

        if user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists"
            )

        # hash password
        hashed_password = hash_password(
            body.password
        )

        # create user
        new_user = User(
            email=body.email,
            password=hashed_password
        )

        db.add(new_user)

        db.commit()

        db.refresh(new_user)

        return UserResponse(
            id=new_user.id,
            email=new_user.email
        )

    except HTTPException:
        raise

    except SQLAlchemyError as error:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ==========================================
# LOGIN
# ==========================================


@app.post("/login")
def login(
    body: LoginBody,
    db: Session = Depends(get_db)
):

    try:

        # find user
        user = db.query(User).filter(
            User.email == body.email
        ).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid email or password"
            )

        # verify password
        is_valid = verify_password(
            body.password,
            user.password
        )

        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid email or password"
            )

        return {
            "success": True,
            "message": "Login success",
            "user": {
                "id": user.id,
                "email": user.email
            }
        }

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ==========================================
# GET USERS
# ==========================================


@app.get("/users")
def get_users(
    db: Session = Depends(get_db)
):

    users = db.query(User).all()

    return {
        "success": True,
        "count": len(users),
        "data": [
            {
                "id": user.id,
                "email": user.email
            }
            for user in users
        ]
    }


# ==========================================
# GET USER DETAIL
# ==========================================


@app.get("/users/{user_id}")
def get_user_detail(
    user_id: int,
    db: Session = Depends(get_db)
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
        "success": True,
        "data": {
            "id": user.id,
            "email": user.email
        }
    }


# ==========================================
# DELETE USER
# ==========================================


@app.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db)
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
        "success": True,
        "message": "User deleted"
    }
