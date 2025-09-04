from datetime import datetime

from pydantic import BaseModel, Field


class RoleIn(BaseModel):
    name: str = Field(..., max_length=50)


class RoleRef(RoleIn):
    id: int


class RoleOut(RoleIn):
    id: int
    permission_set: list["PermissionRef"] = []


class RolePermissionIn(BaseModel):
    id_list: list[int]


class PermissionIn(BaseModel):
    name: str = Field(..., max_length=50)
    url: str = Field(..., max_length=200)


class PermissionRef(PermissionIn):
    id: int


class PermissionOut(PermissionIn):
    id: int
    role_set: list[RoleRef] = []
    id: int
    role_set: list[RoleRef] = []


class UserIn(BaseModel):
    username: str = Field(..., max_length=50)
    password: str = Field(..., min_length=6, max_length=20)
    phone: str = Field(default="", max_length=11)
    email: str = Field(default="", max_length=50)
    is_active: bool = True
    is_superuser: bool = False
    role_id: int | None = None


class UserOut(BaseModel):
    id: int
    username: str = Field(..., max_length=50)
    phone: str = Field(default="", max_length=11)
    email: str = Field(default="", max_length=50)
    is_active: bool = True
    is_superuser: bool = False
    role_id: int | None = None
    role: RoleRef | None = None
    last_login: datetime | None = None


class UserUpdate(BaseModel):
    username: str = Field(..., max_length=50)
    phone: str = Field(default="", max_length=11)
    email: str = Field(default="", max_length=50)
    role_id: int | None = None


class UserActive(BaseModel):
    is_active: bool


class PasswordChange(BaseModel):
    password: str = Field(..., min_length=6, max_length=20)
    new_password: str = Field(..., min_length=6, max_length=20)


class UserInfo(BaseModel):
    phone: str = Field(default="", max_length=11)
    email: str = Field(default="", max_length=50)
