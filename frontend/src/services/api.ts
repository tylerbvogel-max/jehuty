import axios from 'axios';

const api = axios.create({ baseURL: '' });

// Types
export const VALID_ROLES = [
  'ceo', 'cto', 'pm', 'engineer', 'qa', 'designer',
  'growth', 'sales', 'ops-finance', 'critic', 'researcher', 'orchestrator',
  'dispatcher', 'agent-resources',
] as const;

export const ROLE_LABELS: Record<string, string> = {
  ceo: 'Vision Coherence',
  cto: 'Manufacturing Planning',
  pm: 'Product Manager',
  engineer: 'Prototype Design',
  qa: 'QA / RCCA',
  designer: 'Designer',
  growth: 'Bids & BD',
  sales: 'Contracts',
  'ops-finance': 'Audit Compliance',
  critic: 'Conflict Resolution',
  researcher: 'Knowledge Steward',
  orchestrator: 'Operations',
  dispatcher: 'Jehuty Dispatcher',
  'agent-resources': 'Resource Allocation',
};

export const ROLE_NAMES: Record<string, string> = {
  ceo: 'Jehuty',
  cto: 'Ardjet',
  pm: 'Nephtis',
  engineer: 'Inhert',
  qa: 'Dolores',
  designer: 'Hathor',
  growth: 'Zakat',
  sales: 'Tyrant',
  'ops-finance': 'Isis',
  critic: 'Neith',
  researcher: 'Anubis',
  orchestrator: 'Aumaan',
  dispatcher: 'Jehuty',
  'agent-resources': 'Testament',
};

export interface Agent {
  id: string;
  name: string;
  status: string;
  model_id: string;
  role: string | null;
  project_dir: string | null;
  max_output_tokens: number;
  created_at: string;
  updated_at: string;
}

export interface Message {
  id: number;
  conversation_id: string;
  role: string;
  content: string;
  model_used: string | null;
  from_agent_id: string | null;
  triggered_by: number | null;
  role_context: string | null;
  thinking_text: string | null;
  input_tokens: number | null;
  output_tokens: number | null;
  cache_read_tokens: number | null;
  cache_creation_tokens: number | null;
  created_at: string;
}

export interface ArchivedConversation {
  id: string;
  original_conversation_id: string;
  agent_id: string;
  title: string;
  summary_markdown: string;
  message_count: number;
  created_at: string;
  archived_at: string;
}

export interface ProjectContext {
  path: string;
  name: string;
  context_files: { name: string; path: string; content: string }[];
}

// --- Model catalog ---

export interface ModelInfo {
  name: string;
  category: 'recommended' | 'legacy';
  description: string;
  input_cost: number;
  output_cost: number;
  context: string;
  max_output: string;
}

export const getModels = () => api.get<Record<string, ModelInfo>>('/agents/models/');

// --- Role-based API ---

export const activateRole = (role: string, model_id: string = 'claude-opus-4-6', project_dir?: string | null) =>
  api.post<Agent>('/agents/roles/activate', { role, model_id, project_dir });

export const getRoles = () => api.get<Agent[]>('/agents/roles/');

export const getRole = (roleKey: string) => api.get<Agent>(`/agents/roles/${roleKey}`);

export const updateRole = (roleKey: string, data: { model_id?: string; max_output_tokens?: number }) =>
  api.patch<Agent>(`/agents/roles/${roleKey}`, data);

export const deactivateRole = (roleKey: string) => api.delete(`/agents/roles/${roleKey}`);

export const sendRoleMessage = (roleKey: string, content: string, model_override?: string | null) =>
  api.post<Message>(`/roles/${roleKey}/chat`, { content, model_override });

export const getRoleMessages = (roleKey: string) =>
  api.get<Message[]>(`/roles/${roleKey}/messages`);

// --- Skills management ---

export interface SkillMappings {
  available_skills: string[];
  role_skills: Record<string, string[]>;
}

export const getSkillMappings = () => api.get<SkillMappings>('/agents/skills/');

