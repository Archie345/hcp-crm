import json
from sqlalchemy.orm import Session
from app.models.models import Interaction, InteractionProduct, FollowUp, HCP, AuditLog
from app.schemas.schemas import LogInteractionInput, EditInteractionInput


def resolve_hcp(db: Session, hcp_id, hcp_name_raw):
    if hcp_id:
        return db.query(HCP).filter(HCP.id == hcp_id).first()
    if hcp_name_raw:
        return db.query(HCP).filter(HCP.name.ilike(f"%{hcp_name_raw}%")).first()
    return None


def create_interaction(db: Session, data: LogInteractionInput, summary: str = ""):
    hcp = resolve_hcp(db, data.hcp_id, data.hcp_name_raw)
    if not hcp:
        raise ValueError("HCP could not be resolved")

    interaction = Interaction(
        hcp_id=hcp.id,
        rep_id=data.rep_id,
        interaction_type=data.interaction_type,
        interaction_date=data.date,
        key_discussion_points=data.key_discussion_points,
        summary=summary,
        source=data.source,
    )
    db.add(interaction)
    db.flush()

    for p in data.products_discussed:
        db.add(
            InteractionProduct(
                interaction_id=interaction.id,
                product_name=p.product_name,
                sentiment=p.sentiment,
                samples_given=p.samples_given,
                notes=p.notes,
            )
        )

    if data.follow_up_required:
        db.add(
            FollowUp(
                interaction_id=interaction.id,
                due_date=data.date,
                task_note=data.follow_up_notes or "Follow up",
            )
        )

    db.commit()
    db.refresh(interaction)
    return interaction


def edit_interaction(db: Session, data: EditInteractionInput, editor_id: int = 1):
    interaction = db.query(Interaction).filter(Interaction.id == data.interaction_id).first()
    if not interaction:
        raise ValueError("Interaction not found")

    old_value = {
        "key_discussion_points": interaction.key_discussion_points,
        "interaction_type": interaction.interaction_type,
    }

    for k, v in data.patch.items():
        if hasattr(interaction, k):
            setattr(interaction, k, v)

    db.add(
        AuditLog(
            interaction_id=interaction.id,
            edited_by=editor_id,
            old_value=json.dumps(old_value),
            new_value=json.dumps(data.patch),
            reason=data.reason,
        )
    )

    db.commit()
    db.refresh(interaction)
    return interaction


def get_hcp_profile(db: Session, hcp_id: int):
    hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
    interactions = (
        db.query(Interaction)
        .filter(Interaction.hcp_id == hcp_id)
        .order_by(Interaction.interaction_date.desc())
        .limit(5)
        .all()
    )
    return hcp, interactions
