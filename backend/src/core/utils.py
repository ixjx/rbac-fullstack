import hashlib
import random
import string
import time
from typing import Any, Dict, List, Optional, Tuple, Type

import requests
from pydantic import BaseModel, create_model
from sqlalchemy import inspect


def model_schema(
    sa_model,
    *,
    model_name: str = None,
    exclude: List[str] = None,
    optional_fields: List[str] = None,
    custom_fields: Dict[str, Tuple[Type, Any]] = None,
    config: Dict[str, Any] = None
) -> BaseModel:
    """
    从SQLAlchemy模型自动生成Pydantic模型

    参数:
        sa_model: SQLAlchemy模型类
        model_name: 生成的Pydantic模型名称
        exclude: 要排除的字段列表
        optional_fields: 设为可选的字段列表
        custom_fields: 自定义字段字典 {字段名: (类型, 默认值)}
        config: Pydantic配置字典
    """
    if exclude is None:
        exclude = []
    if optional_fields is None:
        optional_fields = []
    if custom_fields is None:
        custom_fields = {}
    if config is None:
        config = {}

    mapper = inspect(sa_model)
    fields = {}

    for column in mapper.columns:
        if column.name in exclude:
            continue

        # 获取Python类型并处理Optional
        try:
            python_type = column.type.python_type
        except NotImplementedError:
            raise TypeError(f"无法自动映射 {column.name} 的数据库类型 {column.type} 到Python类型")
        if column.nullable or column.name in optional_fields:
            python_type = Optional[python_type]
            default = None
        else:
            default = ...

        fields[column.name] = (python_type, default)

    # 处理关系字段（可选）
    for rel in mapper.relationships:
        if rel.key in exclude:
            continue
        # 这里可以添加关系字段处理逻辑
        # if rel.direction.name == 'ONETOMANY':
        #     fields[rel.key] = (List[model_schema(rel.mapper.class_)], ...)
        # elif rel.direction.name == 'MANYTOONE':
        #     fields[rel.key] = (model_schema(rel.mapper.class_))

    for field_name, (field_type, default) in custom_fields.items():
        fields[field_name] = (field_type, default)
    # 添加配置
    if config:
        fields["__config__"] = config

    model_name = model_name or f"{sa_model.__name__}Schema"
    return create_model(model_name, **fields)


# 使用示例
# PydanticSchema = model_schema(
#     SQLalchemyModel,
#     model_name="PydanticSchema",
#     exclude=["password_hash", "internal_code"],  # 排除敏感字段
#     optional_fields=["description", "notes"],    # 设为可选
#     custom_fields={"test": (str, "test")},       # 自定义字段
#     config={
#         "orm_mode": True,
#         "anystr_strip_whitespace": True
#     }
# )


class MonitorAPIException(Exception):
    """自定义API异常"""

    def __init__(self, code: int, msg: str):
        self.code = code
        self.msg = msg
        super().__init__(f"API Error {code}: {msg}")