export const updateRoleSkills = (roleKey: string, skills: string[]) =>
  api.put(`/agents/roles/${roleKey}/skills`, { skills });

export interface SkillContentResponse {
  skill_id: string;
  content: string;
}

export const getSkillContent = (skillId: string) =>
  api.get<SkillContentResponse>(`/agents/skills/${skillId}/content`);

// --- Legacy Agent API (backwards compat) ---

export const getAgents = () => api.get<Agent[]>('/agents/');

export const getAgent = (id: string) => api.get<Agent>(`/agents/${id}`);

export const updateAgentModel = (id: string, model_id: string) =>
  api.patch<Agent>(`/agents/${id}`, { model_id });

export const updateAgentMaxTokens = (id: string, max_output_tokens: number) =>
  api.patch<Agent>(`/agents/${id}`, { max_output_tokens });

export const stopAgent = (id: string) => api.post(`/agents/${id}/stop`);

export const dismissAgent = (id: string) => api.delete(`/agents/${id}`);

export const dismissAllAgents = () => api.delete('/agents/');

export const selfReflect = (id: string) => api.post(`/agents/${id}/reflect`);

// Legacy chat API (routes through to role-based)
export const sendMessage = (agentId: string, content: string, model_override?: string | null) =>
  api.post<Message>(`/agents/${agentId}/chat`, { content, model_override });

export const getMessages = (agentId: string) =>
  api.get<Message[]>(`/agents/${agentId}/messages`);

// Archive API
export const getArchives = () => api.get<ArchivedConversation[]>('/archives');

export const getArchive = (id: string) => api.get<ArchivedConversation>(`/archives/${id}`);

// Analytics API
export interface TokenUsageAgent {
  id: string;
  name: string;
  role: string | null;
}

export interface TokenUsageDayEntry {
  agent_id: string;
  input_tokens: number;
  output_tokens: number;
}

export interface TokenUsageDay {
  date: string;
  usage: TokenUsageDayEntry[];
}

export interface TokenUsageResponse {
  agents: TokenUsageAgent[];
  days: TokenUsageDay[];
}

export const getTokenUsage = (days: number = 14, granularity: 'day' | 'hour' = 'day') =>
  api.get<TokenUsageResponse>(`/analytics/token-usage?days=${days}&granularity=${granularity}`);

// Context usage per role (last input_tokens = current context window fill)
export interface ContextUsageEntry {
  input_tokens: number;
  output_tokens: number;
  cache_read_tokens: number;
  cache_creation_tokens: number;
  model: string | null;
}

export interface ContextUsageResponse {
  usage: Record<string, ContextUsageEntry>;
}

export const getContextUsage = () =>
  api.get<ContextUsageResponse>('/analytics/context-usage');

// Ticket types
export interface TicketTaggedRole {
  id: string;
  role: string;
  created_at: string;
}

export interface TicketComment {
  id: string;
  ticket_id: string;
  from_role: string | null;
  content: string;
  debate_round?: number | null;
  created_at: string;
}

export interface Ticket {
  id: string;
  title: string;
  description: string;
  ticket_type: string;
  priority: string;
  status: string;
  from_role: string | null;
  to_role: string | null;
  resolution: string | null;
  action_spec: string | null;
  spec_status: string | null;
  tagged_roles: TicketTaggedRole[];
  comments: TicketComment[];
  created_at: string;
  updated_at: string;
}

export const TICKET_TYPES = ['request', 'decision', 'bug', 'blocker', 'review'] as const;
export const TICKET_PRIORITIES = ['critical', 'high', 'medium', 'low'] as const;
export const TICKET_STATUSES = ['open', 'debating', 'in_review', 'resolved', 'closed'] as const;

export const PRIORITY_COLORS: Record<string, string> = {
  critical: '#ef4444',
  high: '#f97316',
  medium: '#eab308',
  low: '#22c55e',
};

export const STATUS_LABELS: Record<string, string> = {
  open: 'Open',
  debating: 'Debating',
  in_review: 'In Review',
  resolved: 'Resolved',
  closed: 'Closed',
};

