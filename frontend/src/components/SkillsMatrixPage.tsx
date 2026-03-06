import { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { VALID_ROLES, ROLE_NAMES, ROLE_LABELS, getSkillMappings, updateRoleSkills } from '../services/api';
import { SKILL_INFO } from '../data/skills';

export default function SkillsMatrixPage() {
  const navigate = useNavigate();
  const [availableSkills, setAvailableSkills] = useState<string[]>([]);
  const [roleSkills, setRoleSkills] = useState<Record<string, string[]>>({});
  const [saving, setSaving] = useState<string | null>(null); // "skillId:roleKey" currently saving

  const loadData = useCallback(async () => {
    try {
      const res = await getSkillMappings();
      setRoleSkills(res.data.role_skills);
      setAvailableSkills(res.data.available_skills);
    } catch { /* ignore */ }
  }, []);

  useEffect(() => { loadData(); }, [loadData]);

  const toggleSkill = async (role: string, skillId: string) => {
    const key = `${skillId}:${role}`;
    if (saving) return;
    setSaving(key);
    const attached = roleSkills[role] || [];
    const isAttached = attached.includes(skillId);
    const updated = isAttached ? attached.filter(s => s !== skillId) : [...attached, skillId];
    try {
      await updateRoleSkills(role, updated);
      setRoleSkills(prev => ({ ...prev, [role]: updated }));
    } catch (e) {
      console.error('Failed to update skills', e);
    }
    setSaving(null);
  };

  return (
    <div style={{
      minHeight: '100vh', background: '#0f172a', color: '#e2e8f0',
      fontFamily: "'Inter', -apple-system, sans-serif",
    }}>
      {/* Header */}
      <div style={{
        display: 'flex', alignItems: 'center', gap: 16, padding: '16px 24px',
        borderBottom: '1px solid #1e293b',
      }}>
        <button
          onClick={() => navigate('/')}
          style={{
            background: '#1e293b', border: '1px solid #334155', color: '#94a3b8',
            borderRadius: 8, padding: '6px 14px', cursor: 'pointer', fontSize: 13,
            fontWeight: 500, transition: 'all 0.15s',
          }}
          onMouseEnter={e => { e.currentTarget.style.background = '#334155'; e.currentTarget.style.color = '#e2e8f0'; }}
          onMouseLeave={e => { e.currentTarget.style.background = '#1e293b'; e.currentTarget.style.color = '#94a3b8'; }}
        >
          &larr; Dashboard
        </button>
        <h1 style={{ margin: 0, fontSize: 20, fontWeight: 700 }}>Skills Matrix</h1>
        <span style={{ fontSize: 12, color: '#64748b' }}>
          {availableSkills.length} skills &times; {VALID_ROLES.length} roles
        </span>
      </div>

      {/* Matrix */}
      <div style={{ overflow: 'auto', padding: '20px 24px', maxHeight: 'calc(100vh - 65px)' }}>
        <table style={{
          borderCollapse: 'separate', borderSpacing: 0,
          width: 'max-content', minWidth: '100%',
        }}>
          <thead>
            <tr>
              {/* Top-left corner cell */}
              <th style={{
                position: 'sticky', left: 0, top: 0, zIndex: 3,
                background: '#0f172a', padding: '8px 16px',
                borderBottom: '2px solid #334155', borderRight: '2px solid #334155',
                textAlign: 'left', fontSize: 11, color: '#64748b', fontWeight: 600,
                textTransform: 'uppercase', letterSpacing: '0.05em',
                minWidth: 180,
              }}>
                Skill / Role
              </th>
              {/* Role column headers */}
              {VALID_ROLES.map(role => (
                <th key={role} style={{
                  position: 'sticky', top: 0, zIndex: 2,
                  background: '#0f172a', padding: '8px 4px',
                  borderBottom: '2px solid #334155',
                  minWidth: 64, maxWidth: 72,
                  textAlign: 'center', verticalAlign: 'bottom',
                }}>
                  <div
                    onClick={() => navigate(`/role/${role}`)}
                    style={{
                      cursor: 'pointer', display: 'flex', flexDirection: 'column',
                      alignItems: 'center', gap: 4,
                    }}
                    title={`${ROLE_NAMES[role]} — ${ROLE_LABELS[role]}`}
                  >
                    <span style={{
                      fontSize: 11, fontWeight: 700, color: '#e2e8f0',
                      lineHeight: 1.2, wordBreak: 'break-word',
                    }}>
                      {ROLE_NAMES[role] || role}
                    </span>
                    <span style={{
                      fontSize: 9, color: '#64748b', fontWeight: 500,
                      lineHeight: 1.1, maxWidth: 60, textAlign: 'center',
                      overflow: 'hidden', textOverflow: 'ellipsis',
                      display: '-webkit-box', WebkitLineClamp: 2,
                      WebkitBoxOrient: 'vertical',
                    }}>
                      {ROLE_LABELS[role] || role}
                    </span>
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {availableSkills.map(skillId => {
              const info = SKILL_INFO[skillId];
              const color = info?.color || '#475569';
              return (
                <tr key={skillId}>
                  {/* Skill label — sticky left */}
                  <td style={{
                    position: 'sticky', left: 0, zIndex: 1,
                    background: '#0f172a', padding: '6px 16px',
                    borderBottom: '1px solid #1e293b', borderRight: '2px solid #334155',
                    whiteSpace: 'nowrap',
                  }}>
                    <div
                      onClick={() => navigate(`/skill/${skillId}`)}
                      style={{
                        display: 'flex', alignItems: 'center', gap: 8,
                        cursor: 'pointer',
                      }}
                      title={info?.description || skillId}
                    >
                      <span style={{
                        width: 8, height: 8, borderRadius: '50%',
                        background: color, flexShrink: 0,
                        boxShadow: `0 0 6px ${color}60`,
                      }} />
                      <span style={{
                        fontSize: 12, fontWeight: 600, color: '#cbd5e1',
                      }}>
                        {info?.label || skillId}
                      </span>
                    </div>
                  </td>
                  {/* Toggle cells */}
                  {VALID_ROLES.map(role => {
                    const attached = roleSkills[role] || [];
                    const isAttached = attached.includes(skillId);
                    const isSaving = saving === `${skillId}:${role}`;
                    return (
                      <td key={role} style={{
                        padding: 4, textAlign: 'center',
                        borderBottom: '1px solid #1e293b',
                      }}>
                        <button
                          onClick={() => toggleSkill(role, skillId)}
                          disabled={!!saving}
                          style={{
                            width: 36, height: 36, borderRadius: 8,
                            border: `1.5px solid ${isAttached ? color : '#334155'}`,
                            background: isAttached ? color + '25' : '#1e293b',
                            cursor: saving ? 'default' : 'pointer',
                            display: 'flex', alignItems: 'center', justifyContent: 'center',
                            transition: 'all 0.15s',
                            opacity: isSaving ? 0.5 : 1,
                            margin: '0 auto',
                          }}
                          title={`${isAttached ? 'Remove' : 'Add'} ${info?.label || skillId} ${isAttached ? 'from' : 'to'} ${ROLE_NAMES[role]}`}
                          onMouseEnter={e => {
                            if (!saving) {
                              e.currentTarget.style.borderColor = color;
                              e.currentTarget.style.background = isAttached ? color + '40' : color + '15';
                            }
                          }}
                          onMouseLeave={e => {
                            e.currentTarget.style.borderColor = isAttached ? color : '#334155';
                            e.currentTarget.style.background = isAttached ? color + '25' : '#1e293b';
                          }}
                        >
                          {isAttached && (
                            <span style={{
                              width: 10, height: 10, borderRadius: '50%',
                              background: color,
                              boxShadow: `0 0 8px ${color}80`,
                            }} />
                          )}
                        </button>
                      </td>
                    );
                  })}
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
