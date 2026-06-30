from sqlalchemy.orm import Session

from app.schemas import Post


class PostRepository:
    def create(self, db: Session, post: Post):
        db.add(post)
        db.commit()
        db.refresh(post)
        return post

    def update(self, db, post):
        db.commit()
        db.refresh(post)
        return post
