"""
通用出入参数校验模型
"""
from typing import Generic, TypeVar

from pydantic import BaseModel

# from pydantic.generics import GenericModel

T = TypeVar('T')  # 泛型类型 T


class R(BaseModel, Generic[T]):
    code: int
    data: T
    msg: str

    @staticmethod
    def success(data: T = None, msg: str = "操作成功") -> "R":
        return R(code=200, msg=msg, data=data)

    @staticmethod
    def fail(data: T = None, msg: str = "操作失败") -> "R":
        return R(code=400, msg=msg, data=data)


class ListOut(BaseModel, Generic[T]):
    total: int
    list: list[T]
