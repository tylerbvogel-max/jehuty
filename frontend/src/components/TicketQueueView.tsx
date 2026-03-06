import { useState, useEffect, useCallback, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import ReactMarkdown from 'react-markdown';
import {
  getTickets, createTicket, updateTicket, deleteTicket,
  addTicketTag, removeTicketTag, addTicketComment, startTicketDebate,
  approveSpec, rejectSpec, regenerateSpec,
  TICKET_TYPES, TICKET_PRIORITIES, TICKET_STATUSES,
  PRIORITY_COLORS, STATUS_LABELS, ROLE_LABELS, ROLE_NAMES, VALID_ROLES,
} from '../services/api';
import type { Ticket } from '../services/api';
import { wsClient } from '../services/websocket';

const TYPE_ICONS: Record<string, string> = {
  request: '\u2709',
  decision: '\u2696',
  bug: '\uD83D\uDC1B',
  blocker: '\uD83D\uDEAB',
  review: '\uD83D\uDD0D',
};

const PRIORITY_ORDER: Record<string, number> = { critical: 0, high: 1, medium: 2, low: 3 };

export default function TicketQueueView() {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [filterStatus, setFilterStatus] = useState<string>('');
  const [filterPriority, setFilterPriority] = useState<string>('');
  const [filterType, setFilterType] = useState<string>('');
  const [filterRole, setFilterRole] = useState<string>('');
  const navigate = useNavigate();

  const loadTickets = useCallback(async () => {
    try {
      const params: Record<string, string> = {};
      if (filterStatus) params.status = filterStatus;
      if (filterPriority) params.priority = filterPriority;
      if (filterType) params.ticket_type = filterType;
      if (filterRole) params.tagged_role = filterRole;
      const res = await getTickets(params);
      setTickets(res.data);
    } catch { /* ignore */ }
    finally { setLoading(false); }
  }, [filterStatus, filterPriority, filterType, filterRole]);

  useEffect(() => {
    loadTickets();
    wsClient.connect();
    const unsub = wsClient.onTicketChange(() => {
      loadTickets();
    });
    return () => { unsub(); };
  }, [loadTickets]);

  const selected = tickets.find((t) => t.id === selectedId) || null;

  const sortedTickets = [...tickets].sort((a, b) => {
    const pa = PRIORITY_ORDER[a.priority] ?? 99;
    const pb = PRIORITY_ORDER[b.priority] ?? 99;
    if (pa !== pb) return pa - pb;
    return new Date(b.created_at).getTime() - new Date(a.created_at).getTime();
  });

  const counts = {
    open: tickets.filter((t) => t.status === 'open').length,
    debating: tickets.filter((t) => t.status === 'debating').length,
    in_review: tickets.filter((t) => t.status === 'in_review').length,
    resolved: tickets.filter((t) => t.status === 'resolved').length,
    closed: tickets.filter((t) => t.status === 'closed').length,
  };

  return (
    <div style={{ padding: 24, maxWidth: 1400, margin: '0 auto' }}>
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <button onClick={() => navigate('/')} style={btnBack}>&larr; Dashboard</button>
          <h1 style={{ margin: 0, fontSize: 24, fontWeight: 700 }}>Ticket Queue</h1>
        </div>
        <button onClick={() => setShowCreateModal(true)} style={btnPrimary}>+ New Ticket</button>
      </div>

      {/* Summary Cards */}
      <div style={{ display: 'flex', gap: 12, marginBottom: 20, flexWrap: 'wrap' }}>
        {(['open', 'debating', 'in_review', 'resolved', 'closed'] as const).map((s) => (
          <div
            key={s}
            onClick={() => setFilterStatus(filterStatus === s ? '' : s)}
            style={{
              padding: '10px 20px', borderRadius: 10, cursor: 'pointer',
              background: filterStatus === s ? '#1e3a5f' : '#1e293b',
              border: `1px solid ${filterStatus === s ? '#3b82f6' : '#334155'}`,
              minWidth: 100, textAlign: 'center', transition: 'all 0.15s',
            }}
          >
            <div style={{ fontSize: 28, fontWeight: 700 }}>{counts[s]}</div>
            <div style={{ fontSize: 12, color: '#94a3b8', fontWeight: 600 }}>{STATUS_LABELS[s]}</div>
          </div>
        ))}
      </div>

      {/* Filters */}
      <div style={{ display: 'flex', gap: 10, marginBottom: 16, flexWrap: 'wrap', alignItems: 'center' }}>
        <span style={{ fontSize: 12, color: '#64748b', fontWeight: 600 }}>FILTERS:</span>
        <select value={filterPriority} onChange={(e) => setFilterPriority(e.target.value)} style={selectStyle}>
          <option value="">All Priorities</option>
          {TICKET_PRIORITIES.map((p) => <option key={p} value={p}>{p.charAt(0).toUpperCase() + p.slice(1)}</option>)}
        </select>
        <select value={filterType} onChange={(e) => setFilterType(e.target.value)} style={selectStyle}>
          <option value="">All Types</option>
          {TICKET_TYPES.map((t) => <option key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</option>)}
        </select>
        <select value={filterRole} onChange={(e) => setFilterRole(e.target.value)} style={selectStyle}>
          <option value="">All Roles</option>
          {VALID_ROLES.map((r) => <option key={r} value={r}>{ROLE_LABELS[r]} ({ROLE_NAMES[r]})</option>)}
        </select>
        {(filterStatus || filterPriority || filterType || filterRole) && (
          <button
            onClick={() => { setFilterStatus(''); setFilterPriority(''); setFilterType(''); setFilterRole(''); }}
            style={{ ...btnSecondary, fontSize: 11, padding: '4px 10px' }}
          >
            Clear All
          </button>
        )}
      </div>

      {/* Main Content: List + Detail */}
      <div style={{ display: 'flex', gap: 20, minHeight: 500 }}>
        {/* Ticket List */}
        <div style={{ flex: '1 1 420px', minWidth: 320 }}>
          {loading ? (
            <div style={{ color: '#64748b', padding: 40, textAlign: 'center' }}>Loading tickets...</div>
          ) : sortedTickets.length === 0 ? (
            <div style={{ color: '#64748b', padding: 40, textAlign: 'center' }}>
              No tickets found. Create one to get started.
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
              {sortedTickets.map((t) => (
                <div
                  key={t.id}
                  onClick={() => setSelectedId(t.id)}
                  style={{
                    padding: '12px 16px', borderRadius: 10, cursor: 'pointer',
                    background: selectedId === t.id ? '#1e3a5f' : '#1e293b',
                    border: `1px solid ${selectedId === t.id ? '#3b82f6' : '#334155'}`,
                    transition: 'all 0.15s',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                    <span style={{ fontSize: 14 }}>{TYPE_ICONS[t.ticket_type] || '\u2709'}</span>
                    <span style={{
                      fontSize: 10, fontWeight: 700, padding: '1px 6px', borderRadius: 4,
                      background: PRIORITY_COLORS[t.priority] + '22',
                      color: PRIORITY_COLORS[t.priority],
                      textTransform: 'uppercase',
                    }}>
                      {t.priority}
                    </span>
                    <span style={{
                      fontSize: 10, fontWeight: 600, padding: '1px 6px', borderRadius: 4,
                      background: t.status === 'debating' ? '#7c3aed22' : '#334155',
                      color: t.status === 'debating' ? '#a78bfa' : '#94a3b8',
                      animation: t.status === 'debating' ? 'pulse 2s ease-in-out infinite' : undefined,
                    }}>
                      {STATUS_LABELS[t.status] || t.status}
                    </span>
                    {t.comments.length > 0 && (
                      <span style={{ fontSize: 10, color: '#64748b' }}>
                        {t.comments.length} comment{t.comments.length !== 1 ? 's' : ''}
                      </span>
                    )}
                    {t.spec_status === 'ready' && (
                      <span style={{
                        fontSize: 9, fontWeight: 700, padding: '1px 5px', borderRadius: 3,
                        background: '#16a34a22', color: '#4ade80', textTransform: 'uppercase',
                      }}>SPEC</span>
                    )}
                    {t.spec_status === 'executing' && (
                      <span style={{
                        fontSize: 9, fontWeight: 700, padding: '1px 5px', borderRadius: 3,
                        background: '#7c3aed22', color: '#a78bfa', textTransform: 'uppercase',
                        animation: 'pulse 2s ease-in-out infinite',
                      }}>EXEC</span>
                    )}
                    {t.spec_status === 'generating' && (
                      <span style={{
                        fontSize: 9, fontWeight: 700, padding: '1px 5px', borderRadius: 3,
                        background: '#eab30822', color: '#facc15', textTransform: 'uppercase',
                        animation: 'pulse 2s ease-in-out infinite',
                      }}>GEN</span>
                    )}
                    <span style={{ fontSize: 10, color: '#475569', marginLeft: 'auto' }}>
                      {new Date(t.created_at).toLocaleDateString()}
                    </span>
                  </div>
                  <div style={{ fontSize: 14, fontWeight: 600, marginBottom: 2 }}>{t.title}</div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 11, color: '#64748b' }}>
                    {t.from_role && <span>{ROLE_NAMES[t.from_role] || t.from_role}</span>}
                    {t.tagged_roles.length > 0 && (
                      <>
                        <span>&rarr;</span>
                        {t.tagged_roles.map((tr) => (
                          <span key={tr.id} style={{
                            padding: '0px 5px', borderRadius: 3,
                            background: '#3b82f622', color: '#60a5fa',
                            fontSize: 10, fontWeight: 600,
                          }}>
                            @{ROLE_NAMES[tr.role] || tr.role}
                          </span>
                        ))}
                      </>
                    )}
                    {t.tagged_roles.length === 0 && !t.from_role && <span>Unassigned</span>}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Detail Panel */}
        <div style={{ flex: '1 1 520px', minWidth: 380 }}>
          {selected ? (
            <TicketDetail ticket={selected} onUpdate={loadTickets} onClose={() => setSelectedId(null)} />
          ) : (
            <div style={{
              padding: 60, textAlign: 'center', color: '#475569',
              background: '#1e293b', borderRadius: 12, border: '1px solid #334155',
            }}>
              <div style={{ fontSize: 40, marginBottom: 12 }}>&#x1F4CB;</div>
              <div style={{ fontSize: 14 }}>Select a ticket to view details</div>
            </div>
          )}
        </div>
      </div>

      {/* Create Modal */}
      {showCreateModal && (
        <CreateTicketModal
          onClose={() => setShowCreateModal(false)}
          onCreate={() => { setShowCreateModal(false); loadTickets(); }}
        />
      )}
    </div>
  );
}

// ─── Ticket Detail Panel ────────────────────────────────────────────────────
function TicketDetail({ ticket, onUpdate, onClose }: { ticket: Ticket; onUpdate: () => void; onClose: () => void }) {
  const [editing, setEditing] = useState(false);
  const [title, setTitle] = useState(ticket.title);
  const [description, setDescription] = useState(ticket.description);
  const [priority, setPriority] = useState(ticket.priority);
  const [ticketType, setTicketType] = useState(ticket.ticket_type);
  const [status, setStatus] = useState(ticket.status);
  const [fromRole, setFromRole] = useState(ticket.from_role || '');
  const [toRole, setToRole] = useState(ticket.to_role || '');
  const [resolution, setResolution] = useState(ticket.resolution || '');
  const [saving, setSaving] = useState(false);

  // Tag management
  const [addingTag, setAddingTag] = useState(false);
  const [newTagRole, setNewTagRole] = useState('');

  // Comment state
  const [commentText, setCommentText] = useState('');
  const [commentRole, setCommentRole] = useState('');
  const [posting, setPosting] = useState(false);
  const commentsEndRef = useRef<HTMLDivElement>(null);

  // Track which roles are currently thinking
  const [thinkingRoles, setThinkingRoles] = useState<Map<string, string>>(new Map());

  useEffect(() => {
    const unsubThinking = wsClient.onThinking((_agentId, status, roleKey) => {
      if (roleKey) {
        setThinkingRoles((prev) => {
          const next = new Map(prev);
          next.set(roleKey, status);
          return next;
        });
      }
    });
    const unsubStatus = wsClient.onStatusChange((_agentId, status, roleKey) => {
      if ((status === 'idle' || status === 'error') && roleKey) {
        setThinkingRoles((prev) => {
          if (!prev.has(roleKey)) return prev;
          const next = new Map(prev);
          next.delete(roleKey);
          return next;
        });
      }
    });
    return () => { unsubThinking(); unsubStatus(); };
  }, []);

  // Reset form when ticket changes
  useEffect(() => {
    setTitle(ticket.title);
    setDescription(ticket.description);
    setPriority(ticket.priority);
    setTicketType(ticket.ticket_type);
    setStatus(ticket.status);
    setFromRole(ticket.from_role || '');
    setToRole(ticket.to_role || '');
    setResolution(ticket.resolution || '');
    setEditing(false);
    setCommentText('');
  }, [ticket.id]);

  // Scroll to bottom of comments when new ones appear
  useEffect(() => {
    commentsEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [ticket.comments.length]);

  const handleSave = async () => {
    setSaving(true);
    try {
      await updateTicket(ticket.id, {
        title, description, priority, status,
        ticket_type: ticketType,
        from_role: fromRole || null,
        to_role: toRole || null,
        resolution: resolution || undefined,
      });
      setEditing(false);
      onUpdate();
    } catch { /* ignore */ }
    finally { setSaving(false); }
  };

  const handleDelete = async () => {
    if (!confirm('Delete this ticket?')) return;
    await deleteTicket(ticket.id);
    onClose();
    onUpdate();
  };

  const handleStatusChange = async (newStatus: string) => {
    await updateTicket(ticket.id, { status: newStatus });
    onUpdate();
  };

  const handleAddTag = async () => {
    if (!newTagRole) return;
    await addTicketTag(ticket.id, newTagRole, true);
    setNewTagRole('');
    setAddingTag(false);
    onUpdate();
  };

  const handleRemoveTag = async (role: string) => {
    await removeTicketTag(ticket.id, role);
    onUpdate();
  };

  const handlePostComment = async () => {
    if (!commentText.trim()) return;
    setPosting(true);
    try {
      await addTicketComment(ticket.id, commentText.trim(), commentRole || null);
      setCommentText('');
      onUpdate();
    } catch { /* ignore */ }
    finally { setPosting(false); }
  };

  const taggedRoleKeys = ticket.tagged_roles.map((t) => t.role);
  const availableTagRoles = VALID_ROLES.filter((r) => !taggedRoleKeys.includes(r));

  return (
    <div style={{
      background: '#1e293b', borderRadius: 12, border: '1px solid #334155',
      padding: 24, position: 'relative', display: 'flex', flexDirection: 'column',
      maxHeight: 'calc(100vh - 200px)', overflow: 'auto',
    }}>
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 16 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
          <span style={{ fontSize: 20 }}>{TYPE_ICONS[ticket.ticket_type] || '\u2709'}</span>
          <span style={{
            fontSize: 11, fontWeight: 700, padding: '2px 8px', borderRadius: 4,
            background: PRIORITY_COLORS[ticket.priority] + '22',
            color: PRIORITY_COLORS[ticket.priority],
            textTransform: 'uppercase',
          }}>
            {ticket.priority}
          </span>
          <span style={{
            fontSize: 11, fontWeight: 600, padding: '2px 8px', borderRadius: 4,
            background: '#334155', color: '#94a3b8',
          }}>
            {ticket.ticket_type}
          </span>
        </div>
        <div style={{ display: 'flex', gap: 6 }}>
          {!editing && (
            <button onClick={() => setEditing(true)} style={{ ...btnSecondary, fontSize: 12, padding: '4px 12px' }}>
              Edit
            </button>
          )}
          <button onClick={handleDelete} style={{ ...btnSecondary, fontSize: 12, padding: '4px 12px', color: '#f87171', borderColor: '#f87171' }}>
            Delete
          </button>
        </div>
      </div>

      {editing ? (
        /* Edit Mode */
        <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          <div>
            <label style={labelStyle}>Title</label>
            <input value={title} onChange={(e) => setTitle(e.target.value)} style={inputStyle} />
          </div>
          <div>
            <label style={labelStyle}>Description</label>
            <textarea value={description} onChange={(e) => setDescription(e.target.value)} style={{ ...inputStyle, minHeight: 100, resize: 'vertical' }} />
          </div>
          <div style={{ display: 'flex', gap: 10 }}>
            <div style={{ flex: 1 }}>
              <label style={labelStyle}>Type</label>
              <select value={ticketType} onChange={(e) => setTicketType(e.target.value)} style={inputStyle}>
                {TICKET_TYPES.map((t) => <option key={t} value={t}>{t}</option>)}
              </select>
            </div>
            <div style={{ flex: 1 }}>
              <label style={labelStyle}>Priority</label>
              <select value={priority} onChange={(e) => setPriority(e.target.value)} style={inputStyle}>
                {TICKET_PRIORITIES.map((p) => <option key={p} value={p}>{p}</option>)}
              </select>
            </div>
            <div style={{ flex: 1 }}>
              <label style={labelStyle}>Status</label>
              <select value={status} onChange={(e) => setStatus(e.target.value)} style={inputStyle}>
                {TICKET_STATUSES.map((s) => <option key={s} value={s}>{STATUS_LABELS[s]}</option>)}
              </select>
            </div>
          </div>
          <div style={{ display: 'flex', gap: 10 }}>
            <div style={{ flex: 1 }}>
              <label style={labelStyle}>From Role</label>
              <select value={fromRole} onChange={(e) => setFromRole(e.target.value)} style={inputStyle}>
                <option value="">None</option>
                {VALID_ROLES.map((r) => <option key={r} value={r}>{ROLE_LABELS[r]}</option>)}
              </select>
            </div>
            <div style={{ flex: 1 }}>
              <label style={labelStyle}>To Role</label>
              <select value={toRole} onChange={(e) => setToRole(e.target.value)} style={inputStyle}>
                <option value="">None</option>
                {VALID_ROLES.map((r) => <option key={r} value={r}>{ROLE_LABELS[r]}</option>)}
              </select>
            </div>
          </div>
          <div>
            <label style={labelStyle}>Resolution</label>
            <textarea value={resolution} onChange={(e) => setResolution(e.target.value)} style={{ ...inputStyle, minHeight: 60, resize: 'vertical' }} placeholder="Resolution notes..." />
          </div>
          <div style={{ display: 'flex', gap: 10, justifyContent: 'flex-end' }}>
            <button onClick={() => setEditing(false)} style={btnSecondary}>Cancel</button>
            <button onClick={handleSave} style={btnPrimary} disabled={saving || !title.trim()}>
              {saving ? 'Saving...' : 'Save'}
            </button>
          </div>
        </div>
      ) : (
        /* View Mode */
        <div>
          <h2 style={{ margin: '0 0 12px', fontSize: 20, fontWeight: 700 }}>{ticket.title}</h2>

          {ticket.description && (
            <div style={{
              padding: 14, borderRadius: 8, background: '#0f172a',
              border: '1px solid #334155', marginBottom: 16,
              fontSize: 13, lineHeight: 1.6, whiteSpace: 'pre-wrap', color: '#cbd5e1',
            }}>
              {ticket.description}
            </div>
          )}

          {/* Tagged Roles */}
          <div style={{ marginBottom: 16 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
              <label style={{ ...labelStyle, margin: 0, fontSize: 12 }}>Tagged Enders</label>
              {!addingTag && (
                <button
                  onClick={() => setAddingTag(true)}
                  style={{
                    padding: '1px 8px', borderRadius: 4, border: '1px solid #334155',
                    background: 'transparent', color: '#60a5fa', cursor: 'pointer',
                    fontSize: 11, fontWeight: 600,
                  }}
                >
                  + Tag
                </button>
              )}
            </div>
            <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', alignItems: 'center' }}>
              {ticket.tagged_roles.map((tr) => {
                const isThinking = thinkingRoles.has(tr.role);
                const thinkingStatus = thinkingRoles.get(tr.role);
                return (
                  <span
                    key={tr.id}
                    title={isThinking ? thinkingStatus : undefined}
                    style={{
                      display: 'inline-flex', alignItems: 'center', gap: 4,
                      padding: '3px 10px', borderRadius: 6,
                      background: isThinking ? '#facc1518' : '#3b82f622',
                      border: `1px solid ${isThinking ? '#facc15' : '#3b82f644'}`,
                      color: isThinking ? '#facc15' : '#60a5fa',
                      fontSize: 12, fontWeight: 600,
                      animation: isThinking ? 'pulse 2s ease-in-out infinite' : undefined,
                    }}
                  >
                    {isThinking && <span className="spinner" style={{ width: 10, height: 10 }} />}
                    @{ROLE_NAMES[tr.role] || tr.role}
                    <span style={{ fontSize: 10, color: isThinking ? '#fbbf24' : '#94a3b8', marginLeft: 2 }}>
                      ({ROLE_LABELS[tr.role] || tr.role})
                    </span>
                    <button
                      onClick={() => handleRemoveTag(tr.role)}
                      style={{
                        background: 'none', border: 'none', color: '#64748b',
                        cursor: 'pointer', fontSize: 14, padding: '0 2px', lineHeight: 1,
                      }}
                      title="Remove tag"
                    >
                      &times;
                    </button>
                  </span>
                );
              })}
              {ticket.tagged_roles.length === 0 && !addingTag && (
                <span style={{ fontSize: 12, color: '#475569' }}>No Enders tagged</span>
              )}
              {addingTag && (
                <div style={{ display: 'flex', gap: 4, alignItems: 'center' }}>
                  <select value={newTagRole} onChange={(e) => setNewTagRole(e.target.value)} style={{ ...selectStyle, fontSize: 11 }}>
                    <option value="">Select role...</option>
                    {availableTagRoles.map((r) => (
                      <option key={r} value={r}>{ROLE_NAMES[r]} ({ROLE_LABELS[r]})</option>
                    ))}
                  </select>
                  <button onClick={handleAddTag} disabled={!newTagRole} style={{ ...btnSecondary, fontSize: 11, padding: '3px 8px' }}>
                    Add &amp; Notify
                  </button>
                  <button onClick={() => { setAddingTag(false); setNewTagRole(''); }} style={{ ...btnSecondary, fontSize: 11, padding: '3px 8px' }}>
                    Cancel
                  </button>
                </div>
              )}
            </div>
            {/* Thinking status lines */}
            {ticket.tagged_roles.filter((tr) => thinkingRoles.has(tr.role)).map((tr) => (
              <div key={`thinking-${tr.role}`} style={{
                display: 'flex', alignItems: 'center', gap: 6, marginTop: 6,
                fontSize: 11, color: '#94a3b8',
              }}>
                <span className="spinner" style={{ width: 10, height: 10 }} />
                <span style={{ color: '#facc15', fontWeight: 600 }}>{ROLE_NAMES[tr.role] || tr.role}</span>
                <span>{thinkingRoles.get(tr.role)}</span>
              </div>
            ))}
          </div>

          {/* Metadata */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8, marginBottom: 16 }}>
            <div style={{ display: 'flex', gap: 24, fontSize: 13 }}>
              <div>
                <span style={{ color: '#64748b' }}>From: </span>
                <span style={{ fontWeight: 600 }}>
                  {ticket.from_role ? `${ROLE_NAMES[ticket.from_role] || ticket.from_role} (${ROLE_LABELS[ticket.from_role] || ticket.from_role})` : 'Unassigned'}
                </span>
              </div>
            </div>
            <div style={{ display: 'flex', gap: 24, fontSize: 12, color: '#64748b' }}>
              <div>Created: {new Date(ticket.created_at).toLocaleString()}</div>
              <div>Updated: {new Date(ticket.updated_at).toLocaleString()}</div>
            </div>
          </div>

          {/* Resolution */}
          {ticket.resolution && (
            <div style={{ marginBottom: 16 }}>
              <label style={{ ...labelStyle, marginTop: 0 }}>Resolution</label>
              <div style={{
                padding: 14, borderRadius: 8, background: '#0a2a1a',
                border: '1px solid #16a34a44', fontSize: 13, lineHeight: 1.6,
                whiteSpace: 'pre-wrap', color: '#4ade80',
              }}>
                {ticket.resolution}
              </div>
            </div>
          )}

          {/* Quick Status Actions */}
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 20 }}>
            {ticket.status === 'open' && (
              <button onClick={() => handleStatusChange('in_review')} style={{ ...btnSecondary, fontSize: 12 }}>
                Start Review
              </button>
            )}
            {ticket.status === 'debating' && (
              <span style={{ fontSize: 12, color: '#a78bfa', fontWeight: 600, padding: '8px 0' }}>
                Debate in progress...
              </span>
            )}
            {ticket.status === 'in_review' && (
              <button onClick={() => handleStatusChange('resolved')} style={{ ...btnSecondary, fontSize: 12, borderColor: '#16a34a', color: '#4ade80' }}>
                Mark Resolved
              </button>
            )}
            {ticket.status === 'resolved' && (
              <button onClick={() => handleStatusChange('closed')} style={{ ...btnSecondary, fontSize: 12 }}>
                Close Ticket
              </button>
            )}
            {ticket.status !== 'open' && ticket.status !== 'closed' && ticket.status !== 'debating' && (
              <button onClick={() => handleStatusChange('open')} style={{ ...btnSecondary, fontSize: 12 }}>
                Reopen
              </button>
            )}
            {ticket.tagged_roles.length >= 2 && ticket.status !== 'debating' && (
              <button
                onClick={async () => { await startTicketDebate(ticket.id); onUpdate(); }}
                style={{ ...btnSecondary, fontSize: 12, borderColor: '#7c3aed', color: '#a78bfa' }}
              >
                {ticket.comments.some((c) => c.debate_round != null) ? 'Re-debate' : 'Start Debate'}
              </button>
            )}
          </div>

          {/* ─── Action Spec Section ──────────────────────────────────── */}
          {(ticket.spec_status || ticket.status === 'in_review') && (
            <ActionSpecSection ticket={ticket} onUpdate={onUpdate} />
          )}

          {/* ─── Comments Section ─────────────────────────────────────── */}
          <div style={{
            borderTop: '1px solid #334155', paddingTop: 16,
          }}>
            <label style={{ ...labelStyle, marginTop: 0, marginBottom: 12 }}>
              Comments ({ticket.comments.length})
            </label>

            {/* Comment List */}
            <div style={{
              display: 'flex', flexDirection: 'column', gap: 8,
              maxHeight: 300, overflowY: 'auto', marginBottom: 12,
              paddingRight: 4,
            }}>
              {ticket.comments.length === 0 && (
                <div style={{ fontSize: 12, color: '#475569', padding: '8px 0' }}>
                  No comments yet. Tag Enders to prompt them, or add a comment below.
                </div>
              )}
              {(() => {
                let lastRound: number | null | undefined = undefined;
                return ticket.comments.map((c) => {
                  const showRoundHeader = c.debate_round != null && c.debate_round !== lastRound;
                  if (c.debate_round != null) lastRound = c.debate_round;
                  const isDebate = c.debate_round != null;
                  return (
                    <div key={c.id}>
                      {showRoundHeader && (
                        <div style={{
                          fontSize: 11, fontWeight: 700, color: '#7c3aed', padding: '6px 0 2px',
                          borderTop: c.debate_round! > 0 ? '1px solid #334155' : undefined,
                          marginTop: c.debate_round! > 0 ? 8 : 0,
                          textTransform: 'uppercase', letterSpacing: 0.5,
                        }}>
                          Round {c.debate_round! + 1}
                        </div>
                      )}
                      <div style={{
                        padding: '10px 14px', borderRadius: 8,
                        background: isDebate ? '#1a0f2e' : (c.from_role ? '#0f172a' : '#1a1a2e'),
                        border: `1px solid ${isDebate ? '#7c3aed44' : (c.from_role ? '#334155' : '#3b82f644')}`,
                        borderLeft: isDebate ? '3px solid #7c3aed' : undefined,
                      }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 4 }}>
                          <span style={{
                            fontSize: 12, fontWeight: 700,
                            color: isDebate ? '#c4b5fd' : (c.from_role ? '#60a5fa' : '#a78bfa'),
                          }}>
                            {c.from_role
                              ? `${ROLE_NAMES[c.from_role] || c.from_role} (${ROLE_LABELS[c.from_role] || c.from_role})`
                              : 'User'}
                          </span>
                          <span style={{ fontSize: 10, color: '#475569' }}>
                            {new Date(c.created_at).toLocaleString()}
                          </span>
                        </div>
                        <div style={{ fontSize: 13, lineHeight: 1.5, whiteSpace: 'pre-wrap', color: '#cbd5e1' }}>
                          {c.content}
                        </div>
                      </div>
                    </div>
                  );
                });
              })()}
              <div ref={commentsEndRef} />
            </div>

            {/* Add Comment */}
            <div style={{ display: 'flex', gap: 8, alignItems: 'flex-end' }}>
              <select
                value={commentRole}
                onChange={(e) => setCommentRole(e.target.value)}
                style={{ ...selectStyle, fontSize: 12, padding: '6px 8px', minWidth: 120 }}
              >
                <option value="">As User</option>
                {VALID_ROLES.map((r) => (
                  <option key={r} value={r}>{ROLE_NAMES[r]} ({ROLE_LABELS[r]})</option>
                ))}
              </select>
              <textarea
                value={commentText}
                onChange={(e) => setCommentText(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
                    e.preventDefault();
                    handlePostComment();
                  }
                }}
                placeholder="Add a comment... (Ctrl+Enter to send)"
                style={{
                  ...inputStyle, flex: 1, minHeight: 40, maxHeight: 100,
                  resize: 'vertical', fontSize: 13,
                }}
              />
              <button
                onClick={handlePostComment}
                disabled={!commentText.trim() || posting}
                style={{ ...btnPrimary, fontSize: 12, padding: '8px 14px', whiteSpace: 'nowrap' }}
              >
                {posting ? '...' : 'Post'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

// ─── Action Spec Section ────────────────────────────────────────────────────
function ActionSpecSection({ ticket, onUpdate }: { ticket: Ticket; onUpdate: () => void }) {
  const [acting, setActing] = useState(false);

  const specStatusColors: Record<string, { bg: string; color: string; label: string }> = {
    generating: { bg: '#eab30822', color: '#facc15', label: 'Generating...' },
    ready: { bg: '#16a34a22', color: '#4ade80', label: 'Ready' },
    approved: { bg: '#7c3aed22', color: '#a78bfa', label: 'Approved' },
    executing: { bg: '#7c3aed22', color: '#a78bfa', label: 'Executing...' },
    executed: { bg: '#3b82f622', color: '#60a5fa', label: 'Executed' },
    rejected: { bg: '#ef444422', color: '#f87171', label: 'Rejected' },
  };

  const statusInfo = ticket.spec_status ? specStatusColors[ticket.spec_status] : null;
  const isWorking = ticket.spec_status === 'generating' || ticket.spec_status === 'executing';

  const handleApprove = async () => {
    setActing(true);
    try { await approveSpec(ticket.id); onUpdate(); } catch { /* ignore */ }
    finally { setActing(false); }
  };

  const handleReject = async () => {
    setActing(true);
    try { await rejectSpec(ticket.id); onUpdate(); } catch { /* ignore */ }
    finally { setActing(false); }
  };

  const handleRegenerate = async () => {
    setActing(true);
    try { await regenerateSpec(ticket.id); onUpdate(); } catch { /* ignore */ }
    finally { setActing(false); }
  };

  return (
    <div style={{
      marginBottom: 20, padding: 16, borderRadius: 10,
      background: '#0f172a', border: '1px solid #334155',
    }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
        <label style={{ ...labelStyle, margin: 0, fontSize: 13 }}>Action Spec</label>
        {statusInfo && (
          <span style={{
            fontSize: 10, fontWeight: 700, padding: '2px 8px', borderRadius: 4,
            background: statusInfo.bg, color: statusInfo.color,
            animation: isWorking ? 'pulse 2s ease-in-out infinite' : undefined,
          }}>
            {isWorking && <span className="spinner" style={{ width: 8, height: 8, display: 'inline-block', marginRight: 4, verticalAlign: 'middle' }} />}
            {statusInfo.label}
          </span>
        )}
      </div>

      {/* Show spec content when available */}
      {ticket.action_spec && (
        <div style={{
          padding: 14, borderRadius: 8, background: '#1e293b',
          border: '1px solid #334155', marginBottom: 12,
          fontSize: 13, lineHeight: 1.6, color: '#cbd5e1',
          maxHeight: 300, overflowY: 'auto',
        }}>
          <ReactMarkdown>{ticket.action_spec}</ReactMarkdown>
        </div>
      )}

      {/* Working state */}
      {isWorking && !ticket.action_spec && (
        <div style={{
          display: 'flex', alignItems: 'center', gap: 8,
          padding: 14, fontSize: 13, color: '#94a3b8',
        }}>
          <span className="spinner" style={{ width: 14, height: 14 }} />
          {ticket.spec_status === 'generating'
            ? 'Nephtis (PM) is generating the action spec...'
            : 'Executing action spec...'}
        </div>
      )}

      {/* Buttons */}
      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
        {ticket.spec_status === 'ready' && (
          <>
            <button
              onClick={handleApprove}
              disabled={acting}
              style={{
                ...btnSecondary, fontSize: 12,
                borderColor: '#16a34a', color: '#4ade80',
              }}
            >
              {acting ? '...' : 'Approve & Execute'}
            </button>
            <button
              onClick={handleReject}
              disabled={acting}
              style={{
                ...btnSecondary, fontSize: 12,
                borderColor: '#ef4444', color: '#f87171',
              }}
            >
              Reject
            </button>
          </>
        )}

        {/* Generate button for in_review tickets with no spec */}
        {ticket.status === 'in_review' && !ticket.spec_status && (
          <button
            onClick={handleRegenerate}
            disabled={acting}
            style={{ ...btnSecondary, fontSize: 12, borderColor: '#eab308', color: '#facc15' }}
          >
            {acting ? '...' : 'Generate Action Spec'}
          </button>
        )}

        {/* Regenerate for ready/rejected/executed */}
        {ticket.spec_status && ['ready', 'executed'].includes(ticket.spec_status) && (
          <button
            onClick={handleRegenerate}
            disabled={acting}
            style={{ ...btnSecondary, fontSize: 12 }}
          >
            Regenerate
          </button>
        )}
      </div>
    </div>
  );
}

// ─── Create Ticket Modal ────────────────────────────────────────────────────
function CreateTicketModal({ onClose, onCreate }: { onClose: () => void; onCreate: () => void }) {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [ticketType, setTicketType] = useState('request');
  const [priority, setPriority] = useState('medium');
  const [fromRole, setFromRole] = useState('');
  const [taggedRoles, setTaggedRoles] = useState<Set<string>>(new Set());
  const [creating, setCreating] = useState(false);

  const toggleTag = (role: string) => {
    setTaggedRoles((prev) => {
      const next = new Set(prev);
      if (next.has(role)) next.delete(role);
      else next.add(role);
      return next;
    });
  };

  const handleCreate = async () => {
    if (!title.trim()) return;
    setCreating(true);
    try {
      await createTicket({
        title: title.trim(),
        description: description.trim(),
        ticket_type: ticketType,
        priority,
        from_role: fromRole || null,
        to_role: null,
        tagged_roles: [...taggedRoles],
      });
      onCreate();
    } catch { /* ignore */ }
    finally { setCreating(false); }
  };

  return (
    <div style={modalOverlay} onClick={(e) => { if (e.target === e.currentTarget) onClose(); }}>
      <div style={modalBox}>
        <h2 style={{ margin: '0 0 20px', fontSize: 20 }}>Create Ticket</h2>

        <label style={labelStyle}>Title</label>
        <input value={title} onChange={(e) => setTitle(e.target.value)} style={inputStyle} placeholder="Brief ticket title" autoFocus />

        <label style={labelStyle}>Description</label>
        <textarea value={description} onChange={(e) => setDescription(e.target.value)} style={{ ...inputStyle, minHeight: 100, resize: 'vertical' }} placeholder="Detailed description of the request, decision, or issue..." />

        <div style={{ display: 'flex', gap: 10, marginTop: 4 }}>
          <div style={{ flex: 1 }}>
            <label style={labelStyle}>Type</label>
            <select value={ticketType} onChange={(e) => setTicketType(e.target.value)} style={inputStyle}>
              {TICKET_TYPES.map((t) => <option key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</option>)}
            </select>
          </div>
          <div style={{ flex: 1 }}>
            <label style={labelStyle}>Priority</label>
            <select value={priority} onChange={(e) => setPriority(e.target.value)} style={inputStyle}>
              {TICKET_PRIORITIES.map((p) => <option key={p} value={p}>{p.charAt(0).toUpperCase() + p.slice(1)}</option>)}
            </select>
          </div>
        </div>

        <label style={labelStyle}>From (Requester)</label>
        <select value={fromRole} onChange={(e) => setFromRole(e.target.value)} style={inputStyle}>
          <option value="">User (you)</option>
          {VALID_ROLES.map((r) => <option key={r} value={r}>{ROLE_LABELS[r]} ({ROLE_NAMES[r]})</option>)}
        </select>

        <label style={labelStyle}>Tag Enders (will be notified)</label>
        <div style={{
          display: 'flex', gap: 6, flexWrap: 'wrap',
          padding: 10, borderRadius: 8, background: '#0f172a',
          border: '1px solid #334155', maxHeight: 140, overflowY: 'auto',
        }}>
          {VALID_ROLES.map((r) => {
            const isTagged = taggedRoles.has(r);
            return (
              <button
                key={r}
                type="button"
                onClick={() => toggleTag(r)}
                style={{
                  padding: '3px 10px', borderRadius: 6, fontSize: 11, fontWeight: 600,
                  border: `1px solid ${isTagged ? '#3b82f6' : '#334155'}`,
                  background: isTagged ? '#3b82f622' : 'transparent',
                  color: isTagged ? '#60a5fa' : '#64748b',
                  cursor: 'pointer', transition: 'all 0.15s',
                }}
              >
                {isTagged ? '@' : ''}{ROLE_NAMES[r]}
              </button>
            );
          })}
        </div>
        {taggedRoles.size > 0 && (
          <div style={{ fontSize: 11, color: '#60a5fa', marginTop: 4 }}>
            {taggedRoles.size} Ender{taggedRoles.size !== 1 ? 's' : ''} will be notified
          </div>
        )}

        <div style={{ display: 'flex', gap: 12, marginTop: 20, justifyContent: 'flex-end' }}>
          <button onClick={onClose} style={btnSecondary}>Cancel</button>
          <button onClick={handleCreate} style={btnPrimary} disabled={!title.trim() || creating}>
            {creating ? 'Creating...' : taggedRoles.size > 0 ? `Create & Notify ${taggedRoles.size}` : 'Create Ticket'}
          </button>
        </div>
      </div>
    </div>
  );
}

// ─── Shared Styles ──────────────────────────────────────────────────────────
const btnPrimary: React.CSSProperties = {
  padding: '8px 20px',
  borderRadius: 8,
  border: '1px solid #1e4a6f',
  background: '#1e3a5f',
  color: '#e2e8f0',
  fontWeight: 600,
  cursor: 'pointer',
  fontSize: 14,
};

const btnSecondary: React.CSSProperties = {
  padding: '8px 16px',
  borderRadius: 8,
  border: '1px solid #334155',
  background: '#1e293b',
  color: '#94a3b8',
  cursor: 'pointer',
  fontSize: 14,
};

const btnBack: React.CSSProperties = {
  padding: '6px 14px',
  borderRadius: 8,
  border: '1px solid #334155',
  background: 'transparent',
  color: '#94a3b8',
  cursor: 'pointer',
  fontSize: 13,
  fontWeight: 600,
};

const modalOverlay: React.CSSProperties = {
  position: 'fixed',
  inset: 0,
  background: 'rgba(0,0,0,0.6)',
  display: 'flex',
  alignItems: 'center',
  justifyContent: 'center',
  zIndex: 100,
};

const modalBox: React.CSSProperties = {
  background: '#1e293b',
  borderRadius: 16,
  padding: 28,
  width: '100%',
  maxWidth: 560,
  border: '1px solid #334155',
  maxHeight: '90vh',
  overflow: 'auto',
};

const labelStyle: React.CSSProperties = {
  display: 'block',
  fontSize: 13,
  fontWeight: 600,
  color: '#94a3b8',
  marginTop: 16,
  marginBottom: 4,
};

const inputStyle: React.CSSProperties = {
  width: '100%',
  padding: '8px 12px',
  borderRadius: 8,
  border: '1px solid #475569',
  background: '#0f172a',
  color: '#e2e8f0',
  fontSize: 14,
  boxSizing: 'border-box',
  fontFamily: 'inherit',
};

const selectStyle: React.CSSProperties = {
  padding: '4px 10px',
  borderRadius: 6,
  border: '1px solid #334155',
  background: '#0f172a',
  color: '#94a3b8',
  fontSize: 12,
  cursor: 'pointer',
};
