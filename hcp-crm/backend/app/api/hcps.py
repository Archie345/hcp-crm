from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.models import HCP
from app.services import interactions as svc

router = APIRouter()


@router.get("")
def search(query: str = "", db: Session = Depends(get_db)):
    q = db.query(HCP)
    if query:
        q = q.filter(HCP.name.ilike(f"%{query}%"))
    return q.limit(10).all()


@router.get("/{hcp_id}/profile")
def profile(hcp_id: int, db: Session = Depends(get_db)):
    hcp, recent = svc.get_hcp_profile(db, hcp_id)
    return {
        "hcp": hcp,
        "recent_interactions": [{"id": i.id, "summary": i.summary} for i in recent],
    }
