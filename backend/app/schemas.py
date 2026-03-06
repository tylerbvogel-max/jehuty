from datetime import datetime
from pydantic import BaseModel

from app.roles import VALID_ROLES  # noqa: F401 — re-exported for backward compat


class RoleActivate(BaseModel):
    role: str
    model_id: str = "claude-opus-4-6"
    project_dir: str | None = None


class AgentUpdate(BaseModel):
    model_id: str | None = None
    max_output_tokens: int | None = None


class ModelInfoResponse(BaseModel):
    name: str
    category: str
    description: str
    input_cost: float
    output_cost: float
    context: str
    max_output: str


class AgentResponse(BaseModel):
    id: str
    name: str
    status: str
    model_id: str
    role: str | None
    project_dir: str | None
    max_output_tokens: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Chat schemas
class ChatMessage(BaseModel):
    content: str
    model_override: str | None = None  # bypass router: full model ID e.g. "claude-sonnet-4-6"
    retrieval_mode: str | None = None  # legacy, neuron, rag, auto (default: auto)


class MessageResponse(BaseModel):
    id: int
    conversation_id: str
    role: str
    content: str
    model_used: str | None
    from_agent_id: str | None = None
    triggered_by: int | None = None
    role_context: str | None = None
    thinking_text: str | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    cache_read_tokens: int | None = None
    cache_creation_tokens: int | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationResponse(BaseModel):
    id: str
    agent_id: str | None
    title: str
    created_at: datetime
    archived_at: datetime | None
    messages: list[MessageResponse] = []

    class Config:
        from_attributes = True


# Skill schemas
class RoleSkillsUpdate(BaseModel):
    skills: list[str]


# Router schemas
class ClassificationResult(BaseModel):
    action: str  # "handle" or "escalate"
    reason: str
    category: str


# Project schemas
class ProjectSelect(BaseModel):
    path: str


class ProjectContextFile(BaseModel):
    name: str
    path: str
    content: str


class ProjectContext(BaseModel):
    path: str
    name: str
    context_files: list[ProjectContextFile]


# Archive schemas
class ArchivedConversationResponse(BaseModel):
    id: str
    original_conversation_id: str
    agent_id: str
    title: str
    summary_markdown: str
    message_count: int
    created_at: datetime
    archived_at: datetime

    class Config:
        from_attributes = True


# Ticket schemas
VALID_TICKET_TYPES = ["request", "decision", "bug", "blocker", "review"]
VALID_PRIORITIES = ["critical", "high", "medium", "low"]
VALID_TICKET_STATUSES = ["open", "debating", "in_review", "resolved", "closed"]


class TicketCreate(BaseModel):
    title: str
    description: str = ""
    ticket_type: str = "request"
    priority: str = "medium"
    from_role: str | None = None
    to_role: str | None = None
    tagged_roles: list[str] = []


class TicketUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    ticket_type: str | None = None
    priority: str | None = None
    status: str | None = None
    from_role: str | None = None
    to_role: str | None = None
    resolution: str | None = None
    actor_role: str | None = None


class TicketTaggedRoleResponse(BaseModel):
    id: str
    role: str
    created_at: datetime

    class Config:
        from_attributes = True


class TicketCommentCreate(BaseModel):
    content: str
    from_role: str | None = None


class TicketCommentResponse(BaseModel):
    id: str
    ticket_id: str
    from_role: str | None
    content: str
    debate_round: int | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class TicketResponse(BaseModel):
    id: str
    title: str
    description: str
    ticket_type: str
    priority: str
    status: str
    from_role: str | None
    to_role: str | None
    resolution: str | None
    action_spec: str | None = None
    spec_status: str | None = None
    tagged_roles: list[TicketTaggedRoleResponse] = []
    comments: list[TicketCommentResponse] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TicketAddTag(BaseModel):
    role: str
    notify: bool = True


# Activity schemas
VALID_ACTIVITY_TYPES = [
    "created", "status_changed", "priority_changed", "type_changed",
    "assigned", "unassigned", "tagged", "untagged",
    "commented", "resolved", "closed", "reopened",
    "title_changed", "description_changed",
]


class TicketActivityResponse(BaseModel):
    id: str
    ticket_id: str
    action_type: str
    actor_role: str | None
    old_value: str | None
    new_value: str | None
    detail: str | None
    created_at: datetime
    ticket_title: str | None = None
    ticket_status: str | None = None

    class Config:
        from_attributes = True


# Neuron graph schemas
class NeuronResponse(BaseModel):
    id: str
    parent_id: str | None
    layer: int
    node_type: str
    label: str
    content: str | None
    summary: str | None
    skill_origin: str | None
    invocations: int
    avg_utility: float
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class NeuronUpdateRequest(BaseModel):
    label: str | None = None
    content: str | None = None
    summary: str | None = None


class NeuronStatsResponse(BaseModel):
    total_neurons: int
    active_neurons: int
    by_layer: dict[str, int]
    total_firings: int
    total_edges: int
    decomposed_skills: list[str]
    global_token_counter: int
    last_consolidation_at: int
