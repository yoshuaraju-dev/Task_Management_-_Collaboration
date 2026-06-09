from jose import (
    jwt,
    JWTError
)
from fastapi import (
    Depends,
    HTTPException,
    status
)
from fastapi.security import (
    OAuth2PasswordBearer
)
from bson import ObjectId

from app.database.mongodb import (
    data_base,
    users
)
from app.core.config import(
    settings
)

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)

async def get_current_user(
    token: str = Depends(oauth2_scheme)
):

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials"
    )

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        username = payload.get("sub")

        if username is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    user = await users.find_one(
        { "username": username }
    )

    if user is None:
        raise credentials_exception

    return user
