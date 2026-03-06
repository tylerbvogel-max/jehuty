import { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import ReactMarkdown from 'react-markdown';
import type { NeuronNode, NeuronStats } from '../services/api';
import { getNeuronTree, getNeuronStats } from '../services/api';

// Layer colors
const LAYER_COLORS: Record<string, string> = {
  domain: '#a78bfa',    // purple
  skillset: '#60a5fa',  // blue
  task: '#22d3ee',      // cyan
  leaf: '#4ade80',      // green
};

const LAYER_ICONS: Record<string, string> = {
  domain: '\u{1F310}',    // 🌐
  skillset: '\u{1F4DA}',  // 📚
  task: '\u{2699}\u{FE0F}', // ⚙️
  leaf: '\u{1F343}',      // 🍃
};

// --- Recursive tree node ---
function NeuronTreeNodeRow({
  node,
  expandedSet,
  toggleExpand,
  contentVisible,
  toggleContent,
  depth,
}: {
  node: NeuronNode;
  expandedSet: Set<string>;
  toggleExpand: (id: string) => void;
  contentVisible: Set<string>;
  toggleContent: (id: string) => void;
  depth: number;
}) {
  const hasChildren = node.children && node.children.length > 0;
  const isExpanded = expandedSet.has(node.id);
  const isLeaf = node.node_type === 'leaf';
  const showingContent = contentVisible.has(node.id);
  const color = LAYER_COLORS[node.node_type] || '#94a3b8';
  const icon = LAYER_ICONS[node.node_type] || '';

  const utilityPct = Math.round(node.avg_utility * 100);
  const utilityColor = node.avg_utility >= 0.7 ? '#4ade80'
    : node.avg_utility >= 0.4 ? '#facc15'
    : '#f87171';

  return (
    <div style={{ opacity: node.is_active ? 1 : 0.4 }}>
      {/* Row */}
      <div
        style={{
          display: 'flex', alignItems: 'center', gap: 8,
          padding: '8px 12px', marginLeft: depth * 24,
          borderLeft: `3px solid ${color}`,
          background: showingContent ? '#1e293b' : 'transparent',
          borderRadius: showingContent ? '8px 8px 0 0' : 0,
          cursor: 'pointer',
          transition: 'background 0.15s',
        }}
        onClick={() => {
          if (isLeaf && node.content) {
            toggleContent(node.id);
          } else if (hasChildren) {
            toggleExpand(node.id);
          }
        }}
        onMouseEnter={(e) => {
          if (!showingContent) (e.currentTarget as HTMLDivElement).style.background = '#1e293b88';
        }}
        onMouseLeave={(e) => {
          if (!showingContent) (e.currentTarget as HTMLDivElement).style.background = 'transparent';
        }}
      >
        {/* Chevron */}
        <span style={{ width: 16, fontSize: 12, color: '#64748b', flexShrink: 0, textAlign: 'center' }}>
          {hasChildren ? (isExpanded ? '\u25BE' : '\u25B8') : isLeaf ? '' : ''}
        </span>

        {/* Layer icon */}
        <span style={{ fontSize: 14, flexShrink: 0 }}>{icon}</span>

        {/* Label */}
        <span style={{
          fontSize: 14, fontWeight: isLeaf ? 400 : 600, color: '#e2e8f0',
          flex: 1, minWidth: 0, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap',
        }}>
          {node.label}
        </span>

        {/* Summary (non-leaf) */}
        {!isLeaf && node.summary && (
          <span style={{ fontSize: 11, color: '#64748b', maxWidth: 300, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
            {node.summary}
          </span>
        )}

        {/* Invocations badge */}
        {node.invocations > 0 && (
          <span style={{
            fontSize: 10, fontWeight: 700, padding: '2px 6px', borderRadius: 10,
            background: `${color}22`, color, border: `1px solid ${color}44`,
            flexShrink: 0,
          }}>
            {node.invocations}x
          </span>
        )}

        {/* Utility bar */}
        <div style={{
          width: 48, height: 6, borderRadius: 3,
          background: '#334155', flexShrink: 0, overflow: 'hidden',
          position: 'relative',
        }} title={`Utility: ${utilityPct}%`}>
          <div style={{
            width: `${utilityPct}%`, height: '100%', borderRadius: 3,
            background: utilityColor, transition: 'width 0.3s',
          }} />
        </div>
      </div>

      {/* Leaf content panel */}
      {isLeaf && showingContent && node.content && (
        <div style={{
          marginLeft: depth * 24 + 3,
          padding: '16px 20px',
          background: '#1e293b',
          borderLeft: `3px solid ${color}`,
          borderRadius: '0 0 8px 8px',
          borderTop: `1px solid ${color}22`,
          marginBottom: 4,
        }}>
          <div className="skill-markdown" style={{ fontSize: 13 }}>
            <ReactMarkdown>{node.content}</ReactMarkdown>
          </div>
        </div>
      )}

      {/* Children */}
      {hasChildren && isExpanded && (
        <div>
          {node.children.map((child) => (
            <NeuronTreeNodeRow
              key={child.id}
              node={child}
              expandedSet={expandedSet}
              toggleExpand={toggleExpand}
              contentVisible={contentVisible}
              toggleContent={toggleContent}
              depth={depth + 1}
            />
          ))}
        </div>
      )}
    </div>
  );
}

// --- Main view ---
export default function NeuronTreeView() {
  const navigate = useNavigate();
  const [tree, setTree] = useState<NeuronNode[]>([]);
  const [stats, setStats] = useState<NeuronStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [skillFilter, setSkillFilter] = useState<string>('');
  const [expandedSet, setExpandedSet] = useState<Set<string>>(new Set());
  const [contentVisible, setContentVisible] = useState<Set<string>>(new Set());

  const loadData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [treeRes, statsRes] = await Promise.all([
        getNeuronTree(skillFilter || undefined),
        getNeuronStats(),
      ]);
      setTree(treeRes.data);
      setStats(statsRes.data);
    } catch (err) {
      setError('Failed to load neuron data. Is the backend running?');
    } finally {
      setLoading(false);
    }
  }, [skillFilter]);

  useEffect(() => { loadData(); }, [loadData]);

  const toggleExpand = useCallback((id: string) => {
    setExpandedSet((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id); else next.add(id);
      return next;
    });
  }, []);

  const toggleContent = useCallback((id: string) => {
    setContentVisible((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id); else next.add(id);
      return next;
    });
  }, []);

  // Collect all node IDs for expand/collapse all
  const collectIds = useCallback((nodes: NeuronNode[]): string[] => {
    const ids: string[] = [];
    for (const n of nodes) {
      if (n.children && n.children.length > 0) {
        ids.push(n.id);
        ids.push(...collectIds(n.children));
      }
    }
    return ids;
  }, []);

  const expandAll = () => setExpandedSet(new Set(collectIds(tree)));
  const collapseAll = () => { setExpandedSet(new Set()); setContentVisible(new Set()); };

  return (
    <div style={{ padding: '24px 40px', maxWidth: 1000, margin: '0 auto', minHeight: '100vh' }}>
      {/* Header */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 16, marginBottom: 20 }}>
        <button onClick={() => navigate('/')} style={btnStyle}>&larr;</button>
        <div>
          <h1 style={{ margin: 0, fontSize: 28, fontWeight: 700, color: '#e2e8f0' }}>
            <span style={{ color: '#a78bfa' }}>Neuron Graph</span>
          </h1>
          <div style={{ fontSize: 12, color: '#64748b', marginTop: 2 }}>
            Biomimetic skill decomposition hierarchy
          </div>
        </div>
      </div>

      {/* Stats bar */}
      {stats && (
        <div style={{
          display: 'flex', gap: 12, marginBottom: 20, flexWrap: 'wrap',
        }}>
          {[
            { label: 'Total', value: stats.total_neurons, color: '#e2e8f0' },
            { label: 'Active', value: stats.active_neurons, color: '#4ade80' },
            { label: 'Domains', value: stats.by_layer.domain || 0, color: '#a78bfa' },
            { label: 'Skillsets', value: stats.by_layer.skillset || 0, color: '#60a5fa' },
            { label: 'Tasks', value: stats.by_layer.task || 0, color: '#22d3ee' },
            { label: 'Leaves', value: stats.by_layer.leaf || 0, color: '#4ade80' },
            { label: 'Firings', value: stats.total_firings, color: '#facc15' },
            { label: 'Edges', value: stats.total_edges, color: '#fb923c' },
          ].map((s) => (
            <div key={s.label} style={{
              background: '#1e293b', border: '1px solid #334155', borderRadius: 8,
              padding: '6px 14px', textAlign: 'center', minWidth: 60,
            }}>
              <div style={{ fontSize: 18, fontWeight: 700, color: s.color }}>{s.value}</div>
              <div style={{ fontSize: 10, color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.05em' }}>{s.label}</div>
            </div>
          ))}
        </div>
      )}

      {/* Controls */}
      <div style={{ display: 'flex', gap: 8, marginBottom: 16, alignItems: 'center', flexWrap: 'wrap' }}>
        {/* Skill filter */}
        <select
          value={skillFilter}
          onChange={(e) => setSkillFilter(e.target.value)}
          style={{
            background: '#1e293b', border: '1px solid #334155', borderRadius: 8,
            padding: '6px 12px', color: '#e2e8f0', fontSize: 13, cursor: 'pointer',
          }}
        >
          <option value="">All skills</option>
          {stats?.decomposed_skills.map((sk) => (
            <option key={sk} value={sk}>{sk}</option>
          ))}
        </select>

        <button onClick={expandAll} style={ctrlBtn}>Expand All</button>
        <button onClick={collapseAll} style={ctrlBtn}>Collapse All</button>
        <button onClick={loadData} style={ctrlBtn}>Refresh</button>

        {/* Token counter */}
        {stats && (
          <div style={{ marginLeft: 'auto', fontSize: 11, color: '#64748b' }}>
            Global tokens: <span style={{ color: '#a78bfa', fontWeight: 600 }}>{stats.global_token_counter.toLocaleString()}</span>
            {stats.last_consolidation_at > 0 && (
              <> &middot; Last consolidation: <span style={{ color: '#facc15' }}>{stats.last_consolidation_at.toLocaleString()}</span></>
            )}
          </div>
        )}
      </div>

      {/* Loading */}
      {loading && (
        <div style={{ padding: 40, textAlign: 'center', color: '#64748b' }}>
          Loading neuron graph...
        </div>
      )}

      {/* Error */}
      {error && (
        <div style={{ padding: 20, background: '#2a1215', border: '1px solid #dc262644', borderRadius: 8, color: '#fca5a5', fontSize: 14, marginBottom: 16 }}>
          {error}
        </div>
      )}

      {/* Empty state */}
      {!loading && !error && tree.length === 0 && (
        <div style={{
          padding: 48, textAlign: 'center',
          background: '#1e293b', borderRadius: 12, border: '1px solid #334155',
        }}>
          <div style={{ fontSize: 48, marginBottom: 16 }}>🧠</div>
          <h2 style={{ color: '#e2e8f0', marginBottom: 8, fontSize: 20, fontWeight: 600 }}>No neurons decomposed yet</h2>
          <p style={{ color: '#64748b', fontSize: 14, maxWidth: 500, margin: '0 auto', lineHeight: 1.6 }}>
            The neuron graph is empty. To populate it, trigger skill decomposition via the API:
          </p>
          <code style={{
            display: 'inline-block', marginTop: 16,
            background: '#0f172a', border: '1px solid #334155', borderRadius: 8,
            padding: '12px 20px', color: '#a78bfa', fontSize: 13,
            fontFamily: 'JetBrains Mono, monospace',
          }}>
            POST /neurons/decompose-all
          </code>
          <p style={{ color: '#475569', fontSize: 12, marginTop: 12 }}>
            This will use Claude to decompose each skill file into a hierarchy of neurons.
          </p>
        </div>
      )}

      {/* Tree */}
      {!loading && tree.length > 0 && (
        <div style={{
          background: '#0f172a', borderRadius: 12, border: '1px solid #334155',
          padding: '8px 0', overflow: 'hidden',
        }}>
          {tree.map((root) => (
            <NeuronTreeNodeRow
              key={root.id}
              node={root}
              expandedSet={expandedSet}
              toggleExpand={toggleExpand}
              contentVisible={contentVisible}
              toggleContent={toggleContent}
              depth={0}
            />
          ))}
        </div>
      )}

      {/* Legend */}
      <div style={{ marginTop: 20, display: 'flex', gap: 16, justifyContent: 'center', flexWrap: 'wrap' }}>
        {Object.entries(LAYER_COLORS).map(([type, color]) => (
          <div key={type} style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 11, color: '#64748b' }}>
            <span style={{ width: 12, height: 3, background: color, borderRadius: 2, display: 'inline-block' }} />
            <span>{LAYER_ICONS[type]} {type}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

const btnStyle: React.CSSProperties = {
  padding: '8px 14px', borderRadius: 8, border: '1px solid #475569',
  background: 'transparent', color: '#cbd5e1', cursor: 'pointer', fontSize: 16, fontWeight: 600,
};

const ctrlBtn: React.CSSProperties = {
  padding: '6px 12px', borderRadius: 6, border: '1px solid #334155',
  background: '#1e293b', color: '#94a3b8', cursor: 'pointer', fontSize: 12,
};
