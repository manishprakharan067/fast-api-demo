from sqlalchemy.orm import Session


def save(db: Session, obj: any):
    try:
        db.commit()
        db.refresh(obj)
        return obj
    except:
        db.rollback()
        raise
