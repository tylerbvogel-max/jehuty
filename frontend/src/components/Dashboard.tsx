import { useState, useEffect, useCallback, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import type { Agent, Ticket, ContextUsageEntry } from '../services/api';
import { getAgents, activateRole, deactivateRole, dismissAllAgents, updateRole, selectProject, getRecentProjects, getTickets, getSkillMappings, restartServer, getContextUsage, VALID_ROLES, ROLE_LABELS, ROLE_NAMES, PRIORITY_COLORS, STATUS_LABELS } from '../services/api';
import { wsClient } from '../services/websocket';
import { SKILL_INFO, SKILL_SHORT_LABELS } from '../data/skills';

// --- Process flow topology (3 layers) ---
// Jehuty layer (vision coherence) — top, centered
const JEHUTY_ROLE = 'ceo'; // Jehuty — Vision Coherence Officer
// Oversight layer (governance + knowledge) — second row
const OVERSIGHT_ROLES = ['agent-resources', 'researcher', 'critic', 'ops-finance'];
// Process layer (aerospace value stream) — bottom row, L→R
const PROCESS_ROLES = ['growth', 'sales', 'engineer', 'cto', 'orchestrator', 'qa'];
// Note: old keys → new roles: growth=Bids&BD, sales=Contracts, engineer=Design,
//   cto=Manufacturing, orchestrator=Operations, qa=QA/RCCA

const CHART_ROLES = [JEHUTY_ROLE, ...OVERSIGHT_ROLES, ...PROCESS_ROLES];

// Layer assignments
const LAYER: Record<string, string> = { [JEHUTY_ROLE]: 'jehuty' };
OVERSIGHT_ROLES.forEach(r => LAYER[r] = 'oversight');
PROCESS_ROLES.forEach(r => LAYER[r] = 'process');

// Layer Y positions (normalized 0-1)
const LAYER_Y: Record<string, number> = { jehuty: 0.15, oversight: 0.36, process: 0.72 };

// Process X positions (evenly spread left-to-right)
const PROCESS_X: Record<string, number> = {
  growth: 0.10,        // Bids & BD
  sales: 0.26,         // Contracts
  engineer: 0.42,      // Prototype Design
  cto: 0.58,           // Manufacturing Planning
  orchestrator: 0.74,  // Operations
  qa: 0.90,            // QA/RCCA
};

// Oversight spread horizontally (4 roles evenly)
const OVERSIGHT_X: Record<string, number> = {
  'agent-resources': 0.20, // Resource Allocation (Testament)
  researcher: 0.40,        // Knowledge Steward (Anubis)
  critic: 0.60,            // Conflict Resolution (Neith)
  'ops-finance': 0.80,     // Audit Compliance (Isis)
};

function buildInitPositions(): Record<string, [number, number]> {
  const pos: Record<string, [number, number]> = {};
  pos[JEHUTY_ROLE] = [0.50, LAYER_Y.jehuty]; // centered at top
  for (const r of OVERSIGHT_ROLES) pos[r] = [OVERSIGHT_X[r], LAYER_Y.oversight];
  for (const r of PROCESS_ROLES) pos[r] = [PROCESS_X[r], LAYER_Y.process];
  return pos;
}
const INIT_POS = buildInitPositions();

// Forward value stream flow (solid arrows L→R)
const FLOW_EDGES: [string, string][] = [
  ['growth', 'sales'],       // Bids → Contracts
  ['sales', 'engineer'],     // Contracts → Design
  ['engineer', 'cto'],       // Design → Manufacturing
  ['cto', 'orchestrator'],   // Manufacturing → Operations
  ['orchestrator', 'qa'],    // Operations → QA/RCCA
];

// AS9145 feedback loops (dashed arrows, curved below)
const FEEDBACK_EDGES: [string, string][] = [
  ['orchestrator', 'cto'],   // Ops → Mfg (process issues)
  ['cto', 'engineer'],       // Mfg → Design (DFM issues)
  ['qa', 'engineer'],        // QA → Design (nonconformance)
  ['sales', 'engineer'],     // Contracts → Design (change requests)
];

// Physics constants — anchor-spring model
const P = {
  repulsion: 10000,          // moderate push — prevents overlap
  damping: 0.82,             // settle fast
  springBase: 0.015,         // base spring pull toward anchor
  springProcess: 0.025,      // stronger for process nodes (maintain order)
  springProcessX: 0.02,      // extra X-axis pull for process L→R ordering
  wobbleAmp: 0.025,          // gentle ambient drift (lighter than orbital)
  wobbleFreq: 0.10,
  boundaryPad: 90,
  maxForce: 1.0,
  velocityFloor: 0.015,
};

// Node radii for repulsion (same size for all — no CEO special)
const NODE_RADIUS = 70;
const TICKET_RADIUS = 60;

const TYPE_ICONS: Record<string, string> = {
  request: '\u2709', decision: '\u2696', bug: '\uD83D\uDC1B', blocker: '\uD83D\uDEA7', review: '\uD83D\uDD0D',
};

const TICKET_LINE_COLORS: Record<string, string> = {
  debating: '#7c3aed',
  open: '#3b82f6',
  in_review: '#f59e0b',
  resolved: '#4ade80',
  closed: '#64748b',
};

const TICKET_BADGE_STYLES: Record<string, { bg: string; color: string }> = {
  open: { bg: '#3b82f622', color: '#60a5fa' },
  debating: { bg: '#7c3aed33', color: '#a78bfa' },
  in_review: { bg: '#f59e0b22', color: '#fbbf24' },
  resolved: { bg: '#4ade8022', color: '#4ade80' },
  closed: { bg: '#64748b22', color: '#94a3b8' },
};

interface PhysNode {
  x: number; y: number;
  vx: number; vy: number;
  layer: string;
  phaseX: number; phaseY: number; // wobble phase offsets
}

const STATUS_COLORS: Record<string, string> = {
  idle: '#4ade80', running: '#facc15', error: '#f87171', completed: '#94a3b8',
};

interface RoleSlot {
  role: string; label: string; frameName: string; agent: Agent | null;
}

function buildSlotMap(agents: Agent[]): Record<string, RoleSlot> {
  const map: Record<string, RoleSlot> = {};
  for (const role of VALID_ROLES) {
    const agent = agents.find((a) => a.role === role) || null;
    map[role] = { role, label: ROLE_LABELS[role] || role, frameName: ROLE_NAMES[role] || role, agent };
  }
  return map;
}

export default function Dashboard() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [showActivateModal, setShowActivateModal] = useState(false);
  const [modelId, setModelId] = useState('claude-opus-4-6');
  const [role, setRole] = useState('');
  const [projectDir, setProjectDir] = useState('');
  const [recentProjects, setRecentProjects] = useState<{ path: string; name: string }[]>([]);
  const [projectContext, setProjectContext] = useState<{ name: string; content: string }[] | null>(null);
  const [activatingRole, setActivatingRole] = useState<string | null>(null);
  const [showManageModal, setShowManageModal] = useState(false);
  const [dismissing, setDismissing] = useState<Set<string>>(new Set());
  const [unreadRoles, setUnreadRoles] = useState<Set<string>>(() => {
    try { const s = localStorage.getItem('jehuty:unread-roles'); return s ? new Set(JSON.parse(s)) : new Set(); }
    catch { return new Set(); }
  });
  const [claudeStatus, setClaudeStatus] = useState<{ ok: boolean; incidents: { title: string; status: string }[] } | null>(null);
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [wsConnected, setWsConnected] = useState(false);
  const [contextUsage, setContextUsage] = useState<Record<string, ContextUsageEntry>>({});
  const [roleSkills, setRoleSkills] = useState<Record<string, string[]>>({});
  const navigate = useNavigate();

  // Physics refs (not React state — updated in rAF, no re-renders)
  const containerRef = useRef<HTMLDivElement>(null);
  const physicsRef = useRef<Record<string, PhysNode>>({});
  const nodeEls = useRef<Map<string, HTMLDivElement>>(new Map());
  const ticketGlowLineEls = useRef<Map<string, SVGLineElement>>(new Map());
  const ticketMainLineEls = useRef<Map<string, SVGLineElement>>(new Map());
  const flowLineEls = useRef<Map<string, SVGLineElement>>(new Map());
  const feedbackPathEls = useRef<Map<string, SVGPathElement>>(new Map());
  const animRef = useRef<number>(0);
  const initializedRef = useRef(false);
  const dragRef = useRef<{ role: string; offsetX: number; offsetY: number; startX: number; startY: number; moved: boolean } | null>(null);
  const jehutyVideoRef = useRef<HTMLVideoElement>(null);
  const ticketsRef = useRef<Ticket[]>([]);
  const roleSkillsRef = useRef<Record<string, string[]>>({});
  const activeRolesRef = useRef<Set<string>>(new Set());

  // --- Data loading ---
  const loadAgents = useCallback(async () => { const res = await getAgents(); setAgents(res.data); }, []);
  const loadTickets = useCallback(async () => {
    try {
      const res = await getTickets();
      setTickets(res.data.filter((t: Ticket) => t.status !== 'closed'));
    } catch { /* ignore */ }
  }, []);

  const loadSkillMappings = useCallback(async () => {
    try {
      const res = await getSkillMappings();
      setRoleSkills(res.data.role_skills);
    } catch { /* ignore */ }
  }, []);

  // Re-sync unread roles from localStorage whenever component mounts or page gains focus
  useEffect(() => {
    const syncUnread = () => {
      try {
        const s = localStorage.getItem('jehuty:unread-roles');
        setUnreadRoles(s ? new Set<string>(JSON.parse(s)) : new Set<string>());
      } catch { /* ignore */ }
    };
    syncUnread();
    window.addEventListener('focus', syncUnread);
    return () => window.removeEventListener('focus', syncUnread);
  }, []);

  useEffect(() => {
    loadAgents();
    loadTickets();
    loadSkillMappings();
    getContextUsage().then((res) => setContextUsage(res.data.usage || {})).catch(() => {});
    getRecentProjects().then((res) => setRecentProjects(res.data));
    const fetchStatus = () => fetch('/api/claude-status').then(r => r.json()).then(setClaudeStatus).catch(() => {});
    fetchStatus();
    const statusInterval = setInterval(fetchStatus, 2 * 60 * 1000);

    wsClient.connect();
    const unsubConn = wsClient.onConnectionChange((connected) => setWsConnected(connected));
    const unsubStatus = wsClient.onStatusChange((agentId, status) => {
      setAgents((prev) => prev.map((a) => (a.id === agentId ? { ...a, status } : a)));
    });
    const unsubMsg = wsClient.onNewMessage((_agentId, roleKey) => {
      if (roleKey) {
        setUnreadRoles((prev) => { const next = new Set(prev); next.add(roleKey); localStorage.setItem('jehuty:unread-roles', JSON.stringify([...next])); return next; });
        // Refresh context usage on new messages
        getContextUsage().then((res) => setContextUsage(res.data.usage || {})).catch(() => {});
      }
    });
    const unsubDismiss = wsClient.onDismiss((agentId) => { setAgents((prev) => prev.filter((a) => a.id !== agentId)); });
    const unsubModel = wsClient.onModelChange((agentId, mid) => { setAgents((prev) => prev.map((a) => (a.id === agentId ? { ...a, model_id: mid } : a))); });
    const unsubMaxTokens = wsClient.onMaxTokensChange((agentId, mt) => { setAgents((prev) => prev.map((a) => (a.id === agentId ? { ...a, max_output_tokens: mt } : a))); });
    const unsubTicket = wsClient.onTicketChange(() => { loadTickets(); });

    return () => { unsubConn(); unsubStatus(); unsubMsg(); unsubDismiss(); unsubModel(); unsubMaxTokens(); unsubTicket(); clearInterval(statusInterval); };
  }, [loadAgents, loadTickets]);

  // --- Physics simulation (anchor-spring model) ---
  useEffect(() => {
    const step = () => {
      const container = containerRef.current;
      if (!container) { animRef.current = requestAnimationFrame(step); return; }
      const { width: W, height: H } = container.getBoundingClientRect();

      // Initialize on first frame
      if (!initializedRef.current) {
        const nodes: Record<string, PhysNode> = {};
        for (const id of CHART_ROLES) {
          const [fx, fy] = INIT_POS[id] || [0.5, 0.5];
          nodes[id] = {
            x: fx * W, y: fy * H,
            vx: 0, vy: 0,
            layer: LAYER[id] || 'process',
            phaseX: Math.random() * Math.PI * 2,
            phaseY: Math.random() * Math.PI * 2,
          };
        }
        physicsRef.current = nodes;
        initializedRef.current = true;
      }

      const nodes = physicsRef.current;
      const time = Date.now() * 0.001;

      // --- Anchor-spring physics for all org nodes ---
      for (const id of CHART_ROLES) {
        if (dragRef.current?.role === id) continue;
        const layer = nodes[id].layer;

        let fx = 0, fy = 0;

        // Spring pull toward anchor position
        const anchor = INIT_POS[id];
        if (anchor) {
          const anchorX = anchor[0] * W;
          const anchorY = anchor[1] * H;
          const springK = layer === 'process' ? P.springProcess : P.springBase;
          fx += springK * (anchorX - nodes[id].x);
          fy += springK * (anchorY - nodes[id].y);

          // Process nodes: extra X-anchoring to maintain L→R order
          if (layer === 'process') {
            fx += P.springProcessX * (anchorX - nodes[id].x);
          }
        }

        // Repulsion from all other org nodes
        const skillTabExtend = 60;
        for (const otherId of CHART_ROLES) {
          if (otherId === id) continue;
          const other = nodes[otherId];
          const dx = nodes[id].x - other.x;
          const dy = nodes[id].y - other.y;
          const dist2 = dx * dx + dy * dy || 1;
          const dist = Math.sqrt(dist2);
          let minDist = NODE_RADIUS * 2 + 20;
          const otherHasSkills = activeRolesRef.current.has(otherId) && (roleSkillsRef.current[otherId]?.length || 0) > 0;
          const thisHasSkills = activeRolesRef.current.has(id) && (roleSkillsRef.current[id]?.length || 0) > 0;
          if (otherHasSkills && dx > 0) minDist += skillTabExtend;
          if (thisHasSkills && dx < 0) minDist += skillTabExtend;
          const repForce = dist < minDist ? P.repulsion * 3 / dist2 : P.repulsion / dist2;
          fx += repForce * dx / dist;
          fy += repForce * dy / dist;
        }

        // Ambient wobble
        fx += Math.sin(time * P.wobbleFreq + nodes[id].phaseX) * P.wobbleAmp;
        fy += Math.cos(time * P.wobbleFreq * 0.8 + nodes[id].phaseY) * P.wobbleAmp * 0.7;

        // Soft edge repulsion
        const edgeZone = 140;
        const edgeStrength = 0.8;
        const nx = nodes[id].x, ny = nodes[id].y;
        if (nx < edgeZone) fx += edgeStrength * ((edgeZone - nx) / edgeZone);
        if (nx > W - edgeZone) fx -= edgeStrength * ((nx - (W - edgeZone)) / edgeZone);
        if (ny < edgeZone) fy += edgeStrength * ((edgeZone - ny) / edgeZone);
        if (ny > H - edgeZone) fy -= edgeStrength * ((ny - (H - edgeZone)) / edgeZone);

        // Clamp force
        fx = Math.max(-P.maxForce, Math.min(P.maxForce, fx));
        fy = Math.max(-P.maxForce, Math.min(P.maxForce, fy));

        // Update velocity
        nodes[id].vx = (nodes[id].vx + fx) * P.damping;
        nodes[id].vy = (nodes[id].vy + fy) * P.damping;
        if (Math.abs(nodes[id].vx) < P.velocityFloor) nodes[id].vx = 0;
        if (Math.abs(nodes[id].vy) < P.velocityFloor) nodes[id].vy = 0;
      }

      // --- Ticket node physics ---
      const ticketIds = Object.keys(nodes).filter(k => k.startsWith('ticket-'));
      const allIds = [...CHART_ROLES, ...ticketIds];

      const ticketTagMap: Record<string, string[]> = {};
      for (const t of ticketsRef.current) {
        ticketTagMap[`ticket-${t.id}`] = t.tagged_roles.map(tr => tr.role).filter(r => nodes[r]);
      }

      for (const id of ticketIds) {
        if (dragRef.current?.role === id) continue;
        let fx = 0, fy = 0;

        const taggedRoles = ticketTagMap[id] || [];
        for (const roleId of taggedRoles) {
          const other = nodes[roleId];
          if (!other) continue;
          const dx = other.x - nodes[id].x;
          const dy = other.y - nodes[id].y;
          const dist = Math.sqrt(dx * dx + dy * dy) || 1;
          const force = 0.0004 * (dist - 180);
          fx += force * dx / dist;
          fy += force * dy / dist;
        }

        for (const otherId of allIds) {
          if (otherId === id) continue;
          const other = nodes[otherId];
          if (!other) continue;
          const dx = nodes[id].x - other.x;
          const dy = nodes[id].y - other.y;
          const dist2 = dx * dx + dy * dy || 1;
          const dist = Math.sqrt(dist2);
          const r2 = other.layer === 'ticket' ? TICKET_RADIUS : NODE_RADIUS;
          const minDist = TICKET_RADIUS + r2;
          const repForce = dist < minDist ? P.repulsion * 2.5 / dist2 : P.repulsion * 0.8 / dist2;
          fx += repForce * dx / dist;
          fy += repForce * dy / dist;
        }

        fx += 0.003 * (W * 0.50 - nodes[id].x);
        fy += 0.003 * (H * 0.50 - nodes[id].y);
        fx += Math.sin(time * P.wobbleFreq + nodes[id].phaseX) * P.wobbleAmp;
        fy += Math.cos(time * P.wobbleFreq * 0.8 + nodes[id].phaseY) * P.wobbleAmp * 0.7;
        fx = Math.max(-P.maxForce, Math.min(P.maxForce, fx));
        fy = Math.max(-P.maxForce, Math.min(P.maxForce, fy));

        nodes[id].vx = (nodes[id].vx + fx) * P.damping;
        nodes[id].vy = (nodes[id].vy + fy) * P.damping;
        if (Math.abs(nodes[id].vx) < P.velocityFloor) nodes[id].vx = 0;
        if (Math.abs(nodes[id].vy) < P.velocityFloor) nodes[id].vy = 0;
      }

      // Ticket→org repulsion push
      for (const id of CHART_ROLES) {
        if (dragRef.current?.role === id) continue;
        for (const tid of ticketIds) {
          const other = nodes[tid];
          if (!other) continue;
          const dx = nodes[id].x - other.x;
          const dy = nodes[id].y - other.y;
          const dist2 = dx * dx + dy * dy || 1;
          const dist = Math.sqrt(dist2);
          const minDist = NODE_RADIUS + TICKET_RADIUS;
          if (dist < minDist * 2) {
            const repForce = P.repulsion * 0.4 / dist2;
            nodes[id].vx += Math.max(-P.maxForce, Math.min(P.maxForce, repForce * dx / dist));
            nodes[id].vy += Math.max(-P.maxForce, Math.min(P.maxForce, repForce * dy / dist));
          }
        }
      }

      // Update positions & clamp
      for (const id of CHART_ROLES) {
        if (dragRef.current?.role === id) continue;
        nodes[id].x += nodes[id].vx;
        nodes[id].y += nodes[id].vy;
        nodes[id].x = Math.max(P.boundaryPad, Math.min(W - P.boundaryPad, nodes[id].x));
        nodes[id].y = Math.max(100, Math.min(H - P.boundaryPad * 0.5, nodes[id].y));
      }

      for (const id of ticketIds) {
        if (dragRef.current?.role === id) continue;
        nodes[id].x += nodes[id].vx;
        nodes[id].y += nodes[id].vy;
        nodes[id].x = Math.max(80, Math.min(W - 80, nodes[id].x));
        nodes[id].y = Math.max(40, Math.min(H - 40, nodes[id].y));
      }

      // Update DOM — node transforms
      for (const id of CHART_ROLES) {
        const el = nodeEls.current.get(id);
        if (el) {
          el.style.transform = `translate3d(${nodes[id].x}px, ${nodes[id].y}px, 0) translate(-50%, -50%)`;
        }
      }

      for (const id of ticketIds) {
        const el = nodeEls.current.get(id);
        if (el && nodes[id]) {
          el.style.transform = `translate3d(${nodes[id].x}px, ${nodes[id].y}px, 0) translate(-50%, -50%)`;
        }
      }

      // Update DOM — flow arrows (forward value stream)
      for (const [from, to] of FLOW_EDGES) {
        const el = flowLineEls.current.get(`${from}-${to}`);
        if (el && nodes[from] && nodes[to]) {
          el.setAttribute('x1', String(nodes[from].x));
          el.setAttribute('y1', String(nodes[from].y));
          el.setAttribute('x2', String(nodes[to].x));
          el.setAttribute('y2', String(nodes[to].y));
        }
      }

      // Update DOM — feedback loop arrows (curved paths)
      for (const [from, to] of FEEDBACK_EDGES) {
        const el = feedbackPathEls.current.get(`${from}-${to}`);
        if (el && nodes[from] && nodes[to]) {
          const x1 = nodes[from].x, y1 = nodes[from].y;
          const x2 = nodes[to].x, y2 = nodes[to].y;
          const midX = (x1 + x2) / 2;
          const curveY = Math.max(y1, y2) + 70; // arc below
          el.setAttribute('d', `M ${x1} ${y1} Q ${midX} ${curveY} ${x2} ${y2}`);
        }
      }

      // Update DOM — ticket SVG lines
      for (const [lineKey, glow] of ticketGlowLineEls.current) {
        const main = ticketMainLineEls.current.get(lineKey);
        const [ticketKey, roleKey] = lineKey.split('::');
        const from = nodes[ticketKey];
        const to = nodes[roleKey];
        if (from && to) {
          const x1 = String(from.x), y1 = String(from.y), x2 = String(to.x), y2 = String(to.y);
          glow.setAttribute('x1', x1); glow.setAttribute('y1', y1);
          glow.setAttribute('x2', x2); glow.setAttribute('y2', y2);
          if (main) { main.setAttribute('x1', x1); main.setAttribute('y1', y1); main.setAttribute('x2', x2); main.setAttribute('y2', y2); }
        }
      }

      animRef.current = requestAnimationFrame(step);
    };

    animRef.current = requestAnimationFrame(step);
    return () => cancelAnimationFrame(animRef.current);
  }, []);

  // Reinitialize on resize
  useEffect(() => {
    const handleResize = () => {
      initializedRef.current = false;
    };
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  // Keep refs in sync for rAF access
  useEffect(() => { ticketsRef.current = tickets; }, [tickets]);
  useEffect(() => { roleSkillsRef.current = roleSkills; }, [roleSkills]);
  useEffect(() => { activeRolesRef.current = new Set(agents.map(a => a.role).filter(Boolean) as string[]); }, [agents]);

  // --- Sync ticket physics nodes ---
  useEffect(() => {
    const nodes = physicsRef.current;
    const container = containerRef.current;
    if (!container || !initializedRef.current) return;
    const { width: W, height: H } = container.getBoundingClientRect();

    const activeIds = new Set(tickets.map(t => `ticket-${t.id}`));

    // Add new ticket nodes
    for (const t of tickets) {
      const key = `ticket-${t.id}`;
      if (!nodes[key]) {
        nodes[key] = {
          x: W * (0.20 + Math.random() * 0.60),
          y: H * (0.20 + Math.random() * 0.60),
          vx: 0, vy: 0,
          layer: 'ticket',
          phaseX: Math.random() * Math.PI * 2,
          phaseY: Math.random() * Math.PI * 2,
        };
      }
    }

    // Remove stale ticket nodes
    for (const key of Object.keys(nodes)) {
      if (key.startsWith('ticket-') && !activeIds.has(key)) {
        delete nodes[key];
        nodeEls.current.delete(key);
        // Clean up SVG line refs
        for (const [lineKey] of ticketGlowLineEls.current) {
          if (lineKey.startsWith(key + '-')) ticketGlowLineEls.current.delete(lineKey);
        }
        for (const [lineKey] of ticketMainLineEls.current) {
          if (lineKey.startsWith(key + '-')) ticketMainLineEls.current.delete(lineKey);
        }
      }
    }
  }, [tickets]);

  // --- Drag handlers ---
  const handleMouseDown = (e: React.MouseEvent, role: string) => {
    e.preventDefault();
    const node = physicsRef.current[role];
    if (!node) return;
    dragRef.current = {
      role,
      offsetX: e.clientX - node.x,
      offsetY: e.clientY - node.y,
      startX: e.clientX,
      startY: e.clientY,
      moved: false,
    };
    // Zero velocity while dragging
    node.vx = 0;
    node.vy = 0;
  };

  const handleTouchStart = (e: React.TouchEvent, role: string) => {
    const touch = e.touches[0];
    const node = physicsRef.current[role];
    if (!node || !containerRef.current) return;
    const rect = containerRef.current.getBoundingClientRect();
    const cx = touch.clientX - rect.left;
    const cy = touch.clientY - rect.top;
    dragRef.current = {
      role,
      offsetX: cx - node.x,
      offsetY: cy - node.y,
      startX: cx,
      startY: cy,
      moved: false,
    };
    node.vx = 0;
    node.vy = 0;
  };

  useEffect(() => {
    const handleMove = (clientX: number, clientY: number) => {
      if (!dragRef.current || !containerRef.current) return;
      const rect = containerRef.current.getBoundingClientRect();
      const x = clientX - rect.left;
      const y = clientY - rect.top;
      const node = physicsRef.current[dragRef.current.role];
      if (node) {
        node.x = x - dragRef.current.offsetX + rect.left;
        node.y = y - dragRef.current.offsetY + rect.top;
        // Clamp
        node.x = Math.max(40, Math.min(rect.width - 40, node.x));
        node.y = Math.max(20, Math.min(rect.height - 20, node.y));
      }
      const dx = clientX - dragRef.current.startX;
      const dy = clientY - dragRef.current.startY;
      if (dx * dx + dy * dy > 25) dragRef.current.moved = true;
    };

    const onMouseMove = (e: MouseEvent) => handleMove(e.clientX, e.clientY);
    const onTouchMove = (e: TouchEvent) => { if (e.touches[0]) handleMove(e.touches[0].clientX, e.touches[0].clientY); };
    const onUp = () => {
      if (dragRef.current && !dragRef.current.moved) {
        // It was a click, not a drag
        const role = dragRef.current.role;
        dragRef.current = null;
        handleNodeClick(role);
        return;
      }
      if (dragRef.current) {
        // Give a tiny velocity boost on release based on physics forces
        const node = physicsRef.current[dragRef.current.role];
        if (node) { node.vx = 0; node.vy = 0; }
      }
      dragRef.current = null;
    };

    document.addEventListener('mousemove', onMouseMove);
    document.addEventListener('mouseup', onUp);
    document.addEventListener('touchmove', onTouchMove, { passive: true });
    document.addEventListener('touchend', onUp);
    return () => {
      document.removeEventListener('mousemove', onMouseMove);
      document.removeEventListener('mouseup', onUp);
      document.removeEventListener('touchmove', onTouchMove);
      document.removeEventListener('touchend', onUp);
    };
  }, [agents, activatingRole]); // eslint-disable-line react-hooks/exhaustive-deps

  // --- Node click (navigation) ---
  const handleNodeClick = async (roleKey: string) => {
    // Ticket click → navigate to tickets page
    if (roleKey.startsWith('ticket-')) {
      navigate('/tickets');
      return;
    }
    const agent = agents.find((a) => a.role === roleKey);
    if (agent) {
      markRoleRead(roleKey);
      navigate(`/role/${roleKey}`);
    } else {
      if (activatingRole) return;
      setActivatingRole(roleKey);
      try {
        await activateRole(roleKey, 'claude-opus-4-6');
        await loadAgents();
        navigate(`/role/${roleKey}`);
      } catch {
        setActivatingRole(null);
        loadAgents();
      }
    }
  };

  // --- Helpers ---
  const markRoleRead = (roleKey: string) => {
    setUnreadRoles((prev) => { const next = new Set(prev); next.delete(roleKey); localStorage.setItem('jehuty:unread-roles', JSON.stringify([...next])); return next; });
  };
  const handleActivateRole = async () => {
    if (!role) return;
    setShowActivateModal(false);
    setActivatingRole(role);
    try { await activateRole(role, modelId, projectDir.trim() || null); await loadAgents(); navigate(`/role/${role}`); }
    catch { setActivatingRole(null); loadAgents(); }
  };

  const handleSelectProject = async (path: string) => {
    setProjectDir(path);
    try { const res = await selectProject(path); setProjectContext(res.data.context_files); }
    catch { setProjectContext(null); }
  };

  const handleDeactivate = async (roleKey: string) => {
    setDismissing((prev) => new Set(prev).add(roleKey));
    try { await deactivateRole(roleKey); await loadAgents(); }
    finally { setDismissing((prev) => { const next = new Set(prev); next.delete(roleKey); return next; }); }
  };

  const handleDismissAll = async () => {
    if (!agents.length) return;
    setDismissing(new Set(agents.map((a) => a.role || a.id)));
    try { await dismissAllAgents(); await loadAgents(); setShowManageModal(false); }
    finally { setDismissing(new Set()); }
  };

  const cycleModel = async (e: React.MouseEvent, roleKey: string, currentModel: string) => {
    e.stopPropagation(); e.preventDefault();
    const cycle = ['claude-opus-4-6', 'claude-sonnet-4-6', 'claude-haiku-4-5'];
    const idx = cycle.indexOf(currentModel);
    const next = cycle[(idx >= 0 ? idx + 1 : 1) % cycle.length];
    setAgents((prev) => prev.map((a) => (a.role === roleKey ? { ...a, model_id: next } : a)));
    try { await updateRole(roleKey, { model_id: next }); }
    catch { setAgents((prev) => prev.map((a) => (a.role === roleKey ? { ...a, model_id: currentModel } : a))); }
  };

  const TOKEN_PRESETS = [0, 512, 1024, 2048, 4096];
  const cycleMaxTokens = async (e: React.MouseEvent, roleKey: string, current: number) => {
    e.stopPropagation(); e.preventDefault();
    const next = TOKEN_PRESETS[(TOKEN_PRESETS.indexOf(current) + 1) % TOKEN_PRESETS.length];
    setAgents((prev) => prev.map((a) => (a.role === roleKey ? { ...a, max_output_tokens: next } : a)));
    try { await updateRole(roleKey, { max_output_tokens: next }); }
    catch { setAgents((prev) => prev.map((a) => (a.role === roleKey ? { ...a, max_output_tokens: current } : a))); }
  };

  const slotMap = buildSlotMap(agents);

  // roleSkills is fetched from API on mount (no more hardcoded ROLE_SKILLS / SKILL_META)

  const MODEL_BADGE: Record<string, { label: string; color: string; bg: string; cost: string }> = {
    'claude-opus-4-6':       { label: 'Opus 4.6',   color: '#0f172a', bg: '#a78bfa', cost: '$5/$25' },
    'claude-sonnet-4-6':     { label: 'Sonnet 4.6',  color: '#0f172a', bg: '#f59e0b', cost: '$3/$15' },
    'claude-haiku-4-5':      { label: 'Haiku 4.5',   color: '#0f172a', bg: '#4ade80', cost: '$1/$5' },
    'claude-opus-4-5':       { label: 'Opus 4.5',    color: '#0f172a', bg: '#8b5cf6', cost: '$3/$15' },
    'claude-opus-4-1':       { label: 'Opus 4.1',    color: '#0f172a', bg: '#7c3aed', cost: '$3/$15' },
    'claude-sonnet-4-5':     { label: 'Sonnet 4.5',  color: '#0f172a', bg: '#d97706', cost: '$3/$15' },
    'claude-sonnet-4-0':     { label: 'Sonnet 4',    color: '#0f172a', bg: '#b45309', cost: '$3/$15' },
    'claude-opus-4-0':       { label: 'Opus 4',      color: '#0f172a', bg: '#6d28d9', cost: '$3/$15' },
    'claude-3-haiku-20240307': { label: 'Haiku 3',   color: '#0f172a', bg: '#22c55e', cost: '$0.25/$1.25' },
  };
  const DEFAULT_BADGE = { label: 'Opus 4.6', color: '#0f172a', bg: '#a78bfa', cost: '$5/$25' };

  const CONTEXT_WINDOW = 200_000;
  const formatCtx = (n: number): string => {
    if (n >= 1_000_000) return (n / 1_000_000).toFixed(1) + 'M';
    if (n >= 1_000) return (n / 1_000).toFixed(1) + 'K';
    return String(n);
  };

  const renderHexContent = (r: string) => {
    const slot = slotMap[r];
    if (!slot) return null;
    const isActive = !!slot.agent;
    const isActivating = activatingRole === slot.role;
    const hasUnread = unreadRoles.has(slot.role);
    const status = slot.agent?.status || 'inactive';
    const statusColor = STATUS_COLORS[status] || '#334155';
    const modelId = slot.agent?.model_id || 'claude-opus-4-6';
    const modelBadge = MODEL_BADGE[modelId] || DEFAULT_BADGE;
    const maxTokens = slot.agent?.max_output_tokens || 0;
    const ctx = contextUsage[slot.role];
    const ctxTokens = ctx ? (ctx.input_tokens + ctx.cache_read_tokens + ctx.cache_creation_tokens) : 0;
    const ctxPct = ctxTokens > 0 ? Math.min((ctxTokens / CONTEXT_WINDOW) * 100, 100) : 0;

    return (
      <>
      <div
        className={`hex-tile ${isActive ? 'hex-active' : 'hex-inactive'} ${isActivating ? 'hex-spawning' : ''} ${hasUnread ? 'hex-unread' : ''}`}
        style={{ '--hex-status-color': statusColor } as React.CSSProperties}
      >
        <div className="hex-content">
          <div className={`hex-status-dot ${isActive ? `hex-status-${status}` : ''}`} />
          <div className="hex-frame-name">{slot.frameName}</div>
          <div className="hex-role-label">{slot.label}</div>
          {isActive && (
            <div
              onClick={(e) => cycleModel(e, slot.role, modelId)}
              onMouseDown={(e) => { e.stopPropagation(); }}
              title={`${modelBadge.label} • ${modelBadge.cost}/1M (click to cycle)`}
              style={{
                padding: '1px 6px', borderRadius: 4, fontSize: 9, fontWeight: 700,
                background: modelBadge.bg, color: modelBadge.color,
                cursor: 'pointer', pointerEvents: 'auto', marginTop: 2,
                letterSpacing: '0.02em', transition: 'transform 0.15s',
              }}
              onMouseEnter={(e) => { (e.currentTarget as HTMLDivElement).style.transform = 'scale(1.15)'; }}
              onMouseLeave={(e) => { (e.currentTarget as HTMLDivElement).style.transform = 'scale(1)'; }}
            >
              {modelBadge.label}
            </div>
          )}
          {isActive && (
            <div
              onClick={(e) => cycleMaxTokens(e, slot.role, maxTokens)}
              onMouseDown={(e) => { e.stopPropagation(); }}
              title={`Max tokens: ${maxTokens === 0 ? 'unlimited' : maxTokens} (click to change)`}
              style={{
                padding: '1px 6px', borderRadius: 4, fontSize: 8, fontWeight: 700,
                background: maxTokens > 0 ? '#854d0e' : '#1e293b',
                color: maxTokens > 0 ? '#fbbf24' : '#64748b',
                cursor: 'pointer', pointerEvents: 'auto', marginTop: 1,
                letterSpacing: '0.02em', border: `1px solid ${maxTokens > 0 ? '#a16207' : '#334155'}`,
                transition: 'transform 0.15s',
              }}
              onMouseEnter={(e) => { (e.currentTarget as HTMLDivElement).style.transform = 'scale(1.15)'; }}
              onMouseLeave={(e) => { (e.currentTarget as HTMLDivElement).style.transform = 'scale(1)'; }}
            >
              {maxTokens === 0 ? '\u221e tok' : `${maxTokens} tok`}
            </div>
          )}
          {/* Context window usage bar */}
          {isActive && ctxTokens > 0 && (
            <div
              title={`Context: ${formatCtx(ctxTokens)} / ${formatCtx(CONTEXT_WINDOW)} (${ctxPct.toFixed(0)}%)`}
              style={{ display: 'flex', alignItems: 'center', gap: 3, marginTop: 2 }}
            >
              <div style={{
                width: 32, height: 3, borderRadius: 2,
                background: '#334155', overflow: 'hidden',
              }}>
                <div style={{
                  width: `${ctxPct}%`, height: '100%', borderRadius: 2,
                  background: ctxPct > 80 ? '#ef4444' : ctxPct > 50 ? '#f59e0b' : '#3b82f6',
                }} />
              </div>
              <span style={{ fontSize: 7, color: '#64748b', fontWeight: 600 }}>
                {formatCtx(ctxTokens)}
              </span>
            </div>
          )}
        </div>
      </div>

      {/* Skill chevrons - positioned at hexagon vertices, hugging corner geometry */}
      {isActive && roleSkills[slot.role] && (
        <div className="skill-satellites" style={{
          position: 'absolute',
          top: '50%',
          left: '50%',
          transform: 'translate(-50%, -50%)',
          width: 200,
          height: 200,
          pointerEvents: 'none',
        }}>
          {roleSkills[slot.role].map((skill, idx) => {
            const skillInfo = SKILL_INFO[skill];
            if (!skillInfo) return null;

            // Stack all skills vertically on the right side of the hexagon
            const totalSkills = roleSkills[slot.role].length;
            const startY = -((totalSkills - 1) * 18) / 2; // Center the stack vertically
            const yPos = startY + idx * 18;

            return (
              <div
                key={skill}
                className="skill-tab"
                onClick={(e) => {
                  e.stopPropagation();
                  navigate(`/skill/${skill}`);
                }}
                onMouseDown={(e) => { e.stopPropagation(); }}
                style={{
                  position: 'absolute',
                  left: `calc(50% + 75px)`,
                  top: `calc(50% + ${yPos}px)`,
                  transform: 'translate(0, -50%)',
                  width: 44,
                  height: 16,
                  background: skillInfo.color + 'dd',
                  // Angular parallelogram shape
                  clipPath: 'polygon(15% 0%, 100% 0%, 85% 100%, 0% 100%)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  cursor: 'pointer',
                  pointerEvents: 'auto',
                  transition: 'transform 0.15s, filter 0.15s',
                  filter: 'brightness(0.9)',
                }}
                title={`Skill: ${skillInfo.label} (click to view)`}
                onMouseEnter={(e) => {
                  (e.currentTarget as HTMLDivElement).style.transform = 'translate(0, -50%) scale(1.1)';
                  (e.currentTarget as HTMLDivElement).style.filter = 'brightness(1.1)';
                }}
                onMouseLeave={(e) => {
                  (e.currentTarget as HTMLDivElement).style.transform = 'translate(0, -50%) scale(1)';
                  (e.currentTarget as HTMLDivElement).style.filter = 'brightness(0.9)';
                }}
              >
                <span style={{
                  fontSize: 8,
                  fontWeight: 700,
                  color: '#0f172a',
                  textAlign: 'center',
                  lineHeight: 1,
                  textShadow: '0 0 2px rgba(255,255,255,0.4)',
                }}>
                  {(SKILL_SHORT_LABELS[skill] || skillInfo.label.slice(0, 5)).toUpperCase()}
                </span>
              </div>
            );
          })}
        </div>
      )}
    </>
  );
  };

  // --- Render ---
  return (
    <div style={{ padding: '24px 24px 0', display: 'flex', flexDirection: 'column', height: '100vh' }}>
      {/* Claude Status Bar */}
      {claudeStatus && (
        <a
          href="https://status.claude.com" target="_blank" rel="noopener noreferrer"
          style={{
            display: 'flex', alignItems: 'center', gap: 8,
            padding: '6px 14px', borderRadius: 8, marginBottom: 12, flexShrink: 0,
            background: claudeStatus.ok ? '#0f2a1a' : '#2a1215',
            border: `1px solid ${claudeStatus.ok ? '#16a34a44' : '#dc262644'}`,
            fontSize: 12, color: claudeStatus.ok ? '#4ade80' : '#fca5a5',
            textDecoration: 'none',
            animation: 'subtleFloatWide 8s ease-in-out infinite',
          }}
        >
          <span style={{ width: 8, height: 8, borderRadius: '50%', flexShrink: 0, background: claudeStatus.ok ? '#4ade80' : '#f87171', boxShadow: `0 0 6px ${claudeStatus.ok ? '#4ade80' : '#f87171'}` }} />
          {claudeStatus.ok ? 'Claude — All Systems Operational' : `Claude — ${claudeStatus.incidents[0]?.title || 'Issue Detected'} (${claudeStatus.incidents[0]?.status || 'unknown'})`}
        </a>
      )}

      {/* WebSocket Connection Indicator */}
      <div style={{
        position: 'fixed', bottom: 12, left: 12, zIndex: 50,
        display: 'flex', alignItems: 'center', gap: 6,
        padding: '4px 10px', borderRadius: 6,
        background: wsConnected ? '#0f2a1a' : '#2a1215',
        border: `1px solid ${wsConnected ? '#16a34a33' : '#dc262633'}`,
        fontSize: 11, color: wsConnected ? '#4ade80' : '#fca5a5',
        opacity: 0.8, transition: 'all 0.3s',
      }}>
        <span style={{
          width: 6, height: 6, borderRadius: '50%', flexShrink: 0,
          background: wsConnected ? '#4ade80' : '#f87171',
          boxShadow: `0 0 4px ${wsConnected ? '#4ade80' : '#f87171'}`,
        }} />
        {wsConnected ? 'Live' : 'Reconnecting...'}
      </div>

      {/* Physics container — fills remaining viewport */}
      <div
        ref={containerRef}
        style={{ position: 'relative', flex: 1, minHeight: 500, overflow: 'hidden', userSelect: 'none' }}
      >
        {/* Buttons overlay — top right */}
        <div style={{ position: 'absolute', top: 0, right: 0, zIndex: 20, display: 'flex', gap: 8, flexWrap: 'wrap', justifyContent: 'flex-end', padding: 4 }}>
          <a href="https://github.com/tylerbvogel-max/jehuty" target="_blank" rel="noopener noreferrer" style={{ ...btnSecondary, textDecoration: 'none', display: 'inline-block', animation: 'subtleFloat 6s ease-in-out infinite', animationDelay: '0s' }}>GitHub</a>
          <button onClick={() => navigate('/tasks')} style={{ ...btnSecondary, animation: 'subtleFloat 6s ease-in-out infinite', animationDelay: '0.4s' }}>Tasks</button>
          <button onClick={() => navigate('/tickets')} style={{ ...btnSecondary, animation: 'subtleFloat 6s ease-in-out infinite', animationDelay: '0.6s' }}>Tickets</button>
          <button onClick={() => navigate('/analytics')} style={{ ...btnSecondary, animation: 'subtleFloat 6s ease-in-out infinite', animationDelay: '1.0s' }}>Analytics</button>
          <button onClick={() => navigate('/archives')} style={{ ...btnSecondary, animation: 'subtleFloat 6s ease-in-out infinite', animationDelay: '1.4s' }}>Archives</button>
          <button onClick={() => navigate('/usage')} style={{ ...btnSecondary, animation: 'subtleFloat 6s ease-in-out infinite', animationDelay: '1.8s' }}>Usage</button>
          <button onClick={() => navigate('/skills')} style={{ ...btnSecondary, animation: 'subtleFloat 6s ease-in-out infinite', animationDelay: '2.0s' }}>Skills</button>
          <button onClick={() => navigate('/neurons')} style={{ ...btnSecondary, animation: 'subtleFloat 6s ease-in-out infinite', animationDelay: '2.2s', borderColor: '#a78bfa44', color: '#a78bfa' }}>Neurons</button>
          {agents.length > 0 && <button onClick={() => setShowManageModal(true)} style={{ ...btnSecondary, animation: 'subtleFloat 6s ease-in-out infinite', animationDelay: '2.4s' }}>Manage Roles</button>}
          <button onClick={async () => { try { await restartServer(); } catch {} }} style={{ ...btnSecondary, animation: 'subtleFloat 6s ease-in-out infinite', animationDelay: '2.8s', borderColor: '#f59e0b44', color: '#f59e0b' }} title="Restart the backend server">Restart</button>
          <button onClick={() => setShowActivateModal(true)} style={{ ...btnPrimary, animation: 'subtleFloat 5s ease-in-out infinite', animationDelay: '0.8s' }}>+ Activate Role</button>
        </div>

        {/* SVG connection lines + flow arrows */}
        <svg style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', pointerEvents: 'none', zIndex: 0 }}>
          <defs>
            <filter id="edge-glow" x="-30%" y="-30%" width="160%" height="160%">
              <feGaussianBlur in="SourceGraphic" stdDeviation="3" />
            </filter>
            <marker id="arrowhead-flow" markerWidth="10" markerHeight="7" refX="10" refY="3.5" orient="auto">
              <polygon points="0 0, 10 3.5, 0 7" fill="#3b82f670" />
            </marker>
            <marker id="arrowhead-feedback" markerWidth="8" markerHeight="6" refX="8" refY="3" orient="auto">
              <polygon points="0 0, 8 3, 0 6" fill="#f59e0b50" />
            </marker>
          </defs>

          {/* Forward value stream flow arrows (solid blue) */}
          {FLOW_EDGES.map(([from, to]) => (
            <line key={`flow-${from}-${to}`}
              ref={el => { if (el) flowLineEls.current.set(`${from}-${to}`, el); }}
              stroke="#3b82f640" strokeWidth={2} markerEnd="url(#arrowhead-flow)" />
          ))}

          {/* AS9145 feedback loop arrows (dashed amber, curved below) */}
          {FEEDBACK_EDGES.map(([from, to]) => (
            <path key={`fb-${from}-${to}`}
              ref={el => { if (el) feedbackPathEls.current.set(`${from}-${to}`, el); }}
              stroke="#f59e0b35" strokeWidth={1.5} strokeDasharray="6 4"
              fill="none" markerEnd="url(#arrowhead-feedback)" />
          ))}

          {/* Ticket → tagged role lines */}
          {tickets.flatMap(t => {
            const ticketKey = `ticket-${t.id}`;
            const lineColor = TICKET_LINE_COLORS[t.status] || '#3b82f6';
            return t.tagged_roles.map(tr => {
              const lineKey = `${ticketKey}::${tr.role}`;
              return [
                <line key={`tg-${lineKey}`} ref={el => { if (el) ticketGlowLineEls.current.set(lineKey, el); }} stroke={lineColor} strokeWidth={4} opacity={0.25} filter="url(#edge-glow)" />,
                <line key={`tm-${lineKey}`} ref={el => { if (el) ticketMainLineEls.current.set(lineKey, el); }} stroke={lineColor} strokeWidth={1.5} opacity={0.6} strokeDasharray="6 4" />,
              ];
            });
          })}
        </svg>

        {/* Layer labels */}
        <div style={{ position: 'absolute', top: '28%', left: 16, zIndex: 1, fontSize: 10, fontWeight: 600, color: '#475569', letterSpacing: '0.1em', textTransform: 'uppercase' }}>Oversight</div>
        <div style={{ position: 'absolute', top: '62%', left: 16, zIndex: 1, fontSize: 10, fontWeight: 600, color: '#475569', letterSpacing: '0.1em', textTransform: 'uppercase' }}>Value Stream</div>

        {/* Jehuty — Vision Coherence Officer (animated logo tile) */}
        {(() => {
          const isUnread = unreadRoles.has(JEHUTY_ROLE);
          const jehutyAgent = agents.find(a => a.role === JEHUTY_ROLE);
          const isThinking = jehutyAgent?.status === 'running';
          const isActive = !!jehutyAgent;
          const status = jehutyAgent?.status || 'inactive';
          const statusColor = STATUS_COLORS[status] || '#334155';
          const wrapperClasses = [
            isThinking ? 'hex-wrapper-thinking' : '',
            isUnread ? 'hex-wrapper-unread' : '',
          ].filter(Boolean).join(' ');
          return (
            <div
              key={JEHUTY_ROLE}
              ref={el => { if (el) nodeEls.current.set(JEHUTY_ROLE, el); }}
              className={wrapperClasses || undefined}
              style={{ position: 'absolute', zIndex: 3, cursor: 'grab', willChange: 'transform' }}
              onMouseDown={(e) => handleMouseDown(e, JEHUTY_ROLE)}
              onTouchStart={(e) => handleTouchStart(e, JEHUTY_ROLE)}
            >
              <div style={{ position: 'relative' }}>
                <video
                  ref={jehutyVideoRef}
                  src="/jehuty-logo.mp4" loop muted playsInline autoPlay
                  style={{
                    height: 160, borderRadius: 10,
                    pointerEvents: 'none',
                    filter: isActive ? 'none' : 'grayscale(0.6) brightness(0.5)',
                    transition: 'filter 0.3s',
                    border: `1px solid ${isActive ? statusColor + '66' : '#334155'}`,
                    boxShadow: isActive ? `0 0 16px ${statusColor}33` : 'none',
                  }}
                />
                {/* Status dot */}
                {isActive && (
                  <div style={{
                    position: 'absolute', top: 4, right: 4,
                    width: 8, height: 8, borderRadius: '50%',
                    background: statusColor,
                    boxShadow: `0 0 6px ${statusColor}`,
                  }} />
                )}
              </div>
            </div>
          );
        })()}

        {/* Hex tile nodes — all roles except Jehuty */}
        {CHART_ROLES.filter(r => r !== JEHUTY_ROLE).map(r => {
          const isUnread = unreadRoles.has(r);
          const isThinking = agents.find(a => a.role === r)?.status === 'running';
          const wrapperClasses = [
            isThinking ? 'hex-wrapper-thinking' : '',
            isUnread ? 'hex-wrapper-unread' : '',
          ].filter(Boolean).join(' ');
          return (
          <div
            key={r}
            ref={el => { if (el) nodeEls.current.set(r, el); }}
            className={wrapperClasses || undefined}
            style={{ position: 'absolute', zIndex: 2, cursor: 'grab', willChange: 'transform' }}
            onMouseDown={(e) => handleMouseDown(e, r)}
            onTouchStart={(e) => handleTouchStart(e, r)}
          >
            {renderHexContent(r)}
          </div>
          );
        })}

        {/* Floating ticket cards */}
        {tickets.map(t => {
          const ticketKey = `ticket-${t.id}`;
          const isDebating = t.status === 'debating';
          const borderColor = PRIORITY_COLORS[t.priority] || '#64748b';
          const lineColor = TICKET_LINE_COLORS[t.status] || '#3b82f6';
          return (
            <div
              key={ticketKey}
              ref={el => { if (el) nodeEls.current.set(ticketKey, el); }}
              style={{ position: 'absolute', zIndex: 3, cursor: 'grab', willChange: 'transform' }}
              onMouseDown={(e) => handleMouseDown(e, ticketKey)}
              onTouchStart={(e) => handleTouchStart(e, ticketKey)}
            >
              <div style={{
                width: 160, padding: '8px 10px', borderRadius: 10,
                background: '#0f172a', border: `1px solid ${lineColor}44`,
                borderLeft: `3px solid ${borderColor}`,
                boxShadow: `0 0 12px ${lineColor}22`,
                transition: 'box-shadow 0.3s',
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 4 }}>
                  <span style={{ fontSize: 12 }}>{TYPE_ICONS[t.ticket_type] || '\u2709'}</span>
                  <span style={{
                    fontSize: 9, fontWeight: 700, padding: '1px 5px', borderRadius: 4,
                    background: (TICKET_BADGE_STYLES[t.status] || TICKET_BADGE_STYLES.open).bg,
                    color: (TICKET_BADGE_STYLES[t.status] || TICKET_BADGE_STYLES.open).color,
                    animation: isDebating ? 'ticketPulse 2s ease-in-out infinite' : undefined,
                  }}>
                    {STATUS_LABELS[t.status] || t.status}
                  </span>
                </div>
                <div style={{
                  fontSize: 11, fontWeight: 600, color: '#e2e8f0',
                  overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap',
                  lineHeight: '1.3',
                }}>
                  {t.title.length > 30 ? t.title.slice(0, 30) + '\u2026' : t.title}
                </div>
                {t.tagged_roles.length > 0 && (
                  <div style={{ display: 'flex', gap: 3, marginTop: 4, flexWrap: 'wrap' }}>
                    {t.tagged_roles.slice(0, 3).map(tr => (
                      <span key={tr.id} style={{
                        fontSize: 8, padding: '0px 4px', borderRadius: 3,
                        background: '#1e293b', color: '#94a3b8', border: '1px solid #334155',
                      }}>
                        {ROLE_NAMES[tr.role] || tr.role}
                      </span>
                    ))}
                    {t.tagged_roles.length > 3 && (
                      <span style={{ fontSize: 8, color: '#64748b' }}>+{t.tagged_roles.length - 3}</span>
                    )}
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Activate Role Modal */}
      {showActivateModal && (
        <div style={modalOverlay}>
          <div style={modalBox}>
            <h2 style={{ margin: '0 0 20px', fontSize: 20 }}>Activate Role</h2>
            <label style={labelStyle}>Role</label>
            <select value={role} onChange={(e) => setRole(e.target.value)} style={inputStyle} autoFocus>
              <option value="">Select a role...</option>
              {VALID_ROLES.map((r) => <option key={r} value={r}>{ROLE_LABELS[r]} — {ROLE_NAMES[r]}</option>)}
            </select>
            <label style={labelStyle}>Model</label>
            <select value={modelId} onChange={(e) => setModelId(e.target.value)} style={inputStyle}>
              <optgroup label="✨ Recommended (Current)">
                <option value="claude-opus-4-6">Claude Opus 4.6 — $5.00/$25.00 per 1M • Best for reasoning & code</option>
                <option value="claude-sonnet-4-6">Claude Sonnet 4.6 — $3.00/$15.00 per 1M • Fast & balanced</option>
                <option value="claude-haiku-4-5">Claude Haiku 4.5 — $1.00/$5.00 per 1M • Cheapest & fastest</option>
              </optgroup>
              <optgroup label="📦 Previous Versions (Legacy)">
                <option value="claude-opus-4-5">Claude Opus 4.5 — $3.00/$15.00 per 1M</option>
                <option value="claude-opus-4-1">Claude Opus 4.1 — $3.00/$15.00 per 1M</option>
                <option value="claude-sonnet-4-5">Claude Sonnet 4.5 — $3.00/$15.00 per 1M</option>
                <option value="claude-sonnet-4-0">Claude Sonnet 4 — $3.00/$15.00 per 1M</option>
                <option value="claude-opus-4-0">Claude Opus 4 — $3.00/$15.00 per 1M</option>
                <option value="claude-3-haiku-20240307">Claude Haiku 3 — $0.25/$1.25 per 1M</option>
              </optgroup>
            </select>
            <label style={labelStyle}>Project Directory</label>
            <input value={projectDir} onChange={(e) => setProjectDir(e.target.value)} style={inputStyle} placeholder="~/Projects/my-project" />
            {recentProjects.length > 0 && (
              <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginTop: 4 }}>
                {recentProjects.map((p) => <button key={p.path} onClick={() => handleSelectProject(p.path)} style={{ ...btnSecondary, fontSize: 11, padding: '2px 8px' }}>{p.name}</button>)}
              </div>
            )}
            {projectContext && projectContext.length > 0 && (
              <details style={{ marginTop: 12 }}>
                <summary style={{ cursor: 'pointer', fontSize: 13, color: '#94a3b8' }}>Context files ({projectContext.length})</summary>
                {projectContext.map((f) => (
                  <div key={f.name} style={{ marginTop: 8 }}>
                    <div style={{ fontSize: 12, fontWeight: 600, color: '#60a5fa' }}>{f.name}</div>
                    <pre style={{ fontSize: 11, maxHeight: 120, overflow: 'auto', background: '#0f172a', padding: 8, borderRadius: 6, marginTop: 4 }}>{f.content.slice(0, 500)}</pre>
                  </div>
                ))}
              </details>
            )}
            <div style={{ display: 'flex', gap: 12, marginTop: 20, justifyContent: 'flex-end' }}>
              <button onClick={() => { setShowActivateModal(false); setRole(''); setModelId('claude-opus-4-6'); setProjectDir(''); setProjectContext(null); }} style={btnSecondary}>Cancel</button>
              <button onClick={handleActivateRole} style={btnPrimary} disabled={!role}>Activate</button>
            </div>
          </div>
        </div>
      )}

      {/* Manage Roles Modal */}
      {showManageModal && (
        <div style={modalOverlay} onClick={(e) => { if (e.target === e.currentTarget) setShowManageModal(false); }}>
          <div style={{ ...modalBox, maxWidth: 520 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
              <h2 style={{ margin: 0, fontSize: 20 }}>Manage Roles</h2>
              <button onClick={handleDismissAll} disabled={dismissing.size > 0 || agents.length === 0}
                style={{ padding: '6px 14px', borderRadius: 6, border: '1px solid #f87171', background: 'transparent', color: '#f87171', cursor: 'pointer', fontSize: 13, fontWeight: 600, opacity: dismissing.size > 0 ? 0.5 : 1 }}>
                Deactivate All
              </button>
            </div>
            {agents.length === 0 ? <p style={{ color: '#64748b', fontSize: 14 }}>No active roles.</p> : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8, maxHeight: 400, overflow: 'auto' }}>
                {agents.map((a) => (
                  <div key={a.id} style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '10px 14px', borderRadius: 8, background: '#0f172a', border: '1px solid #334155' }}>
                    <div style={{ width: 8, height: 8, borderRadius: '50%', flexShrink: 0, background: STATUS_COLORS[a.status] || '#334155' }} />
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <div style={{ fontSize: 14, fontWeight: 600 }}>{a.name}</div>
                      <div style={{ fontSize: 11, color: '#64748b' }}>{a.role ? `${ROLE_LABELS[a.role] || a.role}` : 'No role'}{' \u00b7 '}{a.status}</div>
                    </div>
                    <button onClick={() => a.role ? handleDeactivate(a.role) : undefined} disabled={dismissing.has(a.role || a.id)}
                      style={{ padding: '4px 12px', borderRadius: 6, border: '1px solid #475569', background: 'transparent', color: '#f87171', cursor: 'pointer', fontSize: 12, fontWeight: 600, flexShrink: 0, opacity: dismissing.has(a.role || a.id) ? 0.5 : 1 }}>
                      {dismissing.has(a.role || a.id) ? 'Deactivating...' : 'Deactivate'}
                    </button>
                  </div>
                ))}
              </div>
            )}
            <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: 20 }}>
              <button onClick={() => setShowManageModal(false)} style={btnSecondary}>Close</button>
            </div>
          </div>
        </div>
      )}

    </div>
  );
}

const btnPrimary: React.CSSProperties = { padding: '8px 20px', borderRadius: 8, border: '1px solid #1e4a6f', background: '#1e3a5f', color: '#e2e8f0', fontWeight: 600, cursor: 'pointer', fontSize: 14 };
const btnSecondary: React.CSSProperties = { padding: '8px 16px', borderRadius: 8, border: '1px solid #334155', background: '#1e293b', color: '#94a3b8', cursor: 'pointer', fontSize: 14 };
const modalOverlay: React.CSSProperties = { position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.6)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 100 };
const modalBox: React.CSSProperties = { background: '#1e293b', borderRadius: 16, padding: 28, width: '100%', maxWidth: 480, border: '1px solid #334155' };
const labelStyle: React.CSSProperties = { display: 'block', fontSize: 13, fontWeight: 600, color: '#94a3b8', marginTop: 16, marginBottom: 4 };
const inputStyle: React.CSSProperties = { width: '100%', padding: '8px 12px', borderRadius: 8, border: '1px solid #475569', background: '#0f172a', color: '#e2e8f0', fontSize: 14, boxSizing: 'border-box' };
