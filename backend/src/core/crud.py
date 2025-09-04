import os
import tempfile
from datetime import datetime
from typing import Type

import pandas as pd
from fastapi import HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, ValidationError

from src.core.database import SessionDep
from src.models.schemas import T
from src.user.auth import UserDep


def create_model(session: SessionDep, entity: T, current_user: UserDep):
    entity.created_by = current_user.username
    session.add(entity)
    session.commit()
    return entity


def list_models(session: SessionDep, model: Type[T], skip: int = None, limit: int = None):
    if skip is not None and limit is not None and skip >= 0 and limit >= 0:
        return {"list": session.query(model).offset(skip).limit(limit).all(), "total": session.query(model).count()}
    return {"list": session.query(model).all(), "total": session.query(model).count()}


def filter_models(session: SessionDep, model: Type[T], filter: BaseModel):
    return {"list": session.query(model).filter_by(**filter.model_dump()).all(), "total": session.query(model).filter_by(**filter.model_dump()).count()}


def get_model(session: SessionDep, id: int, model: Type[T]):
    entity = session.query(model).filter(model.id == id).first()
    if not entity:
        raise HTTPException(status_code=404, detail="entity not found")
    return entity


def update_model(session: SessionDep, entity: T, data: BaseModel, current_user: UserDep):
    for field, value in data.model_dump().items():
        setattr(entity, field, value)
    entity.updated_by = current_user.username
    session.commit()
    return entity


def delete_model(session: SessionDep, entity: T):
    session.delete(entity)
    session.commit()


def export_data(session: SessionDep, model: Type[T], pydantic_model: BaseModel = None):
    """
    导出数据到Excel
    参数:
    - session: SQLAlchemy 会话对象
    - model: SQLAlchemy 数据模型
    - pydantic_model: 导出的Pydantic模型
    返回值:
    - FileResponse: Excel 文件响应
    """
    try:
        # 构建查询字段
        if pydantic_model is None:
            columns = model.__table__.columns
        else:
            for field in pydantic_model.model_fields.values():
                annotation = field.annotation
                if isinstance(annotation, type) and issubclass(annotation, BaseModel):
                    raise RuntimeError("Nested models are not supported")
            columns = [getattr(model, field) for field in pydantic_model.model_fields.keys()]

        # 构建基础查询
        query = session.query(*columns)

        # 使用Pandas直接读取SQL查询结果
        df = pd.read_sql(query.statement, session.bind)

        # 生成文件名
        file_name = f"{model.__name__}_Export"
        file_name += f"_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        file_name += ".xlsx"

        # 创建临时文件
        temp_path = os.path.join(tempfile.gettempdir(), file_name)

        # 导出到Excel
        with pd.ExcelWriter(temp_path, engine='xlsxwriter') as writer:
            sheet_name = model.__name__[:30]  # Excel工作表名限制
            df.to_excel(
                writer,
                sheet_name=sheet_name,
                index=False,
                freeze_panes=(1, 0)
            )

            workbook = writer.book
            worksheet = writer.sheets[sheet_name]

            # 添加格式美化
            header_format = workbook.add_format({
                'bold': True,
                'font_color': '#ffffff',
                'bg_color': '#4f81bd',
                'border': 1,
                'align': 'center',
                'valign': 'vcenter'
            })

            # 自动调整列宽
            for idx, col in enumerate(df.columns):
                col_name_length = len(col)
                max_len = max(df[col].astype(str).str.len().max(), col_name_length) + 2
                worksheet.set_column(idx, idx, max_len)

            # 应用表头样式
            worksheet.write_row(0, 0, df.columns.values, header_format)

            # # 添加筛选器
            # worksheet.autofilter(0, 0, 0, len(df.columns)-1)

        headers = {"Content-Type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}

        return FileResponse(path=temp_path, filename=file_name, headers=headers)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"数据导出失败: {str(e)}")


