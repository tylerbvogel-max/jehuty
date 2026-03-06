import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import type { ArchivedConversation } from '../services/api';
import { getArchives, getArchive } from '../services/api';

export default function ArchiveView() {
  const [archives, setArchives] = useState<ArchivedConversation[]>([]);
  const [selectedMarkdown, setSelectedMarkdown] = useState<string | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const navigate = useNavigate();

  useEffect(() => {
    getArchives().then((res) => setArchives(res.data));
  }, []);

  const handleSelect = async (id: string) => {
    setSelectedId(id);
    const res = await getArchive(id);
    setSelectedMarkdown(res.data.summary_markdown);
  };

  return (
    <div style={{ display: 'flex', height: '100vh' }}>
      {/* Sidebar */}
      <div style={{ width: 320, borderRight: '1px solid #334155', overflow: 'auto', flexShrink: 0, display: 'flex', flexDirection: 'column' }}>
        <div style={{ padding: '16px 20px', borderBottom: '1px solid #334155', display: 'flex', alignItems: 'center', gap: 12 }}>
          <button onClick={() => navigate('/')} style={{ background: 'none', border: 'none', color: '#60a5fa', cursor: 'pointer', fontSize: 14 }}>
            &larr; Back
          </button>
          <h2 style={{ margin: 0, fontSize: 18 }}>Archives ({archives.length})</h2>
        </div>

        <div style={{ flex: 1, overflow: 'auto' }}>
          {archives.length === 0 ? (
            <p style={{ padding: 20, color: '#64748b', fontSize: 14 }}>No archived chats yet.</p>
          ) : (
            archives.map((a) => (
              <div
                key={a.id}
                onClick={() => handleSelect(a.id)}
                style={{
                  padding: '12px 20px',
                  borderBottom: '1px solid #1e293b',
                  cursor: 'pointer',
                  background: selectedId === a.id ? '#1e293b' : 'transparent',
                }}
              >
                <div style={{ fontSize: 14, fontWeight: 500 }}>{a.title}</div>
                <div style={{ fontSize: 11, color: '#64748b', marginTop: 4 }}>
                  {a.message_count} messages | {new Date(a.archived_at).toLocaleDateString()}
                </div>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Content */}
      <div style={{ flex: 1, overflow: 'auto', padding: 24 }}>
        {selectedMarkdown ? (
          <pre style={{
            whiteSpace: 'pre-wrap',
            wordBreak: 'break-word',
            fontSize: 14,
            lineHeight: 1.6,
            color: '#e2e8f0',
            fontFamily: 'inherit',
          }}>
            {selectedMarkdown}
          </pre>
        ) : (
          <p style={{ color: '#64748b', fontSize: 14 }}>Select an archive to view.</p>
        )}
      </div>
    </div>
  );
}
