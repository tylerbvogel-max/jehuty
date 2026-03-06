import { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import type { Ticket, Agent } from '../services/api';
import {
  getTickets, getAgents, ROLE_NAMES,
  PRIORITY_COLORS, STATUS_LABELS, TICKET_TYPES, TICKET_PRIORITIES, TICKET_STATUSES,
} from '../services/api';
import { wsClient } from '../services/websocket';

// --- Styles ---
const page: React.CSSProperties = {
  padding: '24px 32px', minHeight: '100vh', maxWidth: 1200, margin: '0 auto',
};
const header: React.CSSProperties = {
  display: 'flex', justifyContent: 'space-between', alignItems: 'center',
  marginBottom: 24, flexWrap: 'wrap', gap: 12,
};
const backBtn: React.CSSProperties = {
  padding: '6px 14px', borderRadius: 8, border: '1px solid #334155',
  background: '#1e293b', color: '#94a3b8', cursor: 'pointer', fontSize: 13,
  fontWeight: 600, textDecoration: 'none',
};
const summaryRow: React.CSSProperties = {
  display: 'flex', gap: 12, marginBottom: 24, flexWrap: 'wrap',
};
const filterRow: React.CSSProperties = {
  display: 'flex', gap: 8, marginBottom: 20, flexWrap: 'wrap', alignItems: 'center',
};
const filterSelect: React.CSSProperties = {
  padding: '5px 10px', borderRadius: 6, border: '1px solid #475569',
  background: '#0f172a', color: '#e2e8f0', fontSize: 12,
};
const searchInput: React.CSSProperties = {
  padding: '5px 10px', borderRadius: 6, border: '1px solid #475569',
  background: '#0f172a', color: '#e2e8f0', fontSize: 12, width: 200,
};
const sectionTitle: React.CSSProperties = {
  fontSize: 14, fontWeight: 700, color: '#94a3b8', marginBottom: 12,
  textTransform: 'uppercase' as const, letterSpacing: '0.05em',
};

// --- Summary Card ---
function SummaryCard({ label, count, color, accent }: { label: string; count: number; color: string; accent: string }) {
  return (
    <div style={{
      flex: '1 1 140px', padding: '14px 18px', borderRadius: 10,
      background: '#1e293b', border: `1px solid ${accent}33`,
      borderLeft: `3px solid ${accent}`,
      animation: 'subtleFloat 7s ease-in-out infinite',
    }}>
      <div style={{ fontSize: 28, fontWeight: 800, color, lineHeight: 1 }}>{count}</div>
      <div style={{ fontSize: 11, color: '#94a3b8', marginTop: 4, fontWeight: 600 }}>{label}</div>
    </div>
  );
}

// --- Role Badge ---
function RoleBadge({ role }: { role: string }) {
  return (
    <span style={{
      fontSize: 9, padding: '1px 6px', borderRadius: 4,
      background: '#1e293b', color: '#94a3b8', border: '1px solid #334155',
      fontWeight: 600, whiteSpace: 'nowrap',
    }}>
      {ROLE_NAMES[role] || role}
    </span>
  );
}

// --- Priority Badge ---
function PriorityBadge({ priority }: { priority: string }) {
  const color = PRIORITY_COLORS[priority] || '#64748b';
  return (
    <span style={{
      fontSize: 9, padding: '1px 6px', borderRadius: 4,
      background: `${color}22`, color, fontWeight: 700,
      textTransform: 'uppercase' as const, letterSpacing: '0.04em',
    }}>
      {priority}
    </span>
  );
}

// --- Status Badge ---
const STATUS_BADGE_COLORS: Record<string, { bg: string; color: string }> = {
  open: { bg: '#3b82f622', color: '#60a5fa' },
  debating: { bg: '#7c3aed33', color: '#a78bfa' },
  in_review: { bg: '#f59e0b22', color: '#fbbf24' },
  resolved: { bg: '#4ade8022', color: '#4ade80' },
  closed: { bg: '#64748b22', color: '#94a3b8' },
};

function StatusBadge({ status }: { status: string }) {
  const style = STATUS_BADGE_COLORS[status] || STATUS_BADGE_COLORS.open;
  return (
    <span style={{
      fontSize: 9, padding: '1px 6px', borderRadius: 4,
      background: style.bg, color: style.color, fontWeight: 700,
    }}>
      {STATUS_LABELS[status] || status}
    </span>
  );
}

// --- Type Icon ---
const TYPE_ICONS: Record<string, string> = {
  request: '\u2709', decision: '\u2696', bug: '\uD83D\uDC1B',
  blocker: '\uD83D\uDEA7', review: '\uD83D\uDD0D',
};

// --- Spec Progress ---
function SpecProgress({ spec_status }: { spec_status: string | null }) {
  if (!spec_status) return null;
  const stages = ['ready', 'approved', 'executing', 'executed'];
  const idx = stages.indexOf(spec_status);
  const pct = idx >= 0 ? ((idx + 1) / stages.length) * 100 : 0;
  const color = spec_status === 'executed' ? '#4ade80' : spec_status === 'executing' ? '#f59e0b' : '#3b82f6';
  return (
    <div style={{ marginTop: 6 }}>
      <div style={{ fontSize: 9, color: '#64748b', marginBottom: 2 }}>Spec: {spec_status}</div>
      <div style={{ height: 3, borderRadius: 2, background: '#0f172a', overflow: 'hidden' }}>
        <div style={{ height: '100%', width: `${pct}%`, background: color, borderRadius: 2, transition: 'width 0.3s' }} />
      </div>
    </div>
  );
}

// --- Time Ago ---
function timeAgo(dateStr: string): string {
  const diff = Date.now() - new Date(dateStr).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return 'just now';
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.floor(hrs / 24);
  return `${days}d ago`;
}

// --- Task Card ---
function TaskCard({ ticket, agents, onClick }: { ticket: Ticket; agents: Agent[]; onClick: () => void }) {
  const borderColor = PRIORITY_COLORS[ticket.priority] || '#64748b';
  const statusColor = STATUS_BADGE_COLORS[ticket.status]?.color || '#64748b';
  const assignedAgents = ticket.tagged_roles
    .map(tr => agents.find(a => a.role === tr.role))
    .filter(Boolean) as Agent[];
  const hasActiveAgent = assignedAgents.length > 0;

  return (
    <div
      onClick={onClick}
      style={{
        padding: '14px 16px', borderRadius: 10,
        background: '#0f172a', border: `1px solid ${statusColor}22`,
        borderLeft: `3px solid ${borderColor}`,
        cursor: 'pointer', transition: 'background 0.15s, box-shadow 0.15s',
      }}
      onMouseEnter={e => {
        e.currentTarget.style.background = '#1e293b';
        e.currentTarget.style.boxShadow = `0 0 16px ${statusColor}15`;
      }}
      onMouseLeave={e => {
        e.currentTarget.style.background = '#0f172a';
        e.currentTarget.style.boxShadow = 'none';
      }}
    >
      {/* Top row: type icon + status + priority + time */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 6 }}>
        <span style={{ fontSize: 13 }}>{TYPE_ICONS[ticket.ticket_type] || '\u2709'}</span>
        <StatusBadge status={ticket.status} />
        <PriorityBadge priority={ticket.priority} />
        <span style={{ fontSize: 9, color: '#475569', marginLeft: 'auto' }}>{timeAgo(ticket.updated_at)}</span>
      </div>

      {/* Title */}
      <div style={{
        fontSize: 13, fontWeight: 600, color: '#e2e8f0', lineHeight: 1.3, marginBottom: 6,
      }}>
        {ticket.title}
      </div>

      {/* Description preview */}
      {ticket.description && (
        <div style={{
          fontSize: 11, color: '#64748b', lineHeight: 1.4, marginBottom: 8,
          overflow: 'hidden', textOverflow: 'ellipsis',
          display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical' as const,
        }}>
          {ticket.description}
        </div>
      )}

      {/* Tagged roles */}
      {ticket.tagged_roles.length > 0 && (
        <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap', marginBottom: 4 }}>
          {ticket.tagged_roles.map(tr => (
            <div key={tr.id} style={{ display: 'flex', alignItems: 'center', gap: 3 }}>
              {hasActiveAgent && agents.find(a => a.role === tr.role) && (
                <span style={{
                  width: 5, height: 5, borderRadius: '50%', background: '#4ade80',
                  boxShadow: '0 0 4px #4ade80', flexShrink: 0,
                }} />
              )}
              <RoleBadge role={tr.role} />
            </div>
          ))}
        </div>
      )}

      {/* Spec progress */}
      <SpecProgress spec_status={ticket.spec_status} />

      {/* Comment count */}
      {ticket.comments.length > 0 && (
        <div style={{ fontSize: 9, color: '#475569', marginTop: 4 }}>
          {ticket.comments.length} comment{ticket.comments.length !== 1 ? 's' : ''}
          {ticket.comments.some(c => c.debate_round) && ' (debate)'}
        </div>
      )}
    </div>
  );
}

