import logging
from datetime import datetime, timezone, timedelta
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import async_session
from app.models import Conversation, Message, ArchivedConversation

logger = logging.getLogger(__name__)


def generate_summary(title: str, messages: list[Message]) -> str:
    """Generate a markdown summary of a conversation."""
    lines = [f"# {title}", "", f"**Messages:** {len(messages)}", ""]

    for msg in messages:
        role = "User" if msg.role == "user" else "Assistant"
        model_tag = f" [{msg.model_used}]" if msg.model_used else ""
        content = msg.content[:500]
        if len(msg.content) > 500:
            content += "..."
        lines.append(f"### {role}{model_tag}")
        lines.append(f"_{msg.created_at.strftime('%Y-%m-%d %H:%M')}_")
        lines.append("")
        lines.append(content)
        lines.append("")

    return "\n".join(lines)


async def archive_old_conversations():
    """Archive conversations older than archive_days."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=settings.archive_days)

    async with async_session() as db:
        result = await db.execute(
            select(Conversation)
            .where(
                Conversation.archived_at.is_(None),
                Conversation.created_at < cutoff,
            )
        )
        conversations = result.scalars().all()

        if not conversations:
            logger.info("No conversations to archive.")
            return 0

        count = 0
        for conv in conversations:
            msg_result = await db.execute(
                select(Message)
                .where(Message.conversation_id == conv.id)
                .order_by(Message.created_at)
            )
            messages = list(msg_result.scalars().all())

            summary = generate_summary(conv.title, messages)

            archived = ArchivedConversation(
                original_conversation_id=conv.id,
                agent_id=conv.agent_id,
                title=conv.title,
                summary_markdown=summary,
                message_count=len(messages),
                created_at=conv.created_at,
            )
            db.add(archived)

            # Delete messages
            await db.execute(
                delete(Message).where(Message.conversation_id == conv.id)
            )

            conv.archived_at = datetime.now(timezone.utc)
            count += 1

        await db.commit()
        logger.info(f"Archived {count} conversations.")
        return count


async def get_archives(db: AsyncSession) -> list[ArchivedConversation]:
    result = await db.execute(
        select(ArchivedConversation).order_by(ArchivedConversation.archived_at.desc())
    )
    return list(result.scalars().all())


async def get_archive(db: AsyncSession, archive_id: str) -> ArchivedConversation | None:
    return await db.get(ArchivedConversation, archive_id)
