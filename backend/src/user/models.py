import sqlalchemy as sa
from sqlalchemy.orm import relationship

from src.models.base import Base, BaseModel


class User(BaseModel):
    __tablename__ = "user"
    id = sa.Column(sa.BigInteger, primary_key=True, autoincrement=True)
    username = sa.Column(sa.String(50), nullable=False, unique=True)
    password = sa.Column(sa.String(128), nullable=False)
    phone = sa.Column(sa.String(11), default="")
    email = sa.Column(sa.String(50), default="")
    is_active = sa.Column(sa.Boolean, default=True)
    is_superuser = sa.Column(sa.Boolean, default=False)
    last_login = sa.Column(sa.DateTime)

    role_id = sa.Column(sa.BigInteger, sa.ForeignKey("role.id", ondelete="RESTRICT"), comment="角色ID")
    role = relationship("Role", backref="user_set")

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username})>"


role_permission_table = sa.Table(
    "role_permission",
    Base.metadata,
    sa.Column("role_id", sa.ForeignKey("role.id"), primary_key=True),
    sa.Column("permission_id", sa.ForeignKey("permission.id"), primary_key=True)
)


class Role(BaseModel):
    __tablename__ = "role"
    id = sa.Column(sa.BigInteger, primary_key=True, autoincrement=True)
    name = sa.Column(sa.String(50), nullable=False, comment="角色名称")

    permission_set = relationship("Permission", secondary=role_permission_table, back_populates="role_set")

    def __repr__(self):
        return f"<Role(id={self.id}, name={self.name})>"


class Permission(BaseModel):
    __tablename__ = "permission"
    id = sa.Column(sa.BigInteger, primary_key=True, autoincrement=True)
    name = sa.Column(sa.String(50), nullable=False, comment="权限名称")
    url = sa.Column(sa.String(200), nullable=False, comment="权限URL")

    role_set = relationship("Role", secondary=role_permission_table, back_populates="permission_set")

    def __repr__(self):
        return f"<Permission(id={self.id}, name={self.name}, url={self.url})>"
