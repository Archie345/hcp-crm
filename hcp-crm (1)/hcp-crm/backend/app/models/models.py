from sqlalchemy import Column, Integer, String, Date, Text, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import relationship
from app.db.session import Base


class Rep(Base):
    __tablename__ = "reps"
    id = Column(Integer, primary_key=True)
    name = Column(String(120))
    email = Column(String(160), unique=True)
    territory = Column(String(120))


class HCP(Base):
    __tablename__ = "hcps"
    id = Column(Integer, primary_key=True)
    name = Column(String(160), nullable=False)
    specialty = Column(String(120))
    tier = Column(String(20))
    hospital_affiliation = Column(String(200))
    phone = Column(String(40))
    email = Column(String(160))


class Interaction(Base):
    __tablename__ = "interactions"
    id = Column(Integer, primary_key=True)
    hcp_id = Column(Integer, ForeignKey("hcps.id"))
    rep_id = Column(Integer, ForeignKey("reps.id"))
    interaction_type = Column(String(20))
    interaction_date = Column(Date)
    key_discussion_points = Column(Text)
    summary = Column(Text)
    source = Column(String(10))
    compliance_review_status = Column(String(20), default="none")
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    products = relationship(
        "InteractionProduct", cascade="all, delete-orphan"
    )
    follow_ups = relationship(
        "FollowUp", cascade="all, delete-orphan"
    )


class InteractionProduct(Base):
    __tablename__ = "interaction_products"
    id = Column(Integer, primary_key=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id", ondelete="CASCADE"))
    product_name = Column(String(120))
    sentiment = Column(String(20))
    samples_given = Column(Integer, default=0)
    notes = Column(Text)


class FollowUp(Base):
    __tablename__ = "follow_ups"
    id = Column(Integer, primary_key=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id", ondelete="CASCADE"))
    due_date = Column(Date)
    task_note = Column(Text)
    status = Column(String(20), default="open")


class AuditLog(Base):
    __tablename__ = "interaction_audit_log"
    id = Column(Integer, primary_key=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"))
    edited_by = Column(Integer, ForeignKey("reps.id"))
    old_value = Column(Text)
    new_value = Column(Text)
    reason = Column(Text)
    edited_at = Column(TIMESTAMP, server_default=func.now())
