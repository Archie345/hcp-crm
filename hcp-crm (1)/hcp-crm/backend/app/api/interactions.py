from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.schemas import LogInteractionInput, EditInteractionInput
from app.services import interactions as svc
from app.models.models import Interaction

router = APIRouter()


@router.post("")
def create(data: LogInteractionInput, db: Session = Depends(get_db)):
    interaction = svc.create_interaction(db, data)
    return {"id": interaction.id, "summary": interaction.summary}


@router.get("/{interaction_id}")
def read(interaction_id: int, db: Session = Depends(get_db)):
    return db.query(Interaction).filter(Interaction.id == interaction_id).first()


@router.patch("/{interaction_id}")
def edit(interaction_id: int, patch: dict, db: Session = Depends(get_db)):
    data = EditInteractionInput(interaction_id=interaction_id, patch=patch)
    interaction = svc.edit_interaction(db, data)
    return {"id": interaction.id}
