from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jwt.exceptions import InvalidTokenError
from passlib.context import CryptContext
from pydantic import BaseModel

from src.core.config import settings
from src.core.database import SessionDep
from src.models.schemas import R

from .models import User
from .schemas import PasswordChange, UserInfo, UserOut

router = APIRouter(tags=["login"])


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
# to get a string like this run:
# openssl rand -hex 32
SECRET_KEY = settings.SECRET_KEY
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60*24

credentials_exception = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="账号/密码有误",
    headers={"WWW-Authenticate": "Bearer"},
)


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str | None = None


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password):
    return pwd_context.hash(password)


def authenticate_user(username: str, password: str, session: SessionDep):
    user = session.query(User).filter(User.username == username).first()
    if not user:
        return False
    if not verify_password(password, user.password):
        return False
    return user


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=30)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_current_user(session: SessionDep, token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except InvalidTokenError:
        raise credentials_exception
    user = session.query(User).filter(User.username == token_data.username).first()
    if user is None:
        raise credentials_exception
    return user


UserDep = Annotated[User, Depends(get_current_user)]


def permission_verify(request: Request, current_user: UserDep):
    path = request.url.path
    if not current_user.is_superuser:
        if current_user.role is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户未分配角色")
        for permission in current_user.role.permission_set:
            url = permission.url
            if path == url or path.rstrip("/") == url or path.startswith(url):
                return True
        else:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户无权限访问")


@router.post("/login/", summary="登录接口")
def login(session: SessionDep, data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(data.username, data.password, session)
    if not user:
        raise credentials_exception
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="账号已被禁用")

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data={"sub": user.username}, expires_delta=access_token_expires)
    user.last_login = datetime.now()
    session.commit()
    return Token(access_token=access_token, token_type="bearer")  # 固定返回格式


@router.get("/me/", response_model=R[UserOut], summary="获取当前用户信息")
def me(current_user: UserDep):
    return R.success(data=current_user)


@router.post("/me/", response_model=R[UserOut], summary="更新当前用户信息")
def me_info(data: UserInfo, session: SessionDep, current_user: UserDep):
    current_user.phone = data.phone
    current_user.email = data.email
    current_user.updated_by = current_user.username
    session.commit()
    return R.success(data=current_user)


@router.post("/me/password/", response_model=R[UserOut | None], summary="修改当前用户密码")
def me_password(data: PasswordChange, session: SessionDep, current_user: UserDep):
    if not verify_password(data.password, current_user.password):
        return R.fail(msg="原密码错误")
    if verify_password(data.new_password, current_user.password):
        return R.fail(msg="新密码与原密码不能相同")

    current_user.password = get_password_hash(data.new_password)
    current_user.updated_by = current_user.username
    session.commit()
    return R.success(data=current_user)
