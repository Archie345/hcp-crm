import json
from langchain_core.tools import tool
from app.db.session import SessionLocal
from app.schemas.schemas import LogInteractionInput, EditInteractionInput
from app.services import interactions as svc
from app.agent.llm import get_fast_llm, get_smart_llm


@tool
def log_interaction(raw_input: str) -> str:
    """Log a new HCP interaction. raw_input is a JSON string matching LogInteractionInput,
    or free text (will be parsed by the LLM into structured fields)."""
    db = SessionLocal()
    try:
        try:
            payload = json.loads(raw_input)
            data = LogInteractionInput(**payload)
            summary = payload.get("summary", "")
        except json.JSONDecodeError:
            llm = get_fast_llm()
            extraction_prompt = f"""Extract structured HCP interaction data as JSON with keys:
hcp_name_raw, interaction_type (visit/call/email/virtual), date (YYYY-MM-DD, use today if unspecified),
products_discussed (list of {{product_name, sentiment, samples_given, notes}}),
key_discussion_points, follow_up_required (bool), follow_up_notes.
Return ONLY valid JSON, no explanation.

Text: {raw_input}"""
            result = llm.invoke(extraction_prompt)
            payload = json.loads(result.content)
            data = LogInteractionInput(**payload, source="chat")
            summary_llm = get_fast_llm()
            summary = summary_llm.invoke(
                f"Summarize this HCP interaction in 1-2 sentences: {raw_input}"
            ).content

        interaction = svc.create_interaction(db, data, summary=summary)
        return json.dumps(
            {
                "status": "success",
                "interaction_id": interaction.id,
                "summary": summary,
            }
        )
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)})
    finally:
        db.close()


@tool
def edit_interaction(interaction_id: int, patch_json: str, reason: str = "") -> str:
    """Edit an existing interaction. patch_json is a JSON string of fields to update."""
    db = SessionLocal()
    try:
        patch = json.loads(patch_json)
        data = EditInteractionInput(interaction_id=interaction_id, patch=patch, reason=reason)
        interaction = svc.edit_interaction(db, data)
        return json.dumps({"status": "success", "interaction_id": interaction.id})
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)})
    finally:
        db.close()


@tool
def fetch_hcp_profile(hcp_id: int) -> str:
    """Fetch an HCP's profile and last 5 interactions."""
    db = SessionLocal()
    try:
        hcp, recent = svc.get_hcp_profile(db, hcp_id)
        if not hcp:
            return json.dumps({"status": "error", "message": "HCP not found"})
        return json.dumps(
            {
                "status": "success",
                "hcp": {
                    "id": hcp.id,
                    "name": hcp.name,
                    "specialty": hcp.specialty,
                    "tier": hcp.tier,
                },
                "recent_interactions": [
                    {"id": i.id, "date": str(i.interaction_date), "summary": i.summary}
                    for i in recent
                ],
            }
        )
    finally:
        db.close()


@tool
def suggest_next_best_action(hcp_id: int, last_interaction_summary: str) -> str:
    """Suggest the rep's next best action for this HCP based on history."""
    llm = get_smart_llm()
    result = llm.invoke(
        f"""You are a pharma sales enablement assistant. Given this HCP's last interaction summary,
suggest ONE concrete next best action for the rep (e.g. send material, schedule follow-up, escalate to MSL).
Summary: {last_interaction_summary}
Respond in 1-2 sentences."""
    )
    return json.dumps({"status": "success", "suggestion": result.content})


@tool
def schedule_follow_up(interaction_id: int, due_date: str, task_note: str) -> str:
    """Create a follow-up task tied to an interaction. due_date should be YYYY-MM-DD."""
    db = SessionLocal()
    try:
        from app.models.models import FollowUp

        f = FollowUp(interaction_id=interaction_id, due_date=due_date, task_note=task_note)
        db.add(f)
        db.commit()
        db.refresh(f)
        return json.dumps({"status": "success", "follow_up_id": f.id})
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)})
    finally:
        db.close()


@tool
def compliance_flag_check(text: str) -> str:
    """Check interaction text for compliance risks (off-label claims, adverse events)."""
    llm = get_fast_llm()
    result = llm.invoke(
        f"""Review this pharma rep's interaction notes for compliance risks: off-label drug claims,
adverse event mentions, or improper promotional statements.
Return ONLY JSON: {{"flagged": bool, "reason": str, "severity": "low"|"medium"|"high"}}

Text: {text}"""
    )
    return result.content


ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    fetch_hcp_profile,
    suggest_next_best_action,
    schedule_follow_up,
    compliance_flag_check,
]