class MonitorAPIClient:
    def __init__(self, base_url: str, app_key: str, secret: str):
        """
        初始化API客户端

        :param base_url: 基础URL (e.g. http://10.19.106.134:8080)
        :param app_key: 应用密钥
        :param secret: 签名密钥
        """
        self.base_url = base_url.rstrip('/')
        self.app_key = app_key
        self.secret = secret

    def _generate_signature(self, params: Dict[str, Any]) -> str:
        """
        生成API签名

        :param params: 请求参数字典 (不包括sign本身)
        :return: 大写MD5签名
        """
        # 按参数名排序
        sorted_keys = sorted(params.keys())

        # 首尾拼接密钥后连接参数字符串
        query = self.secret
        for key in sorted_keys:
            if params[key] is not None:  # 跳过空值参数
                query += f"{key}{params[key]}"
        query += self.secret

        # MD5加密并转为大写
        md5 = hashlib.md5()
        md5.update(query.encode('utf-8'))
        return md5.hexdigest().upper()

    def _common_request(
        self,
        method: str,
        endpoint: str,
        body: Optional[Dict] = None,
        query_params: Optional[Dict] = None
    ) -> Any:
        """
        通用请求方法

        :param method: HTTP方法 (POST, PUT)
        :param endpoint: API端点
        :param body: 请求体数据
        :param query_params: 查询参数
        :return: API响应中的数据部分
        """
        url = f"{self.base_url}{endpoint}"

        # 构建基础参数
        base_params = {
            "nonce_str": ''.join(random.choices(string.ascii_letters + string.digits, k=16)),
            "app_key": self.app_key,
            "timestamp": str(int(time.time()))
        }

        # 合并查询参数
        final_params = {**base_params, **(query_params or {})}

        # 生成签名并添加到参数中
        final_params["sign"] = self._generate_signature(final_params)

        # 发送请求
        headers = {"Content-Type": "application/json"}

        try:
            response = requests.request(
                method=method,
                url=url,
                params=final_params,
                json=body,
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            raise MonitorAPIException(
                code=9999,
                msg=f"Network error: {str(e)}"
            )

        # 解析响应
        result = response.json()
        if result.get("code") != 0:
            code = result.get("code", 9999)
            msg = result.get("msg", "Unknown error")
            raise MonitorAPIException(code=code, msg=msg)

        return result.get("data")

    # 资产操作接口
    def insert_assets(
        self,
        model_code: str,
        field_names: List[str],
        field_id_values: List[Dict[str, List]],
        version: Optional[str] = None
    ) -> List[str]:
        """
        插入资产数据

        :param model_code: 模型唯一标识
        :param field_names: 字段唯一标识集合
        :param field_id_values: 资产编号与字段值集合
        :param version: 模型版本
        :return: 资产编号列表
        """
        body = {
            "modelCode": model_code,
            "fieldNames": field_names,
            "fieldIdValues": field_id_values,
            "version": version
        }
        return self._common_request(
            method="POST",
            endpoint="/cmdb/openapi-monitor/v1/assets/insert",
            body=body
        )

    def update_assets(
        self,
        model_code: str,
        field_names: List[str],
        field_id_values: List[Dict[str, str | List]],
        version: Optional[str] = None
    ) -> List[str]:
        """
        更新资产数据

        :param model_code: 模型唯一标识
        :param field_names: 字段唯一标识集合
        :param field_id_values: 资产编号与字段值集合
        :param version: 模型版本
        :return: 资产编号列表
        """
        body = {
            "modelCode": model_code,
            "fieldNames": field_names,
            "fieldIdValues": field_id_values,
            "version": version
        }
        return self._common_request(
            method="PUT",
            endpoint="/cmdb/openapi-monitor/v1/assets/update",
            body=body
        )

    def delete_assets(self, vids: List[str]) -> None:
        """
        删除资产数据

        :param vids: 资产编号列表
        """
        body = {"vids": vids}
        self._common_request(
            method="POST",
            endpoint="/cmdb/openapi-monitor/v1/assets/delete",
            body=body
        )

    def query_assets(
        self,
        model_code: str,
        page_num: int,
        page_size: int,
        conditions: Optional[List[Dict[str, Any]]] = None,
        version: Optional[str] = None,
        logic: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        分页查询资产实例

        :param model_code: 模型唯一标识
        :param page_num: 页号
        :param page_size: 页大小
        :param conditions: 查询条件
        :param version: 模型版本
        :param logic: 逻辑关系 (AND/OR)
        :return: 分页结果
        """
        body = {
            "modelCode": model_code,
            "pageNum": page_num,
            "pageSize": page_size,
            "conditions": conditions or [],
            "version": version,
            "logic": logic
        }
        return self._common_request(
            method="POST",
            endpoint="/cmdb/openapi-monitor/v1/assets/page",
            body=body
        )

    # 关系操作接口
    def insert_relations(
        self,
        source_model_code: str,
        target_model_code: str,
        relation_list: List[Dict[str, str]]
    ) -> None:
        """
        插入资产关系

        :param source_model_code: 源模型标识
        :param target_model_code: 目标模型标识
        :param relation_list: 关系列表 [{"sourceVid": "vid1", "targetVid": "vid2"}]
        """
        body = {
            "sourceModelCode": source_model_code,
            "targetModelCode": target_model_code,
            "relationList": relation_list
        }
        self._common_request(
            method="POST",
            endpoint="/cmdb/openapi-monitor/v1/assets-relation/insert",
            body=body
        )

    def delete_relations(
        self,
        source_model_code: str,
        target_model_code: str,
        relation_list: List[Dict[str, str]]
    ) -> None:
        """
        删除资产关系

        :param source_model_code: 源模型标识
        :param target_model_code: 目标模型标识
        :param relation_list: 关系列表 [{"sourceVid": "vid1", "targetVid": "vid2"}]
        """
        body = {
            "sourceModelCode": source_model_code,
            "targetModelCode": target_model_code,
            "relationList": relation_list
        }
        self._common_request(
            method="POST",
            endpoint="/cmdb/openapi-monitor/v1/assets-relation/delete",
            body=body
        )

    def query_topology(self, vid: str) -> List[Dict[str, Any]]:
        """
        查询资产拓扑关系

        :param vid: 资产编号
        :return: 拓扑关系列表
        """
        return self._common_request(
            method="POST",
            endpoint="/cmdb/openapi-monitor/v1/assets-relation/topology",
            query_params={"vid": vid}
        )


# 使用示例
if __name__ == "__main__":
    # 初始化客户端
    client = MonitorAPIClient(
        base_url="http://10.19.106.134:8080",
        app_key="your_app_key",
        secret="your_secret"
    )

    try:
        # 插入资产示例
        new_asset = client.insert_assets(
            model_code="mobile_cloud_ecs",
            field_names=["id", "name", "memory", "disk"],
            field_id_values=[{
                "values": ["ecs1", "云主机1", "8", "100"],
                "vid": None
            }],
            version="v2"
        )
        print(f"New assets created: {new_asset}")

        # 查询资产示例
        results = client.query_assets(
            model_code="host_vm",
            page_num=1,
            page_size=10,
            conditions=[
                {"fieldName": "name", "connector": "LIKE", "fieldValue": "test"},
                {"fieldName": "id", "connector": "IN", "fieldValue": ["id1", "id2"]}
            ]
        )
        print(f"Query result: {results}")

    except MonitorAPIException as e:
        print(f"API Error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")
