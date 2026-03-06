import { useState, useEffect, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { ROLE_LABELS, ROLE_NAMES } from '../services/api';
import axios from 'axios';

const api = axios.create({ baseURL: '' });

// ─── Model display metadata ───────────────────────────────────────────────────

const MODEL_META: Record<string, { label: string; color: string }> = {
  'claude-opus-4-6':          { label: 'Opus 4.6',   color: '#a78bfa' },
  'claude-sonnet-4-6':        { label: 'Sonnet 4.6', color: '#f59e0b' },
  'claude-haiku-4-5':         { label: 'Haiku 4.5',  color: '#4ade80' },
  'claude-opus-4-5':          { label: 'Opus 4.5',   color: '#8b5cf6' },
  'claude-opus-4-1':          { label: 'Opus 4.1',   color: '#7c3aed' },
  'claude-sonnet-4-5':        { label: 'Sonnet 4.5', color: '#d97706' },
  'claude-sonnet-4-0':        { label: 'Sonnet 4',   color: '#b45309' },
  'claude-opus-4-0':          { label: 'Opus 4',     color: '#6d28d9' },
  'claude-3-haiku-20240307':  { label: 'Haiku 3',    color: '#22c55e' },
  // legacy aliases
  'claude-haiku-4-5-20251001':  { label: 'Haiku 4.5', color: '#4ade80' },
  'claude-sonnet-4-5-20250514': { label: 'Sonnet 4.5', color: '#d97706' },
};

function modelLabel(id: string): string {
  return MODEL_META[id]?.label ?? id;
}
function modelColor(id: string): string {
  return MODEL_META[id]?.color ?? '#64748b';
}

function formatTokens(n: number): string {
  if (n >= 1_000_000) return (n / 1_000_000).toFixed(1) + 'M';
  if (n >= 1_000)     return (n / 1_000).toFixed(1) + 'K';
  return String(n);
}

// ─── Types ───────────────────────────────────────────────────────────────────

interface MatrixCell {
  role: string;
  model: string;
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
  messages: number;
}

interface MatrixResponse {
  cells: MatrixCell[];
  roles: string[];
  models: string[];
}

// ─── Tooltip state ───────────────────────────────────────────────────────────

type TooltipState = {
  x: number;
  y: number;
  cell: MatrixCell;
} | null;

// ─── Component ───────────────────────────────────────────────────────────────

export default function AnalyticsView() {
  const [data, setData] = useState<MatrixResponse | null>(null);
  const [days, setDays] = useState(30);
  const [loading, setLoading] = useState(true);
  const [evaluating, setEvaluating] = useState(false);
  const [evaluation, setEvaluation] = useState<string | null>(null);
  const [tooltip, setTooltip] = useState<TooltipState>(null);
  const navigate = useNavigate();

  useEffect(() => {
    setLoading(true);
    api.get<MatrixResponse>(`/analytics/token-matrix?days=${days}`)
      .then((res) => setData(res.data))
      .catch(() => setData({ cells: [], roles: [], models: [] }))
      .finally(() => setLoading(false));
  }, [days]);

  // Build lookup: role+model → cell
  const cellMap = useMemo(() => {
    if (!data) return {};
    const map: Record<string, MatrixCell> = {};
    for (const c of data.cells) {
      map[`${c.role}::${c.model}`] = c;
    }
    return map;
  }, [data]);

  // Max tokens across all cells — used to scale bubble sizes
  const maxTokens = useMemo(() => {
    if (!data || data.cells.length === 0) return 1;
    return Math.max(...data.cells.map((c) => c.total_tokens), 1);
  }, [data]);

  // Total tokens across all cells for summary
  const totalTokens = useMemo(() => {
    if (!data) return 0;
    return data.cells.reduce((s, c) => s + c.total_tokens, 0);
  }, [data]);

  // Token totals per role (for Y-axis label)
  const roleTotals = useMemo(() => {
    if (!data) return {};
    const map: Record<string, number> = {};
    for (const c of data.cells) {
      map[c.role] = (map[c.role] || 0) + c.total_tokens;
    }
    return map;
  }, [data]);

  // Bubble radius: min 4px when tiny, max 40px at maxTokens
  const bubbleRadius = (tokens: number) => {
    if (tokens <= 0) return 0;
    const MIN_R = 5;
    const MAX_R = 40;
    // Square-root scaling so large values don't dwarf everything
    return MIN_R + (MAX_R - MIN_R) * Math.sqrt(tokens / maxTokens);
  };

  const handleEvaluate = async () => {
    setEvaluating(true);
    try {
      const res = await api.post<{ evaluation: string }>('/analytics/evaluate', { days });
      setEvaluation(res.data.evaluation);
    } catch {
      setEvaluation('Evaluation request failed.');
    } finally {
      setEvaluating(false);
    }
  };

  const hasData = data && data.cells.length > 0;

  return (
    <div style={{ padding: '24px', maxWidth: 1400, margin: '0 auto' }}>
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <button onClick={() => navigate('/')} style={btnBack}>&larr;</button>
          <div>
            <h1 style={{ margin: 0, fontSize: 24, fontWeight: 700 }}>Token Usage</h1>
            <p style={{ margin: '2px 0 0', fontSize: 13, color: '#64748b' }}>Ender × Model matrix • bubble size = tokens spent</p>
          </div>
        </div>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
          <button
            onClick={handleEvaluate}
            disabled={evaluating}
            style={{ ...selectStyle, cursor: 'pointer', background: '#1e293b', border: '1px solid #7c3aed', color: '#a78bfa', fontWeight: 600 }}
          >
            {evaluating ? 'Evaluating...' : 'Evaluate'}
          </button>
          <select value={days} onChange={(e) => setDays(Number(e.target.value))} style={selectStyle}>
            <option value={1}>Last 24h</option>
            <option value={7}>Last 7 days</option>
            <option value={14}>Last 14 days</option>
            <option value={30}>Last 30 days</option>
            <option value={60}>Last 60 days</option>
            <option value={90}>Last 90 days</option>
          </select>
        </div>
      </div>

      {loading ? (
        <div style={{ color: '#64748b', padding: 60, textAlign: 'center' }}>Loading...</div>
      ) : !hasData ? (
        <div style={{ color: '#64748b', padding: 60, textAlign: 'center' }}>
          <div style={{ fontSize: 32, marginBottom: 12 }}>○</div>
          No token usage data for the selected period.
          <br />
          <span style={{ fontSize: 12, color: '#475569' }}>Send messages to Enders to see usage appear here.</span>
        </div>
      ) : (
        <>
          {/* Summary chips */}
          <div style={{ display: 'flex', gap: 12, marginBottom: 24, flexWrap: 'wrap' }}>
            <div style={chipStyle}>
              <span style={chipLabel}>Total Tokens</span>
              <span style={{ ...chipValue, color: '#60a5fa' }}>{formatTokens(totalTokens)}</span>
            </div>
            <div style={chipStyle}>
              <span style={chipLabel}>Active Enders</span>
              <span style={{ ...chipValue, color: '#a78bfa' }}>{data.roles.length}</span>
            </div>
            <div style={chipStyle}>
              <span style={chipLabel}>Models Used</span>
              <span style={{ ...chipValue, color: '#f59e0b' }}>{data.models.length}</span>
            </div>
            <div style={chipStyle}>
              <span style={chipLabel}>Timeframe</span>
              <span style={{ ...chipValue, color: '#4ade80' }}>
                {days === 1 ? '24h' : `${days}d`}
              </span>
            </div>
          </div>

          {/* Bubble Grid */}
          <div style={{
            background: '#0f172a',
            borderRadius: 12,
            border: '1px solid #334155',
            overflowX: 'auto',
            marginBottom: 24,
          }}>
            <table style={{ borderCollapse: 'collapse', width: '100%', minWidth: 600 }}>
              <thead>
                <tr>
                  {/* Top-left corner */}
                  <th style={{
                    padding: '12px 16px',
                    textAlign: 'left',
                    fontSize: 11,
                    color: '#475569',
                    fontWeight: 600,
                    textTransform: 'uppercase',
                    letterSpacing: '0.05em',
                    borderBottom: '1px solid #1e293b',
                    width: 160,
                  }}>
                    Ender ↓ · Model →
                  </th>
                  {/* Model column headers */}
                  {data.models.map((modelId) => (
                    <th key={modelId} style={{
                      padding: '12px 8px',
                      textAlign: 'center',
                      borderBottom: '1px solid #1e293b',
                      borderLeft: '1px solid #1e293b',
                      minWidth: 90,
                    }}>
                      <div style={{
                        fontSize: 11,
                        fontWeight: 700,
                        color: modelColor(modelId),
                        whiteSpace: 'nowrap',
                      }}>
                        {modelLabel(modelId)}
                      </div>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {data.roles.map((roleKey) => {
                  const rowTotal = roleTotals[roleKey] || 0;
                  return (
                    <tr key={roleKey} style={{ borderBottom: '1px solid #1e293b' }}>
                      {/* Row label: Ender name */}
                      <td style={{
                        padding: '8px 16px',
                        borderRight: '1px solid #1e293b',
                        whiteSpace: 'nowrap',
                      }}>
                        <div style={{ fontSize: 13, fontWeight: 600, color: '#e2e8f0' }}>
                          {ROLE_NAMES[roleKey] || roleKey}
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginTop: 2 }}>
                          <span style={{ fontSize: 10, color: '#475569' }}>
                            {ROLE_LABELS[roleKey] || roleKey}
                          </span>
                          {rowTotal > 0 && (
                            <span style={{ fontSize: 10, color: '#64748b', fontVariantNumeric: 'tabular-nums' }}>
                              · {formatTokens(rowTotal)}
                            </span>
                          )}
                        </div>
                      </td>
                      {/* Bubble cells */}
                      {data.models.map((modelId) => {
                        const cell = cellMap[`${roleKey}::${modelId}`];
                        const r = cell ? bubbleRadius(cell.total_tokens) : 0;
                        const col = modelColor(modelId);
                        return (
                          <td
                            key={modelId}
                            style={{
                              textAlign: 'center',
                              verticalAlign: 'middle',
                              padding: 0,
                              height: 88,
                              borderLeft: '1px solid #1e293b',
                              position: 'relative',
                            }}
                            onMouseEnter={(e) => {
                              if (cell) {
                                const rect = e.currentTarget.getBoundingClientRect();
                                setTooltip({
                                  x: rect.left + rect.width / 2,
                                  y: rect.top - 8,
                                  cell,
                                });
                              }
                            }}
                            onMouseLeave={() => setTooltip(null)}
                          >
                            {r > 0 ? (
                              <div style={{
                                width: r * 2,
                                height: r * 2,
                                borderRadius: '50%',
                                background: col + '33',
                                border: `2px solid ${col}`,
                                display: 'inline-flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                transition: 'transform 0.15s',
                                cursor: 'default',
                              }}
                                onMouseEnter={(e) => { (e.currentTarget as HTMLDivElement).style.transform = 'scale(1.15)'; }}
                                onMouseLeave={(e) => { (e.currentTarget as HTMLDivElement).style.transform = 'scale(1)'; }}
                              >
                                {r >= 18 && (
                                  <span style={{ fontSize: 9, fontWeight: 700, color: col }}>
                                    {formatTokens(cell!.total_tokens)}
                                  </span>
                                )}
                              </div>
                            ) : (
                              <div style={{ width: 4, height: 4, borderRadius: '50%', background: '#1e293b', display: 'inline-block' }} />
                            )}
                          </td>
                        );
                      })}
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          {/* Legend */}
          <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap', marginBottom: 24, alignItems: 'center' }}>
            <span style={{ fontSize: 12, color: '#475569', fontWeight: 600 }}>Models:</span>
            {data.models.map((modelId) => (
              <div key={modelId} style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
                <div style={{ width: 10, height: 10, borderRadius: '50%', background: modelColor(modelId), border: `2px solid ${modelColor(modelId)}` }} />
                <span style={{ fontSize: 12, color: '#94a3b8' }}>{modelLabel(modelId)}</span>
              </div>
            ))}
          </div>

          {/* Evaluate panel */}
          {evaluation && (
            <div style={{ background: '#1e293b', borderRadius: 12, border: '1px solid #7c3aed44', padding: 20, marginBottom: 24 }}>
              <h3 style={{ fontSize: 16, fontWeight: 600, color: '#a78bfa', marginTop: 0, marginBottom: 12 }}>
                Testament Evaluation
              </h3>
              <pre style={{ whiteSpace: 'pre-wrap', wordBreak: 'break-word', fontSize: 13, lineHeight: 1.6, color: '#cbd5e1', fontFamily: 'inherit', margin: 0 }}>
                {evaluation}
              </pre>
            </div>
          )}
        </>
      )}

      {/* Tooltip — portal-style, fixed to viewport */}
      {tooltip && (
        <div style={{
          position: 'fixed',
          left: tooltip.x,
          top: tooltip.y,
          transform: 'translate(-50%, -100%)',
          background: '#0f172a',
          border: '1px solid #334155',
          borderRadius: 8,
          padding: '10px 14px',
          pointerEvents: 'none',
          zIndex: 9999,
          minWidth: 180,
          boxShadow: '0 4px 20px rgba(0,0,0,0.5)',
        }}>
          <div style={{ fontWeight: 700, color: '#e2e8f0', marginBottom: 6, fontSize: 13 }}>
            {ROLE_NAMES[tooltip.cell.role] || tooltip.cell.role}
            {' · '}
            <span style={{ color: modelColor(tooltip.cell.model) }}>{modelLabel(tooltip.cell.model)}</span>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'auto auto', gap: '3px 12px', fontSize: 12 }}>
            <span style={{ color: '#64748b' }}>Total tokens</span>
            <span style={{ color: '#e2e8f0', fontVariantNumeric: 'tabular-nums', textAlign: 'right' }}>
              {tooltip.cell.total_tokens.toLocaleString()}
            </span>
            <span style={{ color: '#64748b' }}>Input</span>
            <span style={{ color: '#60a5fa', fontVariantNumeric: 'tabular-nums', textAlign: 'right' }}>
              {tooltip.cell.input_tokens.toLocaleString()}
            </span>
            <span style={{ color: '#64748b' }}>Output</span>
            <span style={{ color: '#f472b6', fontVariantNumeric: 'tabular-nums', textAlign: 'right' }}>
              {tooltip.cell.output_tokens.toLocaleString()}
            </span>
            <span style={{ color: '#64748b' }}>Messages</span>
            <span style={{ color: '#94a3b8', fontVariantNumeric: 'tabular-nums', textAlign: 'right' }}>
              {tooltip.cell.messages}
            </span>
          </div>
        </div>
      )}
    </div>
  );
}

// ─── Styles ───────────────────────────────────────────────────────────────────

const btnBack: React.CSSProperties = {
  padding: '6px 12px',
  borderRadius: 8,
  border: '1px solid #475569',
  background: 'transparent',
  color: '#cbd5e1',
  cursor: 'pointer',
  fontSize: 18,
};

const selectStyle: React.CSSProperties = {
  padding: '8px 12px',
  borderRadius: 8,
  border: '1px solid #475569',
  background: '#0f172a',
  color: '#e2e8f0',
  fontSize: 14,
};

const chipStyle: React.CSSProperties = {
  background: '#1e293b',
  borderRadius: 8,
  border: '1px solid #334155',
  padding: '8px 16px',
  display: 'flex',
  flexDirection: 'column',
  gap: 2,
};

const chipLabel: React.CSSProperties = {
  fontSize: 11,
  color: '#64748b',
  fontWeight: 600,
  textTransform: 'uppercase',
  letterSpacing: '0.05em',
};

const chipValue: React.CSSProperties = {
  fontSize: 22,
  fontWeight: 700,
};
