from sqlalchemy import asc, desc
from sqlalchemy.orm import Query

from app import models


def apply_post_filters(
    query: Query,
    *,
    owner_id: int | None = None,
    search: str = "",
    published: bool | None = None,
    page: int = 1,
    limit: int = 10,
    sort_by: str = "created_at",
    order: str = "desc",
) -> Query:
    if owner_id is not None:
        query = query.filter(models.Post.owner_id == owner_id)

    if search:
        query = query.filter(models.Post.title.contains(search))

    if published is not None:
        query = query.filter(models.Post.published == published)

    # Allowed sort columns
    allowed_sort_fields = {
        "id": models.Post.id,
        "title": models.Post.title,
        "created_at": models.Post.created_at,
        "updated_at": models.Post.updated_at,
    }

    sort_column = allowed_sort_fields.get(sort_by, models.Post.created_at)

    if order.lower() == "asc":
        query = query.order_by(asc(sort_column))
    else:
        query = query.order_by(desc(sort_column))

    skip = (page - 1) * limit
    query = query.offset(skip).limit(limit)

    return query
