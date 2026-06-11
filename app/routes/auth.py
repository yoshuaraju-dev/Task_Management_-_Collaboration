import random

from datetime import datetime, timedelta
from fastapi import (
    APIRouter,
    HTTPException, 
    status,
    Depends
)
from pydantic import EmailStr
from fastapi.security import OAuth2PasswordRequestForm

from app.database.mongodb import data_base, users, otps
from app.schemas.auth import (
    User,
    UserInDB,
    Token,
)
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)
from app.services.email_service import (
    send_otp_email
)
from app.dependencies.auth import (
    get_current_user
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

##* _______ End Points _____________________

##& ------------------------------------------
#&               Register
##& ------------------------------------------
@router.post("/register")
async def register(
    username: str,
    email: EmailStr,
    password: str
):
    existing = await users.find_one(
        { "username": username }
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists"
        )
    
    new_user = {
        "username": username,
        "email": email,
        "hashed_password": hash_password(password)
    }

    await users.insert_one(new_user)

    return {
        "message": "User Created"
    }

##& -------------------------------------------------------
#&                          Login
##&--------------------------------------------------------
@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends()
):
    user = await users.find_one(
        { "username": form_data.username }
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    if not verify_password(
        form_data.password,
        user["hashed_password"]
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    access_token = create_access_token(
        { "sub": user["username"] }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

##& ----------------------------------------------------------------
#&                         Forgot password 
##& ----------------------------------------------------------------
@router.post("/forgot-password")
async def forgot_password(
    email: EmailStr
):
    user = await users.find_one(
        { "email": email }
    )

    if not user:
        return {
            "message": "If the email exists, an OTP has been sent"
        }
        # raise HTTPException(
        #     status_code=status.HTTP_404_NOT_FOUND,
        #     detail="User not found 1"
        # )
    
    otp = str(
        random.randint(
            100000,
            999999
        )
    )

    expiry = datetime.utcnow() + timedelta(
        minutes=10
    )

    await otps.delete_many(
        { "email": email }
    )

    await  otps.insert_one(
        {
            "email": email,
            "otp": otp,
            "expires_at": expiry
        }
    )

    await send_otp_email(
        email,
        otp
    )

    return {
        "message": "OTP sent successfully"
    }

##& -----------------------------------------------------------------------------------------
#&                              Reset Password
##& -----------------------------------------------------------------------------------------
@router.post("/reset-password")
async def reset_password(
    email: str,
    otp: str,
    new_password: str
):
    otp_record = await otps.find_one(
        {
            "email": email,
            "otp": otp
        }
    )

    if not otp_record:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid OTP"
        )
    
    if otp_record["expires_at"] < datetime.utcnow():
        await otps.delete_one(
            { "_id": otp_record["_id"]}
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP expired"
        )
    
    new_hashed_password = hash_password(
        new_password
    )

    await users.update_one(
        {
            "email": email
        },
        {
            "$set": {
                "hashed_password": new_hashed_password
            }
        }
    )

    await otps.delete_one(
        {
            "_id": otp_record["_id"]
        }
    )

    return {
        "message": "Password reset successful"
    }

##& ------------------------------------------------------------------
#&                            Protected
##& ------------------------------------------------------------------
@router.get("/me")
async def read_me(
    current_user=Depends(get_current_user)
):
    return {
        "username": current_user["username"],
        "email": current_user["email"]
    }