from sqlalchemy import func

from app.schemas import (
    PostCreate,
    PostPatch,
    PostResponse,
    PostUpdate,
    PostWithoutOwner,
    PostWithVotedNonVotedUser,
)
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.user_role import UserRole


from ..utils.oauth2 import get_current_user


from ..database import get_db
from ..utils.db_utils import save
import app.models as models


router = APIRouter(
    prefix="/posts", tags=["Posts"], dependencies=[Depends(get_current_user)]
)


@router.get("/me", response_model=list[PostWithoutOwner])
def get_my_posts(
    db: Session = Depends(get_db),
    owner_id: int | None = None,
    search: str | None = None,
    current_user: models.User = Depends(get_current_user),
):
    # posts = db.query(models.Post).filter(models.Post.owner_id == current_user.id).all()
    if owner_id is not None:
        posts = db.query(models.Post).filter(models.Post.owner_id == owner_id).all()

    if search is not None:
        posts = db.query(models.Post).filter(models.Post.title.contains(search)).all()

    return posts


@router.get("/", response_model=list[PostResponse])
def get_posts(db: Session = Depends(get_db)):
    return db.query(models.Post).all()


# , response_model=list[PostWithVotedNonVotedUser]
@router.get("/post_with_voted_users", response_model=list[PostWithVotedNonVotedUser])
def get_posts_by_user(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    # posts = (
    #     db.query(
    #         models.Post, models.User.username, models.User.email, models.Vote.user_id
    #     )
    #     .join(models.User, models.Post.owner_id == models.User.id)
    #     .outerjoin(
    #         models.Vote,
    #         (models.Vote.post_id == models.Post.id),
    #         # & (models.Vote.user_id == models.User.id),
    #     )
    #     .all()
    # )

    posts = (
        db.query(
            models.Post,
            models.User.username,
            models.User.email,
            func.count(models.Vote.user_id).label("likes"),
        )
        .join(models.User, models.Post.owner_id == models.User.id)
        .outerjoin(models.Vote, models.Vote.post_id == models.Post.id)
        .group_by(models.Post.id, models.User.id)
        .all()
    )

    liked_users = (
        db.query(
            models.Vote.post_id, models.User.id, models.User.username, models.User.email
        )
        .join(models.User, models.Vote.user_id == models.User.id)
        .all()
    )

    # for row in liked_users:
    #     print(row)
    liked_by_map = {}

    for post_id, user_id, username, email in liked_users:
        if post_id not in liked_by_map:
            liked_by_map[post_id] = []

        liked_by_map[post_id].append(
            {"id": user_id, "username": username, "email": email}
        )

    response = []
    for post, username, email, likes in posts:
        response.append(
            {
                "id": post.id,
                "title": post.title,
                "content": post.content,
                "owner": {
                    "username": username,
                    "email": email,
                },
                "likes": likes,
                "liked_by": liked_by_map.get(post.id, []),
            }
        )

    return response


@router.get("/{id}", response_model=PostResponse)
def get_post_by_id(
    id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    post = db.query(models.Post).filter(models.Post.id == id).first()
    # print(type(post))
    # print(post.id)
    # response = PostResponse.model_validate(post)
    # print(response)
    # if not post:
    #     return {"message": "No Post found"}
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    if post.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to access this post.",
        )
    return post


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=PostResponse)
def create_post(
    post: PostCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    new_post = models.Post(owner=current_user, **post.model_dump())
    # user = db.query(models.User).first()
    # response = schemas.OwnerResponse.model_validate(user)
    # print(response)
    db.add(new_post)

    # try:
    #     db.commit()  # save to postgres
    #     db.refresh(new_post)  # fetch auto generated values
    # except Exception as e:
    #     db.rollback()
    #     raise e
    save(db=db, obj=new_post)

    return new_post


@router.put("/{id}", response_model=PostResponse)
def update_post(id: int, post: PostUpdate, db: Session = Depends(get_db)):
    existing_post = db.query(models.Post).filter(models.Post.id == id).first()

    if existing_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )

    existing_post.title = post.title
    existing_post.content = post.content

    # try:
    #     db.commit()  # save to postgres
    #     db.refresh(existing_post)  # fetch auto generated values
    # except Exception as e:
    #     db.rollback()
    #     raise e
    save(db=db, obj=existing_post)

    return existing_post


@router.patch("/{id}", response_model=PostResponse)
def patch_post(id: int, post: PostPatch, db: Session = Depends(get_db)):
    existing_post = db.query(models.Post).filter(models.Post.id == id).first()

    if existing_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )

    if post.title is not None:
        existing_post.title = post.title

    if post.content is not None:
        existing_post.content = post.content

    try:
        db.commit()  # save to postgres
        db.refresh(existing_post)
    except Exception as e:
        db.rollback()
        raise e

    return existing_post


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: Session = Depends(get_db)):
    # existing_post = db.query(models.Post).filter(models.Post.id == id).first()

    # print("existing_post==", existing_post)

    # if existing_post is None:
    #     return {"message": "No Post Found"}

    # db.delete(existing_post)
    deleted_count = db.query(models.Post).filter(models.Post.id == id).delete()
    print("deleted_count", deleted_count)

    if deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="post not found"
        )

    try:
        db.commit()  # save to postgres
    except Exception as e:
        db.rollback()
        raise e
    # return {"message": "Product Deleted successfully"}
