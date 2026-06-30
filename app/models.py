from sqlalchemy import (
    Boolean,
    Column,
    ForeignKey,
    Integer,
    String,
    DateTime,
    func,
    text,
    Index,
    Enum,
)
from sqlalchemy.orm import DeclarativeBase, relationship

from app.user_role import UserRole


class Base(DeclarativeBase):
    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    content = Column(String, nullable=False)
    published = Column(
        Boolean, nullable=False, default=False, server_default=text("false")
    )
    owner_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    owner = relationship("User", back_populates="posts")
    likes = relationship("Vote", back_populates="post")

    __table_args__ = (Index("idx_title_published", "title", "content"),)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String, nullable=False, unique=True, index=True)
    username = Column(String, nullable=False, unique=True, index=True)
    phone = Column(String, index=True)
    password_hash = Column(String, nullable=False)
    is_active = Column(Boolean, nullable=False, server_default=text("true"))
    is_verified = Column(Boolean, nullable=False, server_default=text("false"))
    role = Column(
        Enum(UserRole),
        nullable=False,
        default=UserRole.USER,
    )
    posts = relationship("Post", back_populates="owner")
    likes = relationship("Vote", back_populates="user")


class Vote(Base):
    __tablename__ = "votes"

    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    post_id = Column(
        Integer, ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True
    )

    user = relationship("User", back_populates="likes")
    post = relationship("Post", back_populates="likes")


# Easy rule to remember

# Always write your Column like this:

# Column(
#     DataType,
#     Constraint1,
#     Constraint2,
#     keyword=value,
#     keyword=value
# )