// Ticket API
export const createTicket = (data: {
  title: string;
  description?: string;
  ticket_type?: string;
  priority?: string;
  from_role?: string | null;
  to_role?: string | null;
  tagged_roles?: string[];
}) => api.post<Ticket>('/tickets/', data);

export const getTickets = (params?: {
  status?: string;
  priority?: string;
  ticket_type?: string;
  to_role?: string;
  tagged_role?: string;
}) => {
  const query = new URLSearchParams();
  if (params?.status) query.set('status', params.status);
  if (params?.priority) query.set('priority', params.priority);
  if (params?.ticket_type) query.set('ticket_type', params.ticket_type);
  if (params?.to_role) query.set('to_role', params.to_role);
  if (params?.tagged_role) query.set('tagged_role', params.tagged_role);
  const qs = query.toString();
  return api.get<Ticket[]>(`/tickets/${qs ? `?${qs}` : ''}`);
};

export const getTicket = (id: string) => api.get<Ticket>(`/tickets/${id}`);

export const updateTicket = (id: string, data: {
  title?: string;
  description?: string;
  ticket_type?: string;
  priority?: string;
  status?: string;
  from_role?: string | null;
  to_role?: string | null;
  resolution?: string;
}) => api.patch<Ticket>(`/tickets/${id}`, data);

export const deleteTicket = (id: string) => api.delete(`/tickets/${id}`);

// Ticket Debate API
export const startTicketDebate = (ticketId: string, rounds?: number) =>
  api.post(`/tickets/${ticketId}/debate${rounds ? `?rounds=${rounds}` : ''}`);

// Ticket Tags API
export const addTicketTag = (ticketId: string, role: string, notify: boolean = true) =>
  api.post<TicketTaggedRole>(`/tickets/${ticketId}/tags`, { role, notify });

export const removeTicketTag = (ticketId: string, role: string) =>
  api.delete(`/tickets/${ticketId}/tags/${role}`);

// Ticket Comments API
export const addTicketComment = (ticketId: string, content: string, from_role?: string | null) =>
  api.post<TicketComment>(`/tickets/${ticketId}/comments`, { content, from_role });

export const getTicketComments = (ticketId: string) =>
  api.get<TicketComment[]>(`/tickets/${ticketId}/comments`);

// Ticket Action Spec API
export const approveSpec = (ticketId: string) =>
  api.post(`/tickets/${ticketId}/spec/approve`);

export const rejectSpec = (ticketId: string) =>
  api.post(`/tickets/${ticketId}/spec/reject`);

export const regenerateSpec = (ticketId: string) =>
  api.post(`/tickets/${ticketId}/spec/regenerate`);

// Project API
export const selectProject = (path: string) =>
  api.post<ProjectContext>('/project/select', { path });

export const getRecentProjects = () =>
  api.get<{ path: string; name: string; last_used: string }[]>('/project/context');

// File Upload API
export interface UploadResponse {
  filename: string;
  path: string;
  size: number;
  content_type: string;
}

export const uploadFile = async (file: File): Promise<UploadResponse> => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await api.post<UploadResponse>('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
};

// Neurons API
export interface NeuronNode {
  id: string;
  label: string;
  layer: number;
  node_type: string;
  content: string | null;
  summary: string | null;
  skill_origin: string | null;
  invocations: number;
  avg_utility: number;
  is_active: boolean;
  children: NeuronNode[];
}

export interface NeuronStats {
  total_neurons: number;
  active_neurons: number;
  by_layer: Record<string, number>;
  total_firings: number;
  total_edges: number;
  decomposed_skills: string[];
  global_token_counter: number;
  last_consolidation_at: number;
}

export const getNeuronTree = (skillOrigin?: string) => {
  const params = skillOrigin ? { skill_origin: skillOrigin } : {};
  return api.get<NeuronNode[]>('/neurons/tree', { params });
};

export const getNeuronStats = () =>
  api.get<NeuronStats>('/neurons/stats');

// Admin
export const restartServer = () =>
  api.post('/admin/restart');
