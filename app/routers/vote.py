from ..utils.oauth2 import get_current_user

from ..schemas import (
    VoteCreate,
)
from fastapi import Depends, APIRouter, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
import app.models as models
from ..utils.db_utils import save


router = APIRouter(prefix="/vote", tags=["Vote"])


@router.post("/", status_code=status.HTTP_201_CREATED)
def vote(
    vote: VoteCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    # Check if the posts exits
    post = db.query(models.Post).filter(models.Post.id == vote.post_id).first()

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )

    # Check whether the user has already voted
    found_vote = (
        db.query(models.Vote)
        .filter(
            models.Vote.user_id == current_user.id, models.Vote.post_id == vote.post_id
        )
        .first()
    )

    # check if from front end what is the action
    if vote.dir == 1:
        if found_vote:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="You have already liked this post.",
            )
        new_vote = models.Vote(user_id=current_user.id, post_id=vote.post_id)
        db.add(new_vote)
        save(db=db, obj=new_vote)
        return {"message": "Post liked"}

    else:
        if not found_vote:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Vote does not exits",
            )
        db.delete(found_vote)
        save(db=db, obj=new_vote)
        return {"message": "Vote removed"}
