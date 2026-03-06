import { useState, useEffect, useRef, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { Chart, registerables } from 'chart.js';

Chart.register(...registerables);

const CCUSAGE_BASE = 'http://localhost:3000';
const MONTHLY_BUDGET = 100;

const COLORS = {
  input: '#60a5fa',
  output: '#f472b6',
  cacheCreation: '#fbbf24',
  cacheRead: '#34d399',
  cost: '#4ade80',
  models: ['#60a5fa', '#f472b6', '#fbbf24', '#34d399', '#c084fc', '#fb923c', '#f87171', '#38bdf8'],
};

function formatCost(val: number | null | undefined): string {
  if (val == null) return '--';
  return '$' + val.toFixed(2);
}

function formatTokens(val: number | null | undefined): string {
  if (val == null) return '--';
  if (val >= 1e9) return (val / 1e9).toFixed(1) + 'B';
  if (val >= 1e6) return (val / 1e6).toFixed(1) + 'M';
  if (val >= 1e3) return (val / 1e3).toFixed(1) + 'K';
  return val.toString();
}

interface DailyEntry {
  date: string;
  totalCost: number;
  inputTokens: number;
  outputTokens: number;
  cacheCreationTokens: number;
  cacheReadTokens: number;
  modelBreakdowns?: { modelName: string; cost: number }[];
}

interface MonthlyEntry {
  month: string;
  totalCost: number;
}

interface BlockEntry {
  startTime: string;
  isGap: boolean;
  tokenCounts?: {
    inputTokens: number;
    outputTokens: number;
    cacheCreationInputTokens: number;
    cacheReadInputTokens: number;
  };
}

export default function UsageView() {
  const navigate = useNavigate();
  const [error, setError] = useState<string | null>(null);
  const [status, setStatus] = useState('Loading...');
  const [summary, setSummary] = useState({
    monthCost: '--', avgCost: '--', totalTokens: '--', daysTracked: '--',
    budgetPct: 0, budgetLabel: '--',
  });

  const dailyRef = useRef<HTMLCanvasElement>(null);
  const blockRef = useRef<HTMLCanvasElement>(null);
  const monthlyRef = useRef<HTMLCanvasElement>(null);
  const modelRef = useRef<HTMLCanvasElement>(null);
  const charts = useRef<Record<string, Chart>>({});

  const createOrUpdate = useCallback((key: string, canvas: HTMLCanvasElement | null, config: any) => {
    if (!canvas) return;
    if (charts.current[key]) {
      const c = charts.current[key];
      c.data = config.data;
      if (config.options) Object.assign(c.options, config.options);
      c.update();
    } else {
      charts.current[key] = new Chart(canvas.getContext('2d')!, config);
    }
  }, []);

  const fetchData = useCallback(async () => {
    setStatus('Refreshing...');
    try {
      const [dailyRes, monthlyRes, blocksRes] = await Promise.all([
        fetch(`${CCUSAGE_BASE}/api/daily`),
        fetch(`${CCUSAGE_BASE}/api/monthly`),
        fetch(`${CCUSAGE_BASE}/api/blocks`),
      ]);
      if (!dailyRes.ok || !monthlyRes.ok || !blocksRes.ok) throw new Error('API request failed');

      const daily: DailyEntry[] = await dailyRes.json().then(d => Array.isArray(d) ? d : []);
      const monthly: MonthlyEntry[] = await monthlyRes.json().then(d => Array.isArray(d) ? d : []);
      const blocks: BlockEntry[] = await blocksRes.json().then(d => Array.isArray(d) ? d : []);

      setError(null);
      updateSummary(daily, monthly);
      renderDailyChart(daily);
      renderBlockChart(blocks);
      renderMonthlyChart(monthly);
      renderModelChart(daily);
      setStatus('Updated ' + new Date().toLocaleTimeString());
    } catch (err: any) {
      setError('Failed to load data: ' + err.message);
      setStatus('Error');
    }
  }, []);

  const updateSummary = (daily: DailyEntry[], monthly: MonthlyEntry[]) => {
    const now = new Date();
    const currentMonthStr = now.toISOString().slice(0, 7);
    const cm = monthly.find(m => m.month === currentMonthStr);
    const monthCost = cm ? cm.totalCost : 0;
    const pct = Math.min((monthCost / MONTHLY_BUDGET) * 100, 100);
    const totalCost = daily.reduce((s, d) => s + (d.totalCost || 0), 0);
    const avgCost = daily.length > 0 ? totalCost / daily.length : 0;
    const totalTokens = daily.reduce((s, d) =>
      s + (d.inputTokens || 0) + (d.outputTokens || 0) + (d.cacheCreationTokens || 0) + (d.cacheReadTokens || 0), 0);

    setSummary({
      monthCost: formatCost(monthCost),
      avgCost: formatCost(avgCost),
      totalTokens: formatTokens(totalTokens),
      daysTracked: daily.length.toString(),
      budgetPct: pct,
      budgetLabel: pct.toFixed(0) + '%',
    });
  };

  const chartDefaults = {
    responsive: true, maintainAspectRatio: false,
    plugins: { legend: { labels: { color: '#aaa', font: { size: 9 }, padding: 6 } } },
    scales: {
      x: { ticks: { color: '#666', font: { size: 8 }, maxRotation: 45 }, grid: { color: '#1e2030' } },
      y: { ticks: { color: '#666', font: { size: 8 } }, grid: { color: '#1e2030' } },
    },
  };

  const renderDailyChart = (daily: DailyEntry[]) => {
    const labels = daily.map(d => d.date);
    const costs = daily.map(d => d.totalCost || 0);
    let cum = 0;
    const cumulativeData = costs.map(c => { cum += c; return cum; });
    const now = new Date();
    const daysInMonth = new Date(now.getFullYear(), now.getMonth() + 1, 0).getDate();
    const dailyBudget = MONTHLY_BUDGET / daysInMonth;
    const budgetLine = costs.map(() => dailyBudget);
    const cumulativeBudget = labels.map(dateStr => {
      const day = parseInt(dateStr.split('-')[2], 10);
      return dailyBudget * day;
    });

    createOrUpdate('daily', dailyRef.current, {
      type: 'bar',
      data: {
        labels,
        datasets: [
          { label: 'Daily Cost', data: costs, backgroundColor: COLORS.cost + '99', borderColor: COLORS.cost, borderWidth: 1, order: 2, yAxisID: 'y' },
          { label: 'Daily Budget', data: budgetLine, type: 'line', borderColor: '#fbbf24', borderWidth: 1.5, borderDash: [4, 3], pointRadius: 0, fill: false, order: 1, yAxisID: 'y' },
          { label: 'Cumulative Cost', data: cumulativeData, type: 'line', borderColor: '#f87171', borderWidth: 1.5, pointRadius: 0, fill: false, order: 0, yAxisID: 'y1' },
          { label: 'Cumulative Budget', data: cumulativeBudget, type: 'line', borderColor: '#fbbf24aa', borderWidth: 1.5, borderDash: [4, 3], pointRadius: 0, fill: false, order: 0, yAxisID: 'y1' },
        ],
      },
      options: {
        ...chartDefaults,
        plugins: {
          ...chartDefaults.plugins,
          legend: { labels: { color: '#aaa', font: { size: 8 }, padding: 4, boxWidth: 10 } },
          tooltip: { callbacks: { label: (ctx: any) => ctx.dataset.label + ': ' + formatCost(ctx.parsed.y) } },
        },
        scales: {
          ...chartDefaults.scales,
          y: { ...chartDefaults.scales.y, position: 'left' as const, ticks: { ...chartDefaults.scales.y.ticks, callback: (v: any) => '$' + Number(v).toFixed(0) } },
          y1: { position: 'right' as const, ticks: { color: '#666', font: { size: 8 }, callback: (v: any) => '$' + Number(v).toFixed(0) }, grid: { drawOnChartArea: false } },
        },
      },
    });
  };

  const renderBlockChart = (blocks: BlockEntry[]) => {
    if (blocks.length === 0) return;
    const allTimes = blocks.map(b => new Date(b.startTime).getTime());
    const minTime = Math.min(...allTimes);
    const maxTime = Math.max(...allTimes);
    const startHour = new Date(minTime); startHour.setMinutes(0, 0, 0);
    const endHour = new Date(maxTime); endHour.setMinutes(0, 0, 0); endHour.setHours(endHour.getHours() + 1);

    const buckets: { time: number; input: number; output: number; cacheWrite: number; cacheRead: number }[] = [];
    for (let t = startHour.getTime(); t <= endHour.getTime(); t += 3600000) {
      buckets.push({ time: t, input: 0, output: 0, cacheWrite: 0, cacheRead: 0 });
    }
    for (const b of blocks) {
      if (b.isGap) continue;
      const tc = b.tokenCounts || { inputTokens: 0, outputTokens: 0, cacheCreationInputTokens: 0, cacheReadInputTokens: 0 };
      const bt = new Date(b.startTime); bt.setMinutes(0, 0, 0);
      const idx = Math.round((bt.getTime() - startHour.getTime()) / 3600000);
      if (idx >= 0 && idx < buckets.length) {
        buckets[idx].input += tc.inputTokens || 0;
        buckets[idx].output += tc.outputTokens || 0;
        buckets[idx].cacheWrite += tc.cacheCreationInputTokens || 0;
        buckets[idx].cacheRead += tc.cacheReadInputTokens || 0;
      }
    }

    const labels = buckets.map(b => {
      const d = new Date(b.time);
      return (d.getMonth() + 1) + '/' + d.getDate() + ' ' + d.getHours().toString().padStart(2, '0') + ':00';
    });

    createOrUpdate('block', blockRef.current, {
      type: 'bar',
      data: {
        labels,
        datasets: [
          { label: 'Input', data: buckets.map(t => t.input), backgroundColor: COLORS.input + 'cc' },
          { label: 'Output', data: buckets.map(t => t.output), backgroundColor: COLORS.output + 'cc' },
          { label: 'Cache Write', data: buckets.map(t => t.cacheWrite), backgroundColor: COLORS.cacheCreation + 'cc' },
          { label: 'Cache Read', data: buckets.map(t => t.cacheRead), backgroundColor: COLORS.cacheRead + 'cc' },
        ],
      },
      options: {
        ...chartDefaults,
        scales: {
          ...chartDefaults.scales,
          x: { ...chartDefaults.scales.x, stacked: true },
          y: { ...chartDefaults.scales.y, stacked: true, ticks: { ...chartDefaults.scales.y.ticks, callback: (v: any) => formatTokens(v) } },
        },
        plugins: {
          ...chartDefaults.plugins,
          tooltip: { callbacks: { label: (ctx: any) => ctx.dataset.label + ': ' + formatTokens(ctx.parsed.y) } },
        },
      },
    });
  };

  const renderMonthlyChart = (monthly: MonthlyEntry[]) => {
    createOrUpdate('monthly', monthlyRef.current, {
      type: 'bar',
      data: {
        labels: monthly.map(m => m.month),
        datasets: [{ label: 'Cost ($)', data: monthly.map(m => m.totalCost || 0), backgroundColor: COLORS.cost + '99', borderColor: COLORS.cost, borderWidth: 1 }],
      },
      options: {
        ...chartDefaults,
        plugins: { ...chartDefaults.plugins, legend: { display: false }, tooltip: { callbacks: { label: (ctx: any) => formatCost(ctx.parsed.y) } } },
        scales: { ...chartDefaults.scales, y: { ...chartDefaults.scales.y, ticks: { ...chartDefaults.scales.y.ticks, callback: (v: any) => '$' + Number(v).toFixed(2) } } },
      },
    });
  };

  const renderModelChart = (daily: DailyEntry[]) => {
    const modelCosts: Record<string, number> = {};
    for (const day of daily) {
      if (day.modelBreakdowns) {
        for (const m of day.modelBreakdowns) {
          modelCosts[m.modelName] = (modelCosts[m.modelName] || 0) + (m.cost || 0);
        }
      }
    }
    const sorted = Object.entries(modelCosts).sort((a, b) => b[1] - a[1]);

    createOrUpdate('model', modelRef.current, {
      type: 'doughnut',
      data: {
        labels: sorted.map(e => e[0]),
        datasets: [{ data: sorted.map(e => e[1]), backgroundColor: COLORS.models.slice(0, sorted.length), borderWidth: 0 }],
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        plugins: {
          legend: { position: 'bottom' as const, labels: { color: '#aaa', font: { size: 9 }, padding: 6 } },
          tooltip: { callbacks: { label: (ctx: any) => ctx.label + ': ' + formatCost(ctx.parsed) } },
        },
      },
    });
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5 * 60 * 1000);
    return () => {
      clearInterval(interval);
      Object.values(charts.current).forEach(c => c.destroy());
    };
  }, [fetchData]);

  const cardStyle: React.CSSProperties = {
    background: '#161822', border: '1px solid #2a2d3a', borderRadius: 6, padding: '5px 10px',
  };
  const chartCardStyle: React.CSSProperties = {
    background: '#161822', border: '1px solid #2a2d3a', borderRadius: 6, padding: '4px 8px',
    overflow: 'hidden', display: 'flex', flexDirection: 'column',
  };

  const budgetColor = summary.budgetPct < 50 ? '#4ade80' : summary.budgetPct < 80 ? '#fbbf24' : '#f87171';

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', overflow: 'hidden' }}>
      <div style={{ background: '#161822', borderBottom: '1px solid #2a2d3a', padding: '4px 16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexShrink: 0 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <button onClick={() => navigate('/')} style={{ background: 'none', border: 'none', color: '#60a5fa', cursor: 'pointer', fontSize: 14, padding: '4px 8px' }}>
            &larr; Dashboard
          </button>
          <span style={{ fontSize: 14, fontWeight: 600, color: '#fff' }}>Claude Code Usage</span>
        </div>
        <span style={{ fontSize: 11, color: '#888' }}>{status}</span>
      </div>

      <div style={{ flex: 1, minHeight: 0, display: 'flex', flexDirection: 'column', padding: '6px 10px', maxWidth: 1200, width: '100%', margin: '0 auto' }}>
        {error && (
          <div style={{ background: '#3b1219', border: '1px solid #7f1d1d', color: '#fca5a5', padding: '4px 10px', borderRadius: 6, marginBottom: 6, fontSize: 12, flexShrink: 0 }}>
            {error}
          </div>
        )}

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: 6, marginBottom: 6, flexShrink: 0 }}>
          <div style={cardStyle}>
            <div style={{ fontSize: 10, color: '#888', textTransform: 'uppercase', letterSpacing: 0.5 }}>Cost This Month</div>
            <div style={{ fontSize: 16, fontWeight: 700, color: '#4ade80' }}>{summary.monthCost}</div>
          </div>
          <div style={cardStyle}>
            <div style={{ fontSize: 10, color: '#888', textTransform: 'uppercase', letterSpacing: 0.5 }}>Avg Daily Cost</div>
            <div style={{ fontSize: 16, fontWeight: 700, color: '#4ade80' }}>{summary.avgCost}</div>
          </div>
          <div style={cardStyle}>
            <div style={{ fontSize: 10, color: '#888', textTransform: 'uppercase', letterSpacing: 0.5 }}>Total Tokens</div>
            <div style={{ fontSize: 16, fontWeight: 700, color: '#60a5fa' }}>{summary.totalTokens}</div>
          </div>
          <div style={cardStyle}>
            <div style={{ fontSize: 10, color: '#888', textTransform: 'uppercase', letterSpacing: 0.5 }}>Days Tracked</div>
            <div style={{ fontSize: 16, fontWeight: 700, color: '#c084fc' }}>{summary.daysTracked}</div>
          </div>
          <div style={cardStyle}>
            <div style={{ fontSize: 10, color: '#888', textTransform: 'uppercase', letterSpacing: 0.5 }}>Budget Used</div>
            <div style={{ fontSize: 16, fontWeight: 700, color: '#fbbf24' }}>{summary.budgetLabel}</div>
            <div style={{ marginTop: 4, height: 5, background: '#2a2d3a', borderRadius: 3, overflow: 'hidden' }}>
              <div style={{ height: '100%', borderRadius: 3, width: summary.budgetPct + '%', backgroundColor: budgetColor, transition: 'width 0.5s ease' }} />
            </div>
          </div>
        </div>

        <div style={{ flex: 1, minHeight: 0, display: 'grid', gridTemplateColumns: '1fr 1fr', gridTemplateRows: '1fr 1fr', gap: 6 }}>
          <div style={chartCardStyle}>
            <h2 style={{ fontSize: 11, fontWeight: 600, color: '#ccc', flexShrink: 0, margin: '0 0 2px' }}>Daily Cost</h2>
            <div style={{ flex: 1, minHeight: 0, position: 'relative' }}><canvas ref={dailyRef} /></div>
          </div>
          <div style={chartCardStyle}>
            <h2 style={{ fontSize: 11, fontWeight: 600, color: '#ccc', flexShrink: 0, margin: '0 0 2px' }}>Token Usage (per block)</h2>
            <div style={{ flex: 1, minHeight: 0, position: 'relative' }}><canvas ref={blockRef} /></div>
          </div>
          <div style={chartCardStyle}>
            <h2 style={{ fontSize: 11, fontWeight: 600, color: '#ccc', flexShrink: 0, margin: '0 0 2px' }}>Monthly Cost Summary</h2>
            <div style={{ flex: 1, minHeight: 0, position: 'relative' }}><canvas ref={monthlyRef} /></div>
          </div>
          <div style={chartCardStyle}>
            <h2 style={{ fontSize: 11, fontWeight: 600, color: '#ccc', flexShrink: 0, margin: '0 0 2px' }}>Cost by Model</h2>
            <div style={{ flex: 1, minHeight: 0, position: 'relative' }}><canvas ref={modelRef} /></div>
          </div>
        </div>
      </div>
    </div>
  );
}
