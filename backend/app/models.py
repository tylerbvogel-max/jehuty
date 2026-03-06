import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, Integer, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


def new_uuid():
    return str(uuid.uuid4())


class SharedSession(Base):
    """Singleton holding the shared CLI session UUID for all roles."""
    __tablename__ = "shared_session"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    session_uuid: Mapped[str] = mapped_column(String(36), default=new_uuid)
    message_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Agent(Base):
    """Role config — each agent owns its own CLI session."""
    __tablename__ = "agents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(20), default="idle")  # idle, running, error, completed, dismissed
    model_tier: Mapped[str] = mapped_column(String(50), default="opus")  # legacy column, kept for DB compat
    model_id: Mapped[str] = mapped_column(String(80), default="claude-opus-4-6")  # full model ID from MODEL_INFO
    role: Mapped[str | None] = mapped_column(String(50), nullable=True)  # ceo, cto, pm, engineer, etc.
    project_dir: Mapped[str | None] = mapped_column(String(500), nullable=True)
    max_output_tokens: Mapped[int] = mapped_column(Integer, default=0)  # 0 = unlimited
    session_uuid: Mapped[str] = mapped_column(String(36), default=new_uuid)
    message_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    conversations: Mapped[list["Conversation"]] = relationship(back_populates="agent", cascade="all, delete-orphan")


class Conversation(Base):
    __tablename__ = "conversations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    agent_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("agents.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(255), default="New Conversation")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    archived_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    synopsis: Mapped[str | None] = mapped_column(Text, nullable=True)

    agent: Mapped["Agent | None"] = relationship(back_populates="conversations")
    messages: Mapped[list["Message"]] = relationship(back_populates="conversation", cascade="all, delete-orphan")


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    conversation_id: Mapped[str] = mapped_column(String(36), ForeignKey("conversations.id"))
    role: Mapped[str] = mapped_column(String(20))  # user, assistant
    content: Mapped[str] = mapped_column(Text)
    model_used: Mapped[str | None] = mapped_column(String(50), nullable=True)
    from_agent_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    triggered_by: Mapped[int | None] = mapped_column(Integer, nullable=True)
    role_context: Mapped[str | None] = mapped_column(String(50), nullable=True)  # which role perspective was active
    thinking_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    input_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    output_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cache_read_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cache_creation_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    conversation: Mapped["Conversation"] = relationship(back_populates="messages")


class ArchivedConversation(Base):
    __tablename__ = "archived_conversations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    original_conversation_id: Mapped[str] = mapped_column(String(36))
    agent_id: Mapped[str] = mapped_column(String(36))
    title: Mapped[str] = mapped_column(String(255))
    summary_markdown: Mapped[str] = mapped_column(Text)
    message_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    archived_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    path: Mapped[str] = mapped_column(String(500), unique=True)
    name: Mapped[str] = mapped_column(String(255))
    last_used: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text, default="")
    ticket_type: Mapped[str] = mapped_column(String(30), default="request")  # request, decision, bug, blocker, review
    priority: Mapped[str] = mapped_column(String(20), default="medium")  # critical, high, medium, low
    status: Mapped[str] = mapped_column(String(20), default="open")  # open, in_review, resolved, closed
    from_role: Mapped[str | None] = mapped_column(String(50), nullable=True)
    to_role: Mapped[str | None] = mapped_column(String(50), nullable=True)
    resolution: Mapped[str | None] = mapped_column(Text, nullable=True)
    action_spec: Mapped[str | None] = mapped_column(Text, nullable=True)
    spec_status: Mapped[str | None] = mapped_column(String(20), nullable=True)
    # spec_status values: generating, ready, approved, executing, executed, rejected
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    tagged_roles: Mapped[list["TicketTaggedRole"]] = relationship(back_populates="ticket", cascade="all, delete-orphan")
    comments: Mapped[list["TicketComment"]] = relationship(back_populates="ticket", cascade="all, delete-orphan")
    activities: Mapped[list["TicketActivity"]] = relationship(back_populates="ticket", cascade="all, delete-orphan")


class TicketTaggedRole(Base):
    __tablename__ = "ticket_tagged_roles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    ticket_id: Mapped[str] = mapped_column(String(36), ForeignKey("tickets.id"))
    role: Mapped[str] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    ticket: Mapped["Ticket"] = relationship(back_populates="tagged_roles")


class TicketComment(Base):
    __tablename__ = "ticket_comments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    ticket_id: Mapped[str] = mapped_column(String(36), ForeignKey("tickets.id"))
    from_role: Mapped[str | None] = mapped_column(String(50), nullable=True)  # null = user/system comment
    content: Mapped[str] = mapped_column(Text)
    debate_round: Mapped[int | None] = mapped_column(Integer, nullable=True)  # which debate round (0-indexed)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    ticket: Mapped["Ticket"] = relationship(back_populates="comments")


class TicketActivity(Base):
    __tablename__ = "ticket_activities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    ticket_id: Mapped[str] = mapped_column(String(36), ForeignKey("tickets.id"))
    action_type: Mapped[str] = mapped_column(String(30))  # created, status_changed, assigned, tagged, commented, etc.
    actor_role: Mapped[str | None] = mapped_column(String(50), nullable=True)  # null = user/system
    old_value: Mapped[str | None] = mapped_column(String(255), nullable=True)
    new_value: Mapped[str | None] = mapped_column(String(255), nullable=True)
    detail: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    ticket: Mapped["Ticket"] = relationship(back_populates="activities")