def import_data(
    session: SessionDep,
    model: Type[T],
    pydantic_model: BaseModel,
    import_file: UploadFile,
    skip_errors: bool = True,
    unique_fields: list[str] = None,
    update_existing: bool = False
):
    """
    Excel 数据导入
    参数:
    - db: SQLAlchemy 会话对象
    - model: SQLAlchemy 模型类
    - pydantic_model: Pydantic 验证模型
    - import_file: 上传的文件对象
    - skip_errors: 是否跳过验证错误行（默认为True）
    - unique_fields: 唯一标识记录的关键字段（用于更新）
    - update_existing: 是否更新已存在的记录
    返回值:
    - 导入结果统计字典
    """
    try:
        # 读取Excel文件内容
        content = import_file.file.read()
        temp_path = None

        # 处理上传文件
        try:
            # 创建临时文件
            with tempfile.NamedTemporaryFile(delete=False, suffix=f".{import_file.filename.split('.')[-1]}") as temp_file:
                temp_file.write(content)
                temp_path = temp_file.name

            # 读取Excel文件
            df = pd.read_excel(
                temp_path,
                engine='openpyxl',
                dtype='object'  # 初始读取为通用类型
            )
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"文件读取失败: {str(e)}")
        finally:
            if temp_path and os.path.exists(temp_path):
                os.unlink(temp_path)

        # 确定模型期望的字段
        expected_fields = pydantic_model.model_fields.keys()

        # 确保所有必要字段存在
        missing_fields = [field for field in expected_fields if field not in df.columns]
        if missing_fields:
            raise HTTPException(
                status_code=400,
                detail=f"文件缺少必要的列: {', '.join(missing_fields)}"
            )

        # 验证前先对每一行进行类型转换
        validated_data = []
        error_details = []
        skip_count = 0

        # 遍历DataFrame的行
        for index, row in df.iterrows():
            try:
                # 执行Pydantic验证
                validated = pydantic_model(**row.dropna())
                validated_data.append(validated.model_dump())
            except ValidationError as e:
                skip_count += 1
                error = {
                    "row": index + 2,  # Excel行号（包含表头）
                    "errors": [f"{err['loc'][0]}: {err['msg']}" for err in e.errors()]
                }
                error_details.append(error)

                if not skip_errors:
                    raise e

        # 检查是否有有效数据
        if not validated_data:
            if error_details:
                return {
                    "code": 400,
                    "msg": "所有行验证失败",
                    "data": {
                        "error_details": error_details
                    }
                }
            return {
                "code": 404,
                "msg": "导入文件中没有有效数据",
                "data": {}
            }

        # 处理唯一键
        if update_existing and unique_fields:
            updated_count = 0
            created_count = 0

            for data in validated_data:
                # 构建唯一键查询条件
                unique_query = {field: data[field] for field in unique_fields}

                # 查找现有记录
                existing = session.query(model).filter_by(**unique_query).first()

                if existing:
                    # 更新现有记录
                    for key, value in data.items():
                        if key == "id":  # 跳过更新id字段
                            continue
                        setattr(existing, key, value)
                    updated_count += 1
                else:
                    # 创建新记录
                    new_record = model(**data)
                    session.add(new_record)
                    created_count += 1

            # 批量提交
            try:
                session.commit()
            except Exception as e:
                session.rollback()
                raise HTTPException(status_code=500, detail=f"数据库提交失败: {str(e)}")

            return {
                "code": 200,
                "msg": "导入完成",
                "data": {
                    "总行数": len(df),
                    "验证行数": len(validated_data),
                    "错误行数": len(error_details),
                    "新建行数": created_count,
                    "更新行数": updated_count,
                    "错误详情": error_details if error_details else None
                }
            }
        else:
            # 执行批量插入
            try:
                result = session.bulk_insert_mappings(model, validated_data)
                session.commit()
            except Exception as e:
                session.rollback()
                raise HTTPException(status_code=500, detail=f"数据库错误: {str(e)}")

            return {
                "code": 200,
                "msg": "导入完成",
                "data": {
                    "总行数": len(df),
                    "导入行数": len(validated_data),
                    "错误行数": len(error_details),
                    "错误详情": error_details if error_details else None
                }
            }

    except ValidationError as e:
        error_details = [{"row": "N/A", "errors": [f"{err['loc'][0]}: {err['msg']}" for err in e.errors()]}]
        return {
            "success": False,
            "message": "全局验证错误",
            "error_details": error_details
        }
    except Exception as e:
        if "_sqla" in dir():
            session.rollback()
        raise HTTPException(status_code=500, detail=f"导入过程中出错: {str(e)}")