// --- Main Component ---
export default function TaskBoardView() {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [agents, setAgents] = useState<Agent[]>([]);
  const [loading, setLoading] = useState(true);
  const [filterPriority, setFilterPriority] = useState('');
  const [filterStatus, setFilterStatus] = useState('');
  const [filterType, setFilterType] = useState('');
  const [search, setSearch] = useState('');
  const [showCompleted, setShowCompleted] = useState(false);
  const navigate = useNavigate();

  const load = useCallback(async () => {
    try {
      const [ticketRes, agentRes] = await Promise.all([getTickets(), getAgents()]);
      setTickets(ticketRes.data);
      setAgents(agentRes.data);
    } catch { /* ignore */ }
    setLoading(false);
  }, []);

  useEffect(() => {
    load();
    wsClient.connect();
    const unsubTicket = wsClient.onTicketChange(() => load());
    const unsubAgent = wsClient.onStatusChange(() => load());
    return () => { unsubTicket(); unsubAgent(); };
  }, [load]);

  // Filter + split
  const filtered = tickets.filter(t => {
    if (filterPriority && t.priority !== filterPriority) return false;
    if (filterStatus && t.status !== filterStatus) return false;
    if (filterType && t.ticket_type !== filterType) return false;
    if (search) {
      const q = search.toLowerCase();
      if (!t.title.toLowerCase().includes(q) && !t.description.toLowerCase().includes(q)) return false;
    }
    return true;
  });

  const active = filtered.filter(t => !['resolved', 'closed'].includes(t.status));
  const completed = filtered.filter(t => ['resolved', 'closed'].includes(t.status));

  // Summary counts (unfiltered)
  const totalActive = tickets.filter(t => !['resolved', 'closed'].includes(t.status)).length;
  const debating = tickets.filter(t => t.status === 'debating').length;
  const critical = tickets.filter(t => t.priority === 'critical' && !['resolved', 'closed'].includes(t.status)).length;
  const recentCompleted = tickets.filter(t => ['resolved', 'closed'].includes(t.status)).length;

  // Sort active: critical first, then high, medium, low. Within same priority: most recently updated first.
  const priorityOrder: Record<string, number> = { critical: 0, high: 1, medium: 2, low: 3 };
  active.sort((a, b) => {
    const pa = priorityOrder[a.priority] ?? 4;
    const pb = priorityOrder[b.priority] ?? 4;
    if (pa !== pb) return pa - pb;
    return new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime();
  });

  completed.sort((a, b) => new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime());

  if (loading) {
    return (
      <div style={{ ...page, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div className="spinner" style={{ width: 24, height: 24 }} />
      </div>
    );
  }

  return (
    <div style={page}>
      {/* Header */}
      <div style={header}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <button onClick={() => navigate('/')} style={backBtn}>&larr; Dashboard</button>
          <h1 style={{ margin: 0, fontSize: 22, fontWeight: 700, color: '#e2e8f0' }}>Task Board</h1>
        </div>
        <button onClick={() => navigate('/tickets')} style={backBtn}>Full Ticket View &rarr;</button>
      </div>

      {/* Summary Cards */}
      <div style={summaryRow}>
        <SummaryCard label="Active Tasks" count={totalActive} color="#60a5fa" accent="#3b82f6" />
        <SummaryCard label="In Debate" count={debating} color="#a78bfa" accent="#7c3aed" />
        <SummaryCard label="Critical" count={critical} color="#f87171" accent="#ef4444" />
        <SummaryCard label="Completed" count={recentCompleted} color="#4ade80" accent="#22c55e" />
      </div>

      {/* Filters */}
      <div style={filterRow}>
        <span style={{ fontSize: 11, color: '#64748b', fontWeight: 600 }}>Filter:</span>
        <select value={filterPriority} onChange={e => setFilterPriority(e.target.value)} style={filterSelect}>
          <option value="">All Priorities</option>
          {TICKET_PRIORITIES.map(p => <option key={p} value={p}>{p.charAt(0).toUpperCase() + p.slice(1)}</option>)}
        </select>
        <select value={filterStatus} onChange={e => setFilterStatus(e.target.value)} style={filterSelect}>
          <option value="">All Statuses</option>
          {TICKET_STATUSES.map(s => <option key={s} value={s}>{STATUS_LABELS[s]}</option>)}
        </select>
        <select value={filterType} onChange={e => setFilterType(e.target.value)} style={filterSelect}>
          <option value="">All Types</option>
          {TICKET_TYPES.map(t => <option key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</option>)}
        </select>
        <input
          value={search} onChange={e => setSearch(e.target.value)}
          placeholder="Search tasks..." style={searchInput}
        />
        {(filterPriority || filterStatus || filterType || search) && (
          <button
            onClick={() => { setFilterPriority(''); setFilterStatus(''); setFilterType(''); setSearch(''); }}
            style={{ ...backBtn, fontSize: 11, padding: '4px 10px' }}
          >
            Clear
          </button>
        )}
      </div>

      {/* Active Tasks */}
      <div style={{ marginBottom: 32 }}>
        <div style={sectionTitle}>Active Tasks ({active.length})</div>
        {active.length === 0 ? (
          <div style={{ color: '#475569', fontSize: 13, padding: '20px 0' }}>
            {tickets.length === 0 ? 'No tasks yet. Create a ticket to get started.' : 'No active tasks match your filters.'}
          </div>
        ) : (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: 12 }}>
            {active.map(t => (
              <TaskCard key={t.id} ticket={t} agents={agents} onClick={() => navigate('/tickets')} />
            ))}
          </div>
        )}
      </div>

      {/* Completed Tasks */}
      {completed.length > 0 && (
        <div>
          <div
            style={{ ...sectionTitle, cursor: 'pointer', userSelect: 'none' }}
            onClick={() => setShowCompleted(!showCompleted)}
          >
            {showCompleted ? '\u25BC' : '\u25B6'} Completed ({completed.length})
          </div>
          {showCompleted && (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: 12, opacity: 0.7 }}>
              {completed.map(t => (
                <TaskCard key={t.id} ticket={t} agents={agents} onClick={() => navigate('/tickets')} />
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
