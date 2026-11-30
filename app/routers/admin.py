from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Task, User
from app.schemas import UserOut
from app.security import require_admin

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])


@router.get("/users", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db)) -> list[User]:
    return list(db.scalars(select(User).order_by(User.id)))


@router.get("/stats")
def stats(db: Session = Depends(get_db)) -> dict:
    rows = db.execute(select(Task.status, func.count()).group_by(Task.status)).all()
    return {
        "users": db.scalar(select(func.count()).select_from(User)),
        "tasks_by_status": {row[0].value: row[1] for row in rows},
    }
