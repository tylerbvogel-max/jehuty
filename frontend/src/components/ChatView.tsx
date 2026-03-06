import { useState, useEffect, useRef, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import type { Agent, Message } from '../services/api';
import {
  getAgent, getAgents, getRoleMessages, sendRoleMessage, getMessages, sendMessage,
  stopAgent, selfReflect, updateRole, uploadFile, ROLE_LABELS, ROLE_NAMES,
} from '../services/api';
import { wsClient } from '../services/websocket';
import ReactMarkdown from 'react-markdown';

const MODEL_BADGES: Record<string, { label: string; color: string; cost: string }> = {
  // Current models
  'claude-opus-4-6':   { label: 'Opus 4.6',   color: '#a78bfa', cost: '$5/$25' },
  'claude-sonnet-4-6': { label: 'Sonnet 4.6', color: '#f59e0b', cost: '$3/$15' },
  'claude-haiku-4-5':  { label: 'Haiku 4.5',  color: '#4ade80', cost: '$1/$5' },
  // Legacy models
  'claude-opus-4-5':   { label: 'Opus 4.5',   color: '#c4b5fd', cost: '$3/$15' },
  'claude-opus-4-1':   { label: 'Opus 4.1',   color: '#c4b5fd', cost: '$3/$15' },
  'claude-sonnet-4-5': { label: 'Sonnet 4.5', color: '#fbbf24', cost: '$3/$15' },
  'claude-sonnet-4-0': { label: 'Sonnet 4',   color: '#fbbf24', cost: '$3/$15' },
  'claude-opus-4-0':   { label: 'Opus 4',     color: '#c4b5fd', cost: '$3/$15' },
  'claude-3-haiku-20240307': { label: 'Haiku 3', color: '#86efac', cost: '$0.25/$1.25' },
  // Legacy aliases (old full IDs that may appear in existing messages)
  'claude-haiku-4-5-20251001':  { label: 'Haiku 4.5',  color: '#4ade80', cost: '$1/$5' },
  'claude-sonnet-4-5-20250514': { label: 'Sonnet 4.5', color: '#fbbf24', cost: '$3/$15' },
};

export default function ChatView() {
  const { roleKey, id: legacyAgentId } = useParams<{ roleKey?: string; id?: string }>();
  const navigate = useNavigate();
  const [agent, setAgent] = useState<Agent | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [currentRoleKey, setCurrentRoleKey] = useState<string | null>(roleKey || null);
  const draftKey = `jehuty:draft:role:${currentRoleKey || legacyAgentId}`;
  const [input, setInput] = useState(() => localStorage.getItem(draftKey) || '');
  const [loading, setLoading] = useState(false);
  const [reflecting, setReflecting] = useState(false);
  const [modelOverride, setModelOverride] = useState<string>('');
  const [modelSynced, setModelSynced] = useState(false);
  const [filterMode, setFilterMode] = useState<'role' | 'all'>('role');
  const [copiedId, setCopiedId] = useState<string | number | null>(null);
  const [thinkingStatus, setThinkingStatus] = useState<string>('');
  const [activityLog, setActivityLog] = useState<string[]>([]);
  const [activityExpanded, setActivityExpanded] = useState(false);
  const [streamingText, setStreamingText] = useState<string>('');
  const [streamingThinking, setStreamingThinking] = useState<string>('');
  const [expandedThinking, setExpandedThinking] = useState<Set<number>>(new Set());
  const [errorBanner, setErrorBanner] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [attachedImages, setAttachedImages] = useState<Array<{ path: string; previewUrl: string; name: string }>>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const dragCounterRef = useRef(0);

  const copyMessage = useCallback((msgId: string | number, content: string) => {
    navigator.clipboard.writeText(content).then(() => {
      setCopiedId(msgId);
      setTimeout(() => setCopiedId((prev) => (prev === msgId ? null : prev)), 1500);
    });
  }, []);

  const updateInput = (val: string) => {
    setInput(val);
    if (val) localStorage.setItem(draftKey, val);
    else localStorage.removeItem(draftKey);
  };

  // Load agent and messages
  useEffect(() => {
    const loadData = async () => {
      if (roleKey) {
        // Role-based route: find agent by role
        setCurrentRoleKey(roleKey);
        const res = await getAgents();
        const roleAgent = res.data.find((a) => a.role === roleKey);
        if (roleAgent) {
          setAgent(roleAgent);
          if (roleAgent.status === 'running') setLoading(true);
        }
        // Load messages for this role
        const msgRes = await getRoleMessages(roleKey);
        setMessages(msgRes.data);
      } else if (legacyAgentId) {
        // Legacy agent-based route: redirect to role-based if possible
        const res = await getAgent(legacyAgentId);
        setAgent(res.data);
        if (res.data.role) {
          setCurrentRoleKey(res.data.role);
          navigate(`/role/${res.data.role}`, { replace: true });
          return;
        }
        if (res.data.status === 'running') setLoading(true);
        const msgRes = await getMessages(legacyAgentId);
        setMessages(msgRes.data);
      }
    };
    loadData();

    wsClient.connect();
    const unsub = wsClient.onStatusChange((agentId, status) => {
      setAgent((prev) => {
        if (prev && prev.id === agentId) {
          if (status === 'idle' || status === 'error') {
            setLoading(false);
            setThinkingStatus('');
            setActivityLog([]);
            setActivityExpanded(false);
            setStreamingText('');
            setStreamingThinking('');
          }
          return { ...prev, status };
        }
        return prev;
      });
    });

    const unsubMsg = wsClient.onNewMessage((_agentId, msgRoleKey, messageData) => {
      // Clear streaming state — final message replaces stream
      if ((roleKey && msgRoleKey === roleKey) || (legacyAgentId && _agentId === legacyAgentId)) {
        setStreamingText('');
        setStreamingThinking('');
      }

      // Use message data directly from WS if available, otherwise fall back to fetch
      if ((roleKey && msgRoleKey === roleKey) || (legacyAgentId && _agentId === legacyAgentId)) {
        if (messageData && messageData.id && messageData.content) {
          const newMsg: Message = {
            id: messageData.id,
            conversation_id: '',
            role: messageData.role || 'assistant',
            content: messageData.content,
            model_used: messageData.model_used || null,
            from_agent_id: null,
            triggered_by: null,
            role_context: messageData.role_context || null,
            thinking_text: messageData.thinking_text || null,
            input_tokens: messageData.input_tokens || null,
            output_tokens: messageData.output_tokens || null,
            cache_read_tokens: messageData.cache_read_tokens || null,
            cache_creation_tokens: messageData.cache_creation_tokens || null,
            created_at: messageData.created_at || new Date().toISOString(),
          };
          setMessages((prev) => [...prev, newMsg]);
        } else if (roleKey) {
          getRoleMessages(roleKey).then((res) => setMessages(res.data));
        } else if (legacyAgentId) {
          getMessages(legacyAgentId).then((res) => setMessages(res.data));
        }
      }
    });

    const unsubThinking = wsClient.onThinking((_agentId, status, thinkingRoleKey) => {
      if ((roleKey && thinkingRoleKey === roleKey) || (legacyAgentId && _agentId === legacyAgentId)) {
        setThinkingStatus(status);
        if (status) {
          setActivityLog((prev) => (prev.length === 0 || prev[prev.length - 1] !== status) ? [...prev, status] : prev);
        }
      }
    });

    const unsubChunk = wsClient.onResponseChunk((chunkRoleKey, text) => {
      if (roleKey && chunkRoleKey === roleKey) {
        setStreamingText((prev) => prev + text);
      }
    });

    const unsubRespThinking = wsClient.onResponseThinking((thinkRoleKey, thinking) => {
      if (roleKey && thinkRoleKey === roleKey) {
        setStreamingThinking((prev) => prev + thinking);
      }
    });

    const unsubMaxTokens = wsClient.onMaxTokensChange((agentId, maxOutputTokens) => {
      setAgent((prev) => (prev && prev.id === agentId ? { ...prev, max_output_tokens: maxOutputTokens } : prev));
    });

    const unsubModel = wsClient.onModelChange((agentId, newModelId) => {
      setAgent((prev) => {
        if (prev && prev.id === agentId) {
          setModelOverride(newModelId);
          return { ...prev, model_id: newModelId };
        }
        return prev;
      });
    });

    const unsubError = wsClient.onError((_agentId, errRoleKey, error) => {
      if ((roleKey && errRoleKey === roleKey) || (legacyAgentId && _agentId === legacyAgentId)) {
        setErrorBanner(error);
        setLoading(false);
        setStreamingText('');
        setStreamingThinking('');
        // Auto-dismiss error banner after 10s
        setTimeout(() => setErrorBanner((prev) => prev === error ? null : prev), 10000);
      }
    });

    const unsubComplete = wsClient.onResponseComplete((completeRoleKey, _agentId) => {
      if ((roleKey && completeRoleKey === roleKey) || (legacyAgentId && _agentId === legacyAgentId)) {
        setLoading(false);
        setThinkingStatus('');
        setActivityLog([]);
        setActivityExpanded(false);
      }
    });

    return () => { unsub(); unsubMsg(); unsubThinking(); unsubChunk(); unsubRespThinking(); unsubMaxTokens(); unsubModel(); unsubError(); unsubComplete(); };
  }, [roleKey, legacyAgentId]);

  // Sync model dropdown from agent's model_id on first load
  useEffect(() => {
    if (agent?.model_id && !modelSynced) {
      setModelOverride(agent.model_id);
      setModelSynced(true);
    }
  }, [agent?.model_id, modelSynced]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, filterMode, streamingText, streamingThinking, thinkingStatus]);

  // Restore textarea height for saved draft
  useEffect(() => {
    if (inputRef.current && input) {
      inputRef.current.style.height = 'auto';
      inputRef.current.style.height = Math.min(inputRef.current.scrollHeight, 200) + 'px';
    }
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const handleSend = async () => {
    if ((!input.trim() && attachedImages.length === 0) || loading) return;

    // Build content with image paths
    let content = input.trim();
    if (attachedImages.length > 0) {
      const imagePaths = attachedImages.map((img) => `[Image: ${img.path}]`).join('\n');
      content = content ? `${content}\n\n${imagePaths}` : imagePaths;
    }

    updateInput('');
    // Clean up preview URLs and clear attached images
    attachedImages.forEach((img) => URL.revokeObjectURL(img.previewUrl));
    setAttachedImages([]);
    if (inputRef.current) inputRef.current.style.height = 'auto';
    setLoading(true);
    setThinkingStatus('');
    setActivityLog([]);
    setActivityExpanded(false);

    const tempMsg: Message = {
      id: Date.now(),
      conversation_id: '',
      role: 'user',
      content,
      model_used: null,
      from_agent_id: null,
      triggered_by: null,
      role_context: currentRoleKey,
      thinking_text: null,
      input_tokens: null,
      output_tokens: null,
      cache_read_tokens: null,
      cache_creation_tokens: null,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempMsg]);

    try {
      if (currentRoleKey) {
        await sendRoleMessage(currentRoleKey, content, modelOverride || null);
      } else if (legacyAgentId) {
        await sendMessage(legacyAgentId, content, modelOverride || null);
      }
    } catch {
      setMessages((prev) => [
        ...prev,
        { id: Date.now() + 1, conversation_id: '', role: 'assistant', content: 'Error sending message.', model_used: null, from_agent_id: null, triggered_by: null, role_context: null, thinking_text: null, input_tokens: null, output_tokens: null, cache_read_tokens: null, cache_creation_tokens: null, created_at: new Date().toISOString() },
      ]);
      setLoading(false);
    }
  };

  const handleStop = async () => {
    if (!agent) return;
    await stopAgent(agent.id);
  };

  const handleReflect = async () => {
    if (!agent || reflecting || loading) return;
    setReflecting(true);

    const reflectNotice: Message = {
      id: Date.now(),
      conversation_id: '',
      role: 'assistant',
      content: 'Self-reflecting... reviewing conversation and updating role document.',
      model_used: null,
      from_agent_id: null,
      triggered_by: null,
      role_context: currentRoleKey,
      thinking_text: null,
      input_tokens: null,
      output_tokens: null,
      cache_read_tokens: null,
      cache_creation_tokens: null,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, reflectNotice]);

    try {
      await selfReflect(agent.id);
      if (currentRoleKey) {
        const res = await getRoleMessages(currentRoleKey);
        setMessages(res.data);
      }
    } catch {
      setMessages((prev) => [
        ...prev,
        { id: Date.now() + 1, conversation_id: '', role: 'assistant', content: 'Self-reflection failed.', model_used: null, from_agent_id: null, triggered_by: null, role_context: null, thinking_text: null, input_tokens: null, output_tokens: null, cache_read_tokens: null, cache_creation_tokens: null, created_at: new Date().toISOString() },
      ]);
    } finally {
      setReflecting(false);
    }
  };

  const TOKEN_PRESETS = [0, 512, 1024, 2048, 4096];

  const cycleMaxTokens = async () => {
    if (!agent || !currentRoleKey) return;
    const current = agent.max_output_tokens || 0;
    const idx = TOKEN_PRESETS.indexOf(current);
    const next = TOKEN_PRESETS[(idx + 1) % TOKEN_PRESETS.length];
    setAgent((prev) => (prev ? { ...prev, max_output_tokens: next } : prev));
    try {
      await updateRole(currentRoleKey, { max_output_tokens: next });
    } catch {
      setAgent((prev) => (prev ? { ...prev, max_output_tokens: current } : prev));
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // Drag-and-drop handlers for image upload
  const handleDragEnter = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    dragCounterRef.current++;
    if (e.dataTransfer.types.includes('Files')) {
      setIsDragging(true);
    }
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    dragCounterRef.current--;
    if (dragCounterRef.current === 0) {
      setIsDragging(false);
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
  };

  const handleDrop = async (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    dragCounterRef.current = 0;
    setIsDragging(false);

    const files = Array.from(e.dataTransfer.files).filter((f) =>
      f.type.startsWith('image/')
    );

    if (files.length === 0) return;

    setUploading(true);

    for (const file of files) {
      try {
        // Create preview URL from the file
        const previewUrl = URL.createObjectURL(file);
        const result = await uploadFile(file);

        setAttachedImages((prev) => [
          ...prev,
          { path: result.path, previewUrl, name: file.name },
        ]);
      } catch (err) {
        console.error('Upload failed:', err);
      }
    }

    setUploading(false);
    inputRef.current?.focus();
  };

  const removeAttachedImage = (index: number) => {
    setAttachedImages((prev) => {
      // Revoke the blob URL to free memory
      URL.revokeObjectURL(prev[index].previewUrl);
      return prev.filter((_, i) => i !== index);
    });
  };

  // Filter messages: "role" mode shows only messages for this role prominently
  const filteredMessages = filterMode === 'all'
    ? messages
    : messages.filter((msg) => !msg.role_context || msg.role_context === currentRoleKey);

  // For "all" mode, determine if a message is from a different role (dimmed)
  const isOtherRole = (msg: Message) => {
    return filterMode === 'all' && msg.role_context && msg.role_context !== currentRoleKey;
  };

  const getRoleLabel = (rc: string | null): string | null => {
    if (!rc) return null;
    const name = ROLE_NAMES[rc];
    const label = ROLE_LABELS[rc];
    if (name && label) return `${name} (${label})`;
    return rc;
  };

  const roleName = currentRoleKey ? (ROLE_NAMES[currentRoleKey] || currentRoleKey) : agent?.name || 'Ender';
  const roleLabel = currentRoleKey ? (ROLE_LABELS[currentRoleKey] || currentRoleKey) : '';

  const sessionTokenTotal = messages.reduce((sum, msg) => {
    return sum + (msg.input_tokens || 0) + (msg.output_tokens || 0);
  }, 0);

  // Context window usage: total input = input_tokens + cache_read + cache_creation
  const CONTEXT_WINDOW = 200_000;
  const lastAssistant = [...messages].reverse().find((m) => m.role === 'assistant' && (m.input_tokens || m.cache_read_tokens));
  const contextTokens = lastAssistant
    ? (lastAssistant.input_tokens || 0) + (lastAssistant.cache_read_tokens || 0) + (lastAssistant.cache_creation_tokens || 0)
    : 0;
  const contextPct = contextTokens > 0 ? Math.min((contextTokens / CONTEXT_WINDOW) * 100, 100) : 0;

  const formatTokenCount = (n: number): string => {
    if (n >= 1_000_000) return (n / 1_000_000).toFixed(1) + 'M';
    if (n >= 1_000) return (n / 1_000).toFixed(1) + 'k';
    return String(n);
  };

  const toggleThinking = (msgId: number) => {
    setExpandedThinking((prev) => {
      const next = new Set(prev);
      if (next.has(msgId)) next.delete(msgId);
      else next.add(msgId);
      return next;
    });
  };

  // Quick-action buttons: detect actionable suggestions in the last assistant message
  const quickActions = (() => {
    if (loading || !messages.length) return [];
    const lastMsg = [...messages].reverse().find((m) => m.role === 'assistant');
    if (!lastMsg) return [];
    const text = lastMsg.content.toLowerCase();

    const actions: Array<{ label: string; message: string; icon: string; color: string }> = [];

    // Commit/push patterns
    if (text.includes('commit') || text.includes('push') || text.includes('deployed') || text.includes('all done') || text.includes('complete') || text.includes("let's commit")) {
      actions.push({ label: 'Commit & Push', message: 'commit and push', icon: '⬆', color: '#22c55e' });
    }

    // Approval / confirmation patterns
    if (text.includes('want me to') || text.includes('shall i') || text.includes('should i') || text.includes('ready to') || text.includes('proceed?') || text.includes('go ahead?')) {
      actions.push({ label: 'Yes, do it', message: 'yes, do it', icon: '✓', color: '#3b82f6' });
    }

    // Continue patterns
    if (text.includes('next step') || text.includes('moving on') || text.includes('what\'s next') || text.includes('anything else')) {
      actions.push({ label: 'Continue', message: 'continue', icon: '→', color: '#8b5cf6' });
    }

    // Build/test patterns
    if (text.includes('build') || text.includes('test') || text.includes('compile')) {
      if (!actions.some((a) => a.label === 'Commit & Push')) {
        actions.push({ label: 'Build & Test', message: 'build and test it', icon: '⚡', color: '#f59e0b' });
      }
    }

    return actions;
  })();

  const handleQuickAction = (message: string) => {
    updateInput(message);
    // Auto-send after a brief moment so the user sees what was clicked
    setTimeout(() => {
      setInput('');
      localStorage.removeItem(draftKey);
      const syntheticSend = async () => {
        setLoading(true);
        setThinkingStatus('');
        setActivityLog([]);
        setActivityExpanded(false);
        const tempMsg: Message = {
          id: Date.now(),
          conversation_id: '',
          role: 'user',
          content: message,
          model_used: null,
          from_agent_id: null,
          triggered_by: null,
          role_context: currentRoleKey,
          thinking_text: null,
          input_tokens: null,
          output_tokens: null,
          cache_read_tokens: null,
          cache_creation_tokens: null,
          created_at: new Date().toISOString(),
        };
        setMessages((prev) => [...prev, tempMsg]);
        try {
          if (currentRoleKey) {
            await sendRoleMessage(currentRoleKey, message, modelOverride || null);
          } else if (legacyAgentId) {
            await sendMessage(legacyAgentId, message, modelOverride || null);
          }
        } catch {
          setMessages((prev) => [
            ...prev,
            { id: Date.now() + 1, conversation_id: '', role: 'assistant', content: 'Error sending message.', model_used: null, from_agent_id: null, triggered_by: null, role_context: null, thinking_text: null, input_tokens: null, output_tokens: null, cache_read_tokens: null, cache_creation_tokens: null, created_at: new Date().toISOString() },
          ]);
          setLoading(false);
        }
      };
      syntheticSend();
    }, 50);
  };

  if (!currentRoleKey && !legacyAgentId) return <div style={{ padding: 24, color: '#94a3b8' }}>Loading...</div>;

  return (
    <div
      style={{ display: 'flex', flexDirection: 'column', height: '100vh', position: 'relative' }}
      onDragEnter={handleDragEnter}
      onDragLeave={handleDragLeave}
      onDragOver={handleDragOver}
      onDrop={handleDrop}
    >
      {/* Drag overlay */}
      {isDragging && (
        <div style={{
          position: 'absolute', inset: 0, zIndex: 100,
          background: 'rgba(59, 130, 246, 0.15)',
          border: '3px dashed #3b82f6',
          borderRadius: 12,
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          pointerEvents: 'none',
        }}>
          <div style={{
            background: '#1e293b', padding: '24px 48px', borderRadius: 12,
            border: '1px solid #3b82f6', textAlign: 'center',
          }}>
            <div style={{ fontSize: 32, marginBottom: 8 }}>📷</div>
            <div style={{ color: '#e2e8f0', fontSize: 16, fontWeight: 600 }}>Drop image here</div>
            <div style={{ color: '#64748b', fontSize: 13, marginTop: 4 }}>File will be saved for Claude Code to access</div>
          </div>
        </div>
      )}
      {/* Header */}
      <div style={{ padding: '12px 24px', borderBottom: '1px solid #334155', display: 'flex', alignItems: 'center', gap: 16, flexShrink: 0, flexWrap: 'wrap' }}>
        <button onClick={() => navigate('/')} style={{ background: 'none', border: 'none', color: '#60a5fa', cursor: 'pointer', fontSize: 14 }}>
          &larr; Back
        </button>
        <h2 style={{ margin: 0, fontSize: 18 }}>{roleName}</h2>
        {roleLabel && (
          <span style={{
            padding: '2px 8px', borderRadius: 6, fontSize: 11, fontWeight: 600,
            background: '#1e40af', color: '#93c5fd',
          }}>
            {roleLabel}
          </span>
        )}
        {agent && (
          <span style={{
            padding: '2px 10px', borderRadius: 9999, fontSize: 12, fontWeight: 600,
            background: agent.status === 'running' ? '#facc15' : agent.status === 'error' ? '#f87171' : '#4ade80',
            color: '#0f172a',
          }}>
            {agent.status}
          </span>
        )}

        {agent && (
          <span
            onClick={cycleMaxTokens}
            title={`Max tokens: ${(agent.max_output_tokens || 0) === 0 ? 'unlimited' : agent.max_output_tokens} (click to change)`}
            style={{
              padding: '2px 8px', borderRadius: 6, fontSize: 11, fontWeight: 600, cursor: 'pointer',
              background: (agent.max_output_tokens || 0) > 0 ? '#854d0e' : '#1e293b',
              color: (agent.max_output_tokens || 0) > 0 ? '#fbbf24' : '#64748b',
              border: `1px solid ${(agent.max_output_tokens || 0) > 0 ? '#a16207' : '#334155'}`,
              transition: 'transform 0.15s',
            }}
            onMouseEnter={(e) => { (e.currentTarget as HTMLSpanElement).style.transform = 'scale(1.1)'; }}
            onMouseLeave={(e) => { (e.currentTarget as HTMLSpanElement).style.transform = 'scale(1)'; }}
          >
            {(agent.max_output_tokens || 0) === 0 ? '\u221e tok' : `${agent.max_output_tokens} tok`}
          </span>
        )}

        <select
          value={modelOverride}
          onChange={(e) => {
            const newModel = e.target.value;
            setModelOverride(newModel);
            // Persist to agent so Dashboard hexagon stays in sync
            if (currentRoleKey && newModel) {
              updateRole(currentRoleKey, { model_id: newModel }).catch(() => {});
            }
          }}
          title={modelOverride ? `${MODEL_BADGES[modelOverride]?.label || modelOverride} (${MODEL_BADGES[modelOverride]?.cost || '?'}/1M)` : 'Select a model'}
          style={{ padding: '3px 8px', borderRadius: 6, border: '1px solid #475569', background: '#0f172a', color: '#e2e8f0', fontSize: 12, marginLeft: 4, maxWidth: 260 }}
        >
          <optgroup label="✨ Recommended">
            <option value="claude-opus-4-6">Opus 4.6 — $5/$25 per 1M</option>
            <option value="claude-sonnet-4-6">Sonnet 4.6 — $3/$15 per 1M</option>
            <option value="claude-haiku-4-5">Haiku 4.5 — $1/$5 per 1M</option>
          </optgroup>
          <optgroup label="📦 Legacy">
            <option value="claude-opus-4-5">Opus 4.5 — $3/$15 per 1M</option>
            <option value="claude-opus-4-1">Opus 4.1 — $3/$15 per 1M</option>
            <option value="claude-sonnet-4-5">Sonnet 4.5 — $3/$15 per 1M</option>
            <option value="claude-sonnet-4-0">Sonnet 4 — $3/$15 per 1M</option>
            <option value="claude-opus-4-0">Opus 4 — $3/$15 per 1M</option>
            <option value="claude-3-haiku-20240307">Haiku 3 — $0.25/$1.25 per 1M</option>
          </optgroup>
        </select>

        {/* Filter toggle */}
        <div style={{ display: 'flex', borderRadius: 6, overflow: 'hidden', border: '1px solid #475569', marginLeft: 8 }}>
          <button
            onClick={() => setFilterMode('role')}
            style={{
              padding: '3px 10px', border: 'none', fontSize: 12, fontWeight: 600, cursor: 'pointer',
              background: filterMode === 'role' ? '#3b82f6' : 'transparent',
              color: filterMode === 'role' ? '#fff' : '#94a3b8',
            }}
          >
            This Role
          </button>
          <button
            onClick={() => setFilterMode('all')}
            style={{
              padding: '3px 10px', border: 'none', fontSize: 12, fontWeight: 600, cursor: 'pointer',
              background: filterMode === 'all' ? '#3b82f6' : 'transparent',
              color: filterMode === 'all' ? '#fff' : '#94a3b8',
            }}
          >
            All Roles
          </button>
        </div>

        {/* Context window usage */}
        {contextTokens > 0 && (
          <div
            title={`Context: ${formatTokenCount(contextTokens)} / ${formatTokenCount(CONTEXT_WINDOW)} (${contextPct.toFixed(1)}%)\nSession total: ${formatTokenCount(sessionTokenTotal)} tokens`}
            style={{
              display: 'flex', alignItems: 'center', gap: 6,
              padding: '3px 10px', borderRadius: 6,
              background: '#1e293b', border: '1px solid #334155',
            }}
          >
            <div style={{
              width: 48, height: 6, borderRadius: 3,
              background: '#334155', overflow: 'hidden', position: 'relative',
            }}>
              <div style={{
                width: `${contextPct}%`, height: '100%', borderRadius: 3,
                background: contextPct > 80 ? '#ef4444' : contextPct > 50 ? '#f59e0b' : '#3b82f6',
                transition: 'width 0.3s, background 0.3s',
              }} />
            </div>
            <span style={{ fontSize: 10, fontWeight: 600, color: contextPct > 80 ? '#ef4444' : '#64748b', whiteSpace: 'nowrap' }}>
              {formatTokenCount(contextTokens)}/{formatTokenCount(CONTEXT_WINDOW)}
            </span>
          </div>
        )}
        {sessionTokenTotal > 0 && (
          <span style={{
            padding: '2px 8px', borderRadius: 6, fontSize: 11, fontWeight: 600,
            background: '#1e293b', color: '#64748b',
            border: '1px solid #334155',
          }}>
            {formatTokenCount(sessionTokenTotal)} tok
          </span>
        )}

        <div style={{ flex: 1 }} />
        {currentRoleKey && agent && (
          <button
            onClick={handleReflect}
            disabled={reflecting || loading}
            style={{
              padding: '4px 12px',
              borderRadius: 6,
              border: '1px solid #a78bfa',
              background: reflecting ? '#1e1b4b' : 'transparent',
              color: '#a78bfa',
              cursor: reflecting ? 'default' : 'pointer',
              fontSize: 13,
              fontWeight: 600,
              opacity: reflecting ? 0.6 : 1,
            }}
          >
            {reflecting ? 'Reflecting...' : 'Self-Reflect'}
          </button>
        )}
        {agent?.status === 'running' && (
          <button onClick={handleStop} style={{ padding: '4px 12px', borderRadius: 6, border: '1px solid #f87171', background: 'transparent', color: '#f87171', cursor: 'pointer', fontSize: 13 }}>
            Stop
          </button>
        )}
      </div>

      {/* Error Banner */}
      {errorBanner && (
        <div style={{
          padding: '8px 16px', background: '#7f1d1d', color: '#fca5a5',
          display: 'flex', alignItems: 'center', gap: 8, fontSize: 13,
          borderBottom: '1px solid #991b1b',
        }}>
          <span style={{ fontWeight: 600 }}>Error:</span>
          <span style={{ flex: 1 }}>{errorBanner}</span>
          <button
            onClick={() => setErrorBanner(null)}
            style={{ background: 'none', border: 'none', color: '#fca5a5', cursor: 'pointer', fontSize: 16, padding: '0 4px' }}
          >
            ×
          </button>
        </div>
      )}

      {/* Messages */}
      <div style={{ flex: 1, overflow: 'auto', padding: '16px 24px' }}>
        {(filterMode === 'all' ? messages : filteredMessages).map((msg) => {
          const otherRole = isOtherRole(msg);
          const roleContext = msg.role_context;
          const roleContextLabel = roleContext ? getRoleLabel(roleContext) : null;

          return (
            <div
              key={msg.id}
              style={{
                marginBottom: 16,
                display: 'flex',
                flexDirection: 'column',
                alignItems: msg.role === 'user' ? 'flex-end' : 'flex-start',
                opacity: otherRole ? 0.4 : 1,
                transition: 'opacity 0.15s',
              }}
            >
              {msg.role === 'assistant' && roleContextLabel && filterMode === 'all' && (
                <span style={{
                  fontSize: 11, fontWeight: 600, marginBottom: 4,
                  padding: '1px 6px', borderRadius: 4,
                  background: otherRole ? '#1e293b' : '#1e40af33',
                  color: otherRole ? '#64748b' : '#93c5fd',
                  border: `1px solid ${otherRole ? '#334155' : '#1e40af55'}`,
                }}>
                  {roleContextLabel}
                </span>
              )}
              <div className="msg-row" style={{ display: 'flex', alignItems: 'flex-start', gap: 4, flexDirection: msg.role === 'user' ? 'row-reverse' : 'row', width: '100%' }}>
                <div style={{
                  maxWidth: '80%',
                  padding: '10px 16px',
                  borderRadius: 12,
                  background: msg.role === 'user' ? '#1e40af' : '#1e293b',
                  border: msg.role === 'user' ? 'none' : '1px solid #334155',
                  whiteSpace: 'pre-wrap',
                  overflowWrap: 'break-word',
                  fontSize: 14,
                  lineHeight: 1.5,
                }}>
                  {msg.role === 'assistant' && msg.thinking_text && (
                    <div style={{ marginBottom: 8 }}>
                      <button
                        onClick={() => toggleThinking(msg.id)}
                        style={{
                          background: 'none', border: 'none', color: '#94a3b8', cursor: 'pointer',
                          fontSize: 12, padding: '2px 0', display: 'flex', alignItems: 'center', gap: 4,
                        }}
                      >
                        <span style={{ transform: expandedThinking.has(msg.id) ? 'rotate(90deg)' : 'rotate(0)', transition: 'transform 0.15s', display: 'inline-block' }}>&#9654;</span>
                        Thinking...
                      </button>
                      {expandedThinking.has(msg.id) && (
                        <div style={{
                          marginTop: 4, padding: '8px 12px', borderRadius: 8,
                          background: '#334155', color: '#94a3b8', fontSize: 12,
                          lineHeight: 1.5, whiteSpace: 'pre-wrap', maxHeight: 300, overflow: 'auto',
                        }}>
                          {msg.thinking_text}
                        </div>
                      )}
                    </div>
                  )}
                  <ReactMarkdown>{msg.content}</ReactMarkdown>
                </div>
                <button
                  className="msg-copy-btn"
                  onClick={() => copyMessage(msg.id, msg.content)}
                  title="Copy message"
                >
                  {copiedId === msg.id ? '\u2713' : '\u29C9'}
                </button>
              </div>
              <div style={{ display: 'flex', gap: 8, marginTop: 4, fontSize: 11, color: '#64748b', alignItems: 'center' }}>
                <span>{new Date(msg.created_at).toLocaleTimeString()}</span>
                {msg.model_used && (() => {
                  const badge = MODEL_BADGES[msg.model_used] || { label: msg.model_used, color: '#64748b', cost: '?' };
                  return (
                    <span title={`${badge.label} • ${badge.cost}/1M tokens`} style={{ padding: '0 6px', borderRadius: 4, background: badge.color, color: '#0f172a', fontWeight: 600 }}>
                      {badge.label}
                    </span>
                  );
                })()}
                {msg.role === 'assistant' && msg.input_tokens != null && (
                  <span style={{ fontSize: 11, color: '#64748b' }}>
                    &#8595;{formatTokenCount(msg.input_tokens)} &#8593;{formatTokenCount(msg.output_tokens || 0)}
                  </span>
                )}
              </div>
            </div>
          );
        })}
        {(loading || agent?.status === 'running') && (
          <div style={{ marginBottom: 8 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: '#64748b', fontSize: 13 }}>
              <span className="spinner" />
              <span style={{ color: thinkingStatus ? '#94a3b8' : '#64748b' }}>
                {thinkingStatus || 'Thinking...'}
              </span>
              {activityLog.length > 1 && (
                <button
                  onClick={() => setActivityExpanded((prev) => !prev)}
                  style={{
                    background: 'none', border: 'none', color: '#475569', cursor: 'pointer',
                    fontSize: 11, padding: '1px 6px', borderRadius: 4,
                    marginLeft: 4,
                  }}
                  onMouseEnter={(e) => { (e.currentTarget as HTMLButtonElement).style.color = '#94a3b8'; }}
                  onMouseLeave={(e) => { (e.currentTarget as HTMLButtonElement).style.color = '#475569'; }}
                >
                  {activityExpanded ? '\u25B4' : '\u25BE'} {activityLog.length} actions
                </button>
              )}
            </div>
            {activityExpanded && activityLog.length > 1 && (
              <div style={{
                marginTop: 4, marginLeft: 20, paddingLeft: 8,
                borderLeft: '2px solid #334155',
              }}>
                {activityLog.slice(0, -1).map((entry, i) => (
                  <div key={i} style={{
                    fontSize: 11, color: '#475569', lineHeight: 1.6,
                    display: 'flex', alignItems: 'center', gap: 6,
                  }}>
                    <span style={{ color: '#334155' }}>{'\u2022'}</span>
                    {entry}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
        {(streamingText || streamingThinking) && (
          <div style={{
            marginBottom: 16, display: 'flex', flexDirection: 'column', alignItems: 'flex-start',
          }}>
            <div style={{
              maxWidth: '80%', padding: '10px 16px', borderRadius: 12,
              background: '#1e293b', border: '1px solid #334155',
              whiteSpace: 'pre-wrap', wordBreak: 'break-word', fontSize: 14, lineHeight: 1.5,
            }}>
              {streamingThinking && (
                <div style={{
                  marginBottom: streamingText ? 8 : 0, padding: '8px 12px', borderRadius: 8,
                  background: '#334155', color: '#94a3b8', fontSize: 12,
                  lineHeight: 1.5, whiteSpace: 'pre-wrap', maxHeight: 200, overflow: 'auto',
                }}>
                  {streamingThinking}
                </div>
              )}
              {streamingText && <ReactMarkdown>{streamingText}</ReactMarkdown>}
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div style={{ padding: '12px 24px', borderTop: '1px solid #334155', flexShrink: 0 }}>
        {/* Quick-action buttons */}
        {quickActions.length > 0 && !loading && (
          <div style={{
            display: 'flex', flexWrap: 'wrap', gap: 8, marginBottom: 10,
          }}>
            {quickActions.map((action, idx) => (
              <button
                key={idx}
                onClick={() => handleQuickAction(action.message)}
                style={{
                  padding: '6px 18px',
                  borderRadius: 2,
                  border: `1px solid ${action.color}44`,
                  background: `${action.color}15`,
                  color: action.color,
                  cursor: 'pointer',
                  fontSize: 13,
                  fontWeight: 600,
                  display: 'flex',
                  alignItems: 'center',
                  gap: 6,
                  transition: 'all 0.15s',
                  transform: 'skewX(-12deg)',
                }}
                onMouseEnter={(e) => {
                  (e.currentTarget as HTMLButtonElement).style.background = `${action.color}30`;
                  (e.currentTarget as HTMLButtonElement).style.borderColor = action.color;
                }}
                onMouseLeave={(e) => {
                  (e.currentTarget as HTMLButtonElement).style.background = `${action.color}15`;
                  (e.currentTarget as HTMLButtonElement).style.borderColor = `${action.color}44`;
                }}
              >
                <span style={{ transform: 'skewX(12deg)', display: 'inline-block' }}>{action.icon}</span>
                <span style={{ transform: 'skewX(12deg)', display: 'inline-block' }}>{action.label}</span>
              </button>
            ))}
          </div>
        )}
        {/* Attached images preview */}
        {attachedImages.length > 0 && (
          <div style={{
            display: 'flex', flexWrap: 'wrap', gap: 8, marginBottom: 12,
            padding: 8, background: '#1e293b', borderRadius: 8, border: '1px solid #334155',
          }}>
            {attachedImages.map((img, idx) => (
              <div
                key={idx}
                style={{
                  position: 'relative',
                  width: 72, height: 72,
                  borderRadius: 6, overflow: 'hidden',
                  border: '2px solid #3b82f6',
                }}
              >
                <img
                  src={img.previewUrl}
                  alt={img.name}
                  style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                />
                <button
                  onClick={() => removeAttachedImage(idx)}
                  title="Remove image"
                  style={{
                    position: 'absolute', top: 2, right: 2,
                    width: 20, height: 20, borderRadius: '50%',
                    border: 'none', background: 'rgba(0,0,0,0.7)',
                    color: '#fff', fontSize: 14, lineHeight: 1,
                    cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center',
                  }}
                >
                  ×
                </button>
                <div style={{
                  position: 'absolute', bottom: 0, left: 0, right: 0,
                  background: 'rgba(0,0,0,0.7)', padding: '2px 4px',
                  fontSize: 9, color: '#94a3b8', overflow: 'hidden',
                  textOverflow: 'ellipsis', whiteSpace: 'nowrap',
                }}>
                  {img.name}
                </div>
              </div>
            ))}
          </div>
        )}
        {uploading && (
          <div style={{
            display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8,
            color: '#3b82f6', fontSize: 13,
          }}>
            <span className="spinner" />
            Uploading image...
          </div>
        )}
        <div style={{ display: 'flex', gap: 12 }}>
        <textarea
          ref={inputRef}
          value={input}
          onChange={(e) => {
            updateInput(e.target.value);
            e.target.style.height = 'auto';
            e.target.style.height = Math.min(e.target.scrollHeight, 200) + 'px';
          }}
          onKeyDown={handleKeyDown}
          placeholder="Type a message... (Enter to send, Shift+Enter for newline)"
          rows={1}
          style={{
            flex: 1, padding: '8px 12px', borderRadius: 8, border: '1px solid #475569',
            background: '#0f172a', color: '#e2e8f0', fontSize: 14, resize: 'none',
            fontFamily: 'inherit', overflow: 'auto',
          }}
          disabled={loading}
        />
        <button onClick={handleSend} disabled={loading || (!input.trim() && attachedImages.length === 0)} style={{
          padding: '8px 20px', borderRadius: 8, border: 'none',
          background: loading ? '#475569' : '#3b82f6', color: '#fff',
          fontWeight: 600, cursor: loading ? 'default' : 'pointer', fontSize: 14,
        }}>
          Send
        </button>
        <button
          onClick={() => handleQuickAction('continue')}
          title="Nudge — send 'continue' to the Ender"
          style={{
            padding: '8px 14px', borderRadius: 8,
            border: '1px solid #f59e0b44',
            background: '#f59e0b15',
            color: '#f59e0b',
            fontWeight: 600, cursor: 'pointer',
            fontSize: 14, transition: 'all 0.15s',
          }}
          onMouseEnter={(e) => { (e.currentTarget as HTMLButtonElement).style.background = '#f59e0b30'; (e.currentTarget as HTMLButtonElement).style.borderColor = '#f59e0b'; }}
          onMouseLeave={(e) => { (e.currentTarget as HTMLButtonElement).style.background = '#f59e0b15'; (e.currentTarget as HTMLButtonElement).style.borderColor = '#f59e0b44'; }}
        >
          👋
        </button>
        </div>
      </div>
    </div>
  );
}
