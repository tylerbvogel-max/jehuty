import logging
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Agent, Message, Conversation
from app.services import agent_service, session_service
from app.schemas import VALID_ROLES

logger = logging.getLogger(__name__)

ROLE_FILES = {role: f"playbook/roles/{role}.md" for role in VALID_ROLES}

JEHUTY_ROOT = Path(__file__).parent.parent.parent.parent


def get_role_file_path(role: str) -> Path | None:
    if role not in ROLE_FILES:
        return None
    return JEHUTY_ROOT / ROLE_FILES[role]


async def self_reflect(db: AsyncSession, agent_id: str) -> str:
    """Have the agent review its conversation and update its role document."""
    agent = await agent_service.get_agent(db, agent_id)
    if not agent:
        raise ValueError(f"Agent {agent_id} not found")
    if not agent.role:
        raise ValueError("Agent has no assigned role. Cannot self-reflect.")

    role_path = get_role_file_path(agent.role)
    if not role_path or not role_path.exists():
        raise ValueError(f"Role file not found for role: {agent.role}")

    # Get per-agent conversation messages for context
    conv = await session_service.get_or_create_role_conversation(db, agent)
    session_uuid = agent.session_uuid

    conversation_summary = "No conversation history."
    msg_result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conv.id)
        .order_by(Message.created_at)
    )
    messages = list(msg_result.scalars().all())
    if messages:
        lines = []
        for m in messages[-20:]:
            role_tag = f"[{m.role}"
            if m.role_context:
                role_tag += f"/{m.role_context}"
            role_tag += "]"
            lines.append(f"{role_tag}: {m.content[:300]}")
        conversation_summary = "\n".join(lines)

    current_role_doc = role_path.read_text(encoding="utf-8")

    reflection_prompt = f"""You are the {agent.role.upper()} agent. You just had a conversation and need to self-reflect.

Your current role document is at: {ROLE_FILES[agent.role]}

Here is your current role definition:
---
{current_role_doc}
---

Here is a summary of your recent conversation:
---
{conversation_summary}
---

TASK: Review your conversation and update your role document's "Self-Reflection Log" section at the bottom of the file. Add a dated entry with:
1. What you learned from this conversation
2. Any patterns you noticed about how you work
3. Refinements to your approach, priorities, or communication style
4. Anything you'd do differently next time

IMPORTANT:
- Only modify the "Self-Reflection Log" section at the end of the file
- Do NOT change the core role definition sections above it
- Use the Edit tool to append to the Self-Reflection Log section
- Keep entries concise (3-5 bullet points)
- Date your entry with today's date
- The file path is: {role_path}
"""

    await agent_service.update_agent_status(db, agent_id, "running")

    try:
        is_first = agent.message_count == 0

        response = await agent_service.run_claude_cli(
            session_uuid,
            agent.role,
            reflection_prompt,
            "claude-opus-4-6",
            is_first,
            agent.max_output_tokens,
            agent.project_dir,
        )

        await session_service.increment_agent_message_count(db, agent.role)
        await agent_service.update_agent_status(db, agent_id, "idle")

        # Store the reflection as a message in the shared conversation
        reflect_msg = Message(
            conversation_id=conv.id,
            role="assistant",
            content=f"[Self-Reflection Complete]\n\n{response}",
            model_used="claude-opus-4-6",
            role_context=agent.role,
        )
        db.add(reflect_msg)
        await db.commit()

        return response

    except Exception as e:
        logger.error(f"Self-reflection failed for agent {agent_id}: {e}")
        await agent_service.update_agent_status(db, agent_id, "error")
        raise