class SamOpportunity(Base):
    """SAM.gov contract opportunity tracked by the Opportunity Radar."""
    __tablename__ = "sam_opportunities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    notice_id: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(500))
    solicitation_number: Mapped[str | None] = mapped_column(String(200), nullable=True)
    department: Mapped[str | None] = mapped_column(String(255), nullable=True)
    agency: Mapped[str | None] = mapped_column(String(255), nullable=True)
    office: Mapped[str | None] = mapped_column(String(255), nullable=True)
    naics_code: Mapped[str | None] = mapped_column(String(10), nullable=True)
    set_aside: Mapped[str | None] = mapped_column(String(30), nullable=True)
    notice_type: Mapped[str | None] = mapped_column(String(30), nullable=True)
    posted_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    response_deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    place_of_performance: Mapped[str | None] = mapped_column(String(500), nullable=True)
    contact_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    contact_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    contact_phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    active: Mapped[bool] = mapped_column(default=True)
    first_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    last_synced_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class SkillUsage(Base):
    __tablename__ = "skill_usage"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    role_key: Mapped[str] = mapped_column(String(50))
    context_type: Mapped[str] = mapped_column(String(30))  # direct_chat, debate, notification, growth_review
    context_id: Mapped[str | None] = mapped_column(String(36), nullable=True)  # ticket_id if applicable
    model_used: Mapped[str | None] = mapped_column(String(50), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


# ---------------------------------------------------------------------------
# Neuron Graph — Biomimetic context management
# ---------------------------------------------------------------------------

class Neuron(Base):
    """A node in the neuron graph — from domain (layer 0) to leaf (layer 3+)."""
    __tablename__ = "neurons"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    parent_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("neurons.id"), nullable=True)
    layer: Mapped[int] = mapped_column(Integer)  # 0=domain, 1=skillset, 2=task, 3+=leaf
    node_type: Mapped[str] = mapped_column(String(20))  # domain, skillset, task, leaf
    label: Mapped[str] = mapped_column(String(255))
    content: Mapped[str | None] = mapped_column(Text, nullable=True)  # 200-500 tokens for leaves
    summary: Mapped[str | None] = mapped_column(String(500), nullable=True)
    skill_origin: Mapped[str | None] = mapped_column(String(100), nullable=True)  # which SKILL.md
    invocations: Mapped[int] = mapped_column(Integer, default=0)
    avg_utility: Mapped[float] = mapped_column(Float, default=0.5)
    is_active: Mapped[bool] = mapped_column(default=True)  # False = pruned/archived
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    children: Mapped[list["Neuron"]] = relationship("Neuron", back_populates="parent", cascade="all, delete-orphan")
    parent: Mapped["Neuron | None"] = relationship("Neuron", back_populates="children", remote_side=[id])
    firings: Mapped[list["NeuronFiring"]] = relationship(back_populates="neuron", cascade="all, delete-orphan")


class NeuronEdge(Base):
    """Co-firing relationship between two neurons (associative link)."""
    __tablename__ = "neuron_edges"

    source_id: Mapped[str] = mapped_column(String(36), ForeignKey("neurons.id"), primary_key=True)
    target_id: Mapped[str] = mapped_column(String(36), ForeignKey("neurons.id"), primary_key=True)
    co_fire_count: Mapped[int] = mapped_column(Integer, default=0)
    weight: Mapped[float] = mapped_column(Float, default=0.0)


class NeuronFiring(Base):
    """Record of a neuron activation — the memory trace."""
    __tablename__ = "neuron_firings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    neuron_id: Mapped[str] = mapped_column(String(36), ForeignKey("neurons.id"), index=True)
    session_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    context_type: Mapped[str] = mapped_column(String(30))  # direct_chat, debate, etc.
    task_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    outcome: Mapped[float] = mapped_column(Float, default=0.5)  # 0.0-1.0 utility signal
    global_token_offset: Mapped[int] = mapped_column(Integer, default=0, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    neuron: Mapped["Neuron"] = relationship(back_populates="firings")


class NeuronSystemState(Base):
    """Singleton for global neuron graph state — token counter, consolidation tracking."""
    __tablename__ = "neuron_system_state"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    global_token_counter: Mapped[int] = mapped_column(Integer, default=0)
    last_consolidation_at: Mapped[int] = mapped_column(Integer, default=0)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


# ---------------------------------------------------------------------------
# Benchmark System
# ---------------------------------------------------------------------------

class BenchmarkRun(Base):
    """A benchmark run comprising multiple test cases across contestants."""
    __tablename__ = "benchmark_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending, running, complete, failed
    suite_file: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    results: Mapped[list["BenchmarkResult"]] = relationship(back_populates="run", cascade="all, delete-orphan")


class BenchmarkResult(Base):
    """Individual test result for one test case + one contestant."""
    __tablename__ = "benchmark_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    run_id: Mapped[str] = mapped_column(String(36), ForeignKey("benchmark_runs.id"))
    test_case_id: Mapped[str] = mapped_column(String(100))
    contestant: Mapped[str] = mapped_column(String(50))  # bare_opus, legacy_opus, rag_haiku
    prompt: Mapped[str] = mapped_column(Text)
    response: Mapped[str | None] = mapped_column(Text, nullable=True)
    system_prompt_used: Mapped[str | None] = mapped_column(Text, nullable=True)
    input_tokens: Mapped[int] = mapped_column(Integer, default=0)
    output_tokens: Mapped[int] = mapped_column(Integer, default=0)
    cache_read_tokens: Mapped[int] = mapped_column(Integer, default=0)
    quality_score: Mapped[float | None] = mapped_column(Float, nullable=True)  # 0-10
    relevance_score: Mapped[float | None] = mapped_column(Float, nullable=True)  # 0-10
    completeness_score: Mapped[float | None] = mapped_column(Float, nullable=True)  # 0-10
    judge_reasoning: Mapped[str | None] = mapped_column(Text, nullable=True)
    response_time_ms: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    run: Mapped["BenchmarkRun"] = relationship(back_populates="results")
