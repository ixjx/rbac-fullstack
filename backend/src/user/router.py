from fastapi import APIRouter, Depends

from src.core.crud import (create_model, delete_model, get_model, list_models,
                           update_model)
from src.core.database import SessionDep
from src.models.schemas import ListOut, R

from .auth import (UserDep, get_current_user, get_password_hash,
                   permission_verify)
from .models import Permission, Role, User
from .schemas import (PermissionIn, PermissionOut, RoleIn, RoleOut,
                      RolePermissionIn, UserActive, UserIn, UserOut,
                      UserUpdate)

router = APIRouter(prefix="/auth", tags=["user"], dependencies=[Depends(get_current_user), Depends(permission_verify)])


# User相关接口
@router.get("/user/", response_model=R[ListOut[UserOut]], summary="获取用户列表")
def list_users(session: SessionDep, skip: int = 0, limit: int = 100):
    items = list_models(session, User, skip, limit)
    return R.success(data=items)


@router.get("/user/{id}", response_model=R[UserOut], summary="获取用户信息")
def get_user(id: int, session: SessionDep):
    item = get_model(session, id, User)
    return R.success(data=item)


@router.post("/user/", response_model=R[UserOut], summary="创建用户")
def create_user(data: UserIn, session: SessionDep, current_user: UserDep):
    data.password = get_password_hash(data.password)
    user = User(**data.model_dump())
    item = create_model(session, user, current_user)
    return R.success(data=item)


@router.put("/user/{id}", response_model=R[UserOut], summary="更新用户信息")
def update_user(id: int, data: UserUpdate, session: SessionDep, current_user: UserDep):
    # 更新用户单独处理，不更新密码
    item = get_model(session, id, User)
    item = update_model(session, item, data, current_user)
    return R.success(data=item)


@router.post("/user/{id}", response_model=R[UserOut], summary="启用/禁用用户")
def update_user_active(id: int, data: UserActive, session: SessionDep, current_user: UserDep):
    item = get_model(session, id, User)
    item = update_model(session, item, data, current_user)
    return R.success(data=item)


@router.delete("/user/{id}", summary="删除用户")
def delete_user(id: int, session: SessionDep):
    item = get_model(session, id, User)
    delete_model(session, item)
    return R.success(data=id, msg="user deleted")


# Role相关接口
@router.get("/role/", response_model=R[ListOut[RoleOut]], summary="获取角色列表")
def list_roles(session: SessionDep, skip: int = 0, limit: int = 100):
    items = list_models(session, Role, skip, limit)
    return R.success(data=items)


@router.get("/role/{id}", response_model=R[RoleOut], summary="获取角色信息")
def get_role(id: int, session: SessionDep):
    item = get_model(session, id, Role)
    return R.success(data=item)


@router.post("/role/permission/{role_id}", response_model=R[RoleOut], summary="添加角色权限")
def add_role_permission(role_id: int, data: RolePermissionIn, session: SessionDep):
    role = get_model(session, role_id, Role)
    # 先清空权限
    role.permission_set.clear()
    for permission_id in data.id_list:
        permission = get_model(session, permission_id, Permission)
        role.permission_set.append(permission)
    session.commit()
    return R.success(data=role)


@router.post("/role/", response_model=R[RoleOut], summary="创建角色")
def create_role(data: RoleIn, session: SessionDep, current_user: UserDep):
    role = Role(**data.model_dump())
    item = create_model(session, role, current_user)
    return R.success(data=item)


@router.put("/role/{id}", response_model=R[RoleOut], summary="更新角色信息")
def update_role(id: int, data: RoleIn, session: SessionDep, current_user: UserDep):
    item = get_model(session, id, Role)
    item = update_model(session, item, data, current_user)
    return R.success(data=item)


@router.delete("/role/{id}", summary="删除角色")
def delete_role(id: int, session: SessionDep):
    item = get_model(session, id, Role)
    delete_model(session, item)
    return R.success(data=id, msg="role deleted")


# Permission相关接口
@router.get("/permission/", response_model=R[ListOut[PermissionOut]], summary="获取权限列表")
def list_permissions(session: SessionDep, skip: int = 0, limit: int = 100):
    items = list_models(session, Permission, skip, limit)
    return R.success(data=items)


@router.get("/permission/{id}", response_model=R[PermissionOut], summary="获取权限信息")
def get_permission(id: int, session: SessionDep):
    item = get_model(session, id, Permission)
    return R.success(data=item)


@router.post("/permission/", response_model=R[PermissionOut], summary="创建权限")
def create_permission(data: PermissionIn, session: SessionDep, current_user: UserDep):
    permission = Permission(**data.model_dump())
    item = create_model(session, permission, current_user)
    return R.success(data=item)


@router.put("/permission/{id}", response_model=R[PermissionOut], summary="更新权限信息")
def update_permission(id: int, data: PermissionIn, session: SessionDep, current_user: UserDep):
    item = get_model(session, id, Permission)
    item = update_model(session, item, data, current_user)
    return R.success(data=item)


@router.delete("/permission/{id}", summary="删除权限")
def delete_permission(id: int, session: SessionDep):
    item = get_model(session, id, Permission)
    delete_model(session, item)
    return R.success(data=id, msg="permission deleted")
    return R.success(data=id, msg="permission deleted")