def export_nested_data(session: SessionDep, model: Type[T], pydantic_model: BaseModel = None):
    """
    导出数据到Excel（支持嵌套模型）
    参数:
    - session: SQLAlchemy 会话对象
    - model: SQLAlchemy 数据模型类
    - pydantic_model: 导出的Pydantic模型（支持嵌套）
    返回值:
    - FileResponse: Excel 文件响应
    """
    from sqlalchemy.orm import RelationshipProperty, joinedload

    # ========== 辅助函数 ==========
    def collect_fields_and_loader_options(
        sa_model: Type,
        pydantic_model: BaseModel,
        prefix: str = "",
        current_loader=None
    ):
        """
        递归收集展平字段路径和SQLAlchemy加载选项

        参数:
        - sa_model: 当前层级的SQLAlchemy模型类
        - pydantic_model: 当前层级的Pydantic模型
        - prefix: 当前字段前缀
        - current_loader: 当前加载器路径

        返回:
        - fields: 展平字段路径列表
        - loader_options: SQLAlchemy加载选项列表
        """
        fields = []
        loader_options = []

        for field_name, field_info in pydantic_model.model_fields.items():
            full_path = f"{prefix}{field_name}" if prefix else field_name
            annotation = field_info.annotation

            # 获取SQLAlchemy模型上的属性
            sa_attr = getattr(sa_model, field_name, None)

            # 检查是否是嵌套模型
            if is_nested_model(annotation) and sa_attr is not None:
                # 检查属性是否是关系属性
                if not hasattr(sa_attr, 'property') or not isinstance(sa_attr.property, RelationshipProperty):
                    raise TypeError(f"Attribute '{field_name}' is not a relationship in {sa_model.__name__}")

                # 获取关系目标模型
                target_model = sa_attr.property.entity.class_

                # 创建新的加载器
                if current_loader:
                    # 如果已有加载器，则创建链式加载
                    new_loader = current_loader.joinedload(sa_attr)
                else:
                    # 创建新的加载器
                    new_loader = joinedload(sa_attr)

                # 递归处理嵌套模型
                sub_fields, sub_options = collect_fields_and_loader_options(
                    target_model,
                    annotation,
                    prefix=f"{full_path}.",
                    current_loader=new_loader
                )

                fields.extend(sub_fields)
                loader_options.extend(sub_options)

                # 添加当前加载器到选项
                loader_options.append(new_loader)
            else:
                # 基本字段直接添加
                fields.append(full_path)

                # 如果当前有加载器，添加到选项
                if current_loader and current_loader not in loader_options:
                    loader_options.append(current_loader)

        return fields, loader_options

    def is_nested_model(annotation) -> bool:
        """检查是否是嵌套Pydantic模型"""
        try:
            return issubclass(annotation, BaseModel)
        except TypeError:
            return False

    def get_nested_attr(obj, path: str):
        """
        递归获取嵌套属性值

        示例:
        - obj: User实例
        - path: "profile.address.city"
        - 返回: obj.profile.address.city
        """
        try:
            for attr in path.split('.'):
                obj = getattr(obj, attr, None)
                if obj is None:
                    break
            return obj
        except AttributeError:
            return None

    try:
        # ========== 1. 构建展平字段列表和关系加载路径 ==========
        if pydantic_model is None:
            # 非嵌套模式：直接使用模型所有列
            columns = model.__table__.columns
            query = session.query(*columns)
            df = pd.read_sql(query.statement, session.bind)
        else:
            # 嵌套模式：递归收集展平字段和加载选项
            fields, loader_options = collect_fields_and_loader_options(model, pydantic_model)

            # 构建基础查询并加载嵌套关系
            query = session.query(model)
            if loader_options:
                query = query.options(*loader_options)

            # 执行查询
            results = query.all()

            # 将对象转换为展平字典
            data = []
            for obj in results:
                row = {}
                for field_path in fields:
                    # 递归获取嵌套属性值
                    value = get_nested_attr(obj, field_path)
                    row[field_path] = value
                data.append(row)

            # 创建DataFrame
            df = pd.DataFrame(data, columns=fields)

        # ========== 2. 生成文件名和临时路径 ==========
        file_name = f"{model.__name__}_Export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        temp_path = os.path.join(tempfile.gettempdir(), file_name)

        # ========== 3. 导出到Excel并进行美化 ==========
        with pd.ExcelWriter(temp_path, engine='xlsxwriter') as writer:
            sheet_name = model.__name__[:30]  # 工作表名长度限制
            df.to_excel(writer, sheet_name=sheet_name, index=False, freeze_panes=(1, 0))

            workbook = writer.book
            worksheet = writer.sheets[sheet_name]

            # 表头样式
            header_format = workbook.add_format({
                'bold': True,
                'font_color': '#FFFFFF',
                'bg_color': '#4F81BD',
                'border': 1,
                'align': 'center',
                'valign': 'vcenter'
            })

            # 应用表头样式
            for col_num, value in enumerate(df.columns.values):
                worksheet.write(0, col_num, value, header_format)

            # 自动调整列宽
            for idx, col in enumerate(df.columns):
                max_len = max(
                    df[col].astype(str).str.len().max(),  # 内容最大长度
                    len(str(col)) + 2                     # 列名长度+缓冲
                )
                worksheet.set_column(idx, idx, min(max_len, 50))  # 限制最大宽度

        # ========== 4. 返回文件响应 ==========
        return FileResponse(
            path=temp_path,
            filename=file_name,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"数据导出失败: {str(e)}")
