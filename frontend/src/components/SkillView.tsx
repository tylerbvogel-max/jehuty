import { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import ReactMarkdown from 'react-markdown';
import { ROLE_NAMES, ROLE_LABELS, getSkillContent } from '../services/api';
import { SKILL_INFO } from '../data/skills';

export default function SkillView() {
  const { skillId } = useParams<{ skillId: string }>();
  const navigate = useNavigate();
  const [content, setContent] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const skill = skillId ? SKILL_INFO[skillId] : null;

  useEffect(() => {
    if (!skillId) return;
    setLoading(true);
    setError(null);
    getSkillContent(skillId)
      .then((res) => {
        // Strip YAML frontmatter (--- ... ---) if present
        let md = res.data.content;
        if (md.startsWith('---')) {
          const endIdx = md.indexOf('---', 3);
          if (endIdx > 0) md = md.slice(endIdx + 3).trim();
        }
        setContent(md);
      })
      .catch(() => {
        setError('Could not load skill file.');
        setContent(null);
      })
      .finally(() => setLoading(false));
  }, [skillId]);

  if (!skill) {
    return (
      <div style={{ padding: 40, textAlign: 'center' }}>
        <h1 style={{ color: '#e2e8f0', marginBottom: 16 }}>Skill Not Found</h1>
        <p style={{ color: '#64748b', marginBottom: 24 }}>The skill &ldquo;{skillId}&rdquo; does not exist.</p>
        <button onClick={() => navigate('/')} style={btnStyle}>&larr; Back to Dashboard</button>
      </div>
    );
  }

  return (
    <div style={{ padding: '24px 40px', maxWidth: 900, margin: '0 auto' }}>
      {/* Header */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 16, marginBottom: 24 }}>
        <button onClick={() => navigate('/')} style={btnStyle}>&larr;</button>
        <div style={{
          width: 48, height: 48,
          background: `linear-gradient(135deg, ${skill.color}99, ${skill.color}44)`,
          border: `2px solid ${skill.color}`,
          clipPath: 'polygon(30% 0%, 70% 0%, 100% 50%, 70% 100%, 30% 100%, 0% 50%)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
        }}>
          <span style={{ fontSize: 12, fontWeight: 700, color: '#e2e8f0' }}>
            {skill.label.slice(0, 3).toUpperCase()}
          </span>
        </div>
        <div>
          <h1 style={{ margin: 0, fontSize: 28, fontWeight: 700, color: '#e2e8f0' }}>{skill.label}</h1>
          <div style={{ fontSize: 13, color: '#64748b', marginTop: 4 }}>
            Skill ID: <code style={{ background: '#1e293b', padding: '2px 6px', borderRadius: 4, color: skill.color }}>{skillId}</code>
          </div>
        </div>
      </div>

      {/* Quick metadata row */}
      <div style={{ display: 'flex', gap: 12, marginBottom: 20, flexWrap: 'wrap' }}>
        {skill.relatedRoles && skill.relatedRoles.length > 0 && skill.relatedRoles.map((roleKey) => (
          <button
            key={roleKey}
            onClick={() => navigate(`/role/${roleKey}`)}
            style={{
              background: skill.color + '22', border: `1px solid ${skill.color}44`,
              borderRadius: 8, padding: '6px 12px', fontSize: 12, color: skill.color,
              cursor: 'pointer', fontWeight: 600, transition: 'all 0.15s',
            }}
            onMouseEnter={(e) => { (e.currentTarget as HTMLButtonElement).style.background = skill.color + '44'; }}
            onMouseLeave={(e) => { (e.currentTarget as HTMLButtonElement).style.background = skill.color + '22'; }}
          >
            {ROLE_NAMES[roleKey] || roleKey} — {ROLE_LABELS[roleKey] || roleKey}
          </button>
        ))}
      </div>

      {/* Full SKILL.md content */}
      <div style={cardStyle}>
        {loading && (
          <div style={{ color: '#64748b', fontSize: 14, padding: 20, textAlign: 'center' }}>
            Loading skill content...
          </div>
        )}
        {error && (
          <div style={{ color: '#f87171', fontSize: 14, padding: 20 }}>
            {error}
            <div style={{ marginTop: 12, color: '#64748b' }}>
              <strong>Description:</strong> {skill.description}
            </div>
          </div>
        )}
        {content && (
          <div className="skill-markdown">
            <ReactMarkdown>{content}</ReactMarkdown>
          </div>
        )}
      </div>

      {/* Invoke instruction */}
      <div style={{ ...cardStyle, marginTop: 16 }}>
        <h2 style={sectionTitle}>Invoke this Skill</h2>
        <code style={{
          display: 'block', background: '#0f172a', border: '1px solid #334155',
          borderRadius: 8, padding: '12px 16px', color: skill.color, fontSize: 14,
          fontFamily: 'JetBrains Mono, monospace',
        }}>
          /{skillId}
        </code>
      </div>
    </div>
  );
}

const btnStyle: React.CSSProperties = {
  padding: '8px 14px', borderRadius: 8, border: '1px solid #475569',
  background: 'transparent', color: '#cbd5e1', cursor: 'pointer', fontSize: 16, fontWeight: 600,
};

const cardStyle: React.CSSProperties = {
  background: '#1e293b', borderRadius: 12, border: '1px solid #334155', padding: '20px 24px', marginBottom: 16,
};

const sectionTitle: React.CSSProperties = {
  fontSize: 14, fontWeight: 600, color: '#64748b', textTransform: 'uppercase',
  letterSpacing: '0.05em', marginTop: 0, marginBottom: 12,
};
