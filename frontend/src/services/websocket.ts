type StatusCallback = (agentId: string, status: string, roleKey?: string) => void;
type MessageCallback = (agentId: string, roleKey?: string, messageData?: MessagePayload) => void;
type DismissCallback = (agentId: string) => void;
type ModelChangeCallback = (agentId: string, modelId: string) => void;
type MaxTokensChangeCallback = (agentId: string, maxOutputTokens: number) => void;
type ThinkingCallback = (agentId: string, status: string, roleKey?: string) => void;
type ResponseChunkCallback = (roleKey: string, text: string) => void;
type ResponseThinkingCallback = (roleKey: string, thinking: string) => void;
type TicketChangeCallback = (ticketId: string, action: string) => void;
type ConnectionCallback = (connected: boolean) => void;
type ErrorCallback = (agentId: string, roleKey: string, error: string) => void;
type ResponseCompleteCallback = (roleKey: string, agentId: string) => void;

export interface MessagePayload {
  id: number;
  content: string;
  role: string;
  model_used?: string | null;
  role_context?: string | null;
  thinking_text?: string | null;
  input_tokens?: number | null;
  output_tokens?: number | null;
  cache_read_tokens?: number | null;
  cache_creation_tokens?: number | null;
  created_at?: string;
}

class WebSocketClient {
  private ws: WebSocket | null = null;
  private statusCallbacks: StatusCallback[] = [];
  private messageCallbacks: MessageCallback[] = [];
  private dismissCallbacks: DismissCallback[] = [];
  private modelChangeCallbacks: ModelChangeCallback[] = [];
  private maxTokensChangeCallbacks: MaxTokensChangeCallback[] = [];
  private thinkingCallbacks: ThinkingCallback[] = [];
  private responseChunkCallbacks: ResponseChunkCallback[] = [];
  private responseThinkingCallbacks: ResponseThinkingCallback[] = [];
  private ticketChangeCallbacks: TicketChangeCallback[] = [];
  private connectionCallbacks: ConnectionCallback[] = [];
  private errorCallbacks: ErrorCallback[] = [];
  private responseCompleteCallbacks: ResponseCompleteCallback[] = [];
  private reconnectTimer: number | null = null;
  private heartbeatTimer: number | null = null;
  private pongTimeout: number | null = null;
  private url: string;

  constructor() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    this.url = `${protocol}//${window.location.host}/ws/agents`;
  }

  connect() {
    if (this.ws?.readyState === WebSocket.OPEN) return;

    this.ws = new WebSocket(this.url);

    this.ws.onopen = () => {
      this.connectionCallbacks.forEach((cb) => cb(true));
      this.startHeartbeat();
    };

    this.ws.onmessage = (event) => {
      // Handle pong response
      if (event.data === 'pong') {
        if (this.pongTimeout) {
          clearTimeout(this.pongTimeout);
          this.pongTimeout = null;
        }
        return;
      }

      try {
        const data = JSON.parse(event.data);
        if (data.type === 'agent_status') {
          this.statusCallbacks.forEach((cb) => cb(data.agent_id, data.status, data.role_key));
        } else if (data.type === 'new_message' && data.role === 'assistant') {
          this.messageCallbacks.forEach((cb) => cb(data.agent_id, data.role_key, data.message || undefined));
        } else if (data.type === 'agent_dismissed') {
          this.dismissCallbacks.forEach((cb) => cb(data.agent_id));
        } else if (data.type === 'agent_model_change') {
          this.modelChangeCallbacks.forEach((cb) => cb(data.agent_id, data.model_id));
        } else if (data.type === 'agent_max_tokens_change') {
          this.maxTokensChangeCallbacks.forEach((cb) => cb(data.agent_id, data.max_output_tokens));
        } else if (data.type === 'agent_thinking') {
          this.thinkingCallbacks.forEach((cb) => cb(data.agent_id || '', data.status, data.role_key));
        } else if (data.type === 'response_chunk') {
          this.responseChunkCallbacks.forEach((cb) => cb(data.role_key, data.text));
        } else if (data.type === 'response_thinking') {
          this.responseThinkingCallbacks.forEach((cb) => cb(data.role_key, data.thinking));
        } else if (data.type === 'ticket_change') {
          this.ticketChangeCallbacks.forEach((cb) => cb(data.ticket_id, data.action));
        } else if (data.type === 'agent_error') {
          this.errorCallbacks.forEach((cb) => cb(data.agent_id, data.role_key, data.error));
        } else if (data.type === 'response_complete') {
          this.responseCompleteCallbacks.forEach((cb) => cb(data.role_key, data.agent_id));
        }
      } catch {
        // ignore parse errors
      }
    };

    this.ws.onclose = () => {
      this.stopHeartbeat();
      this.connectionCallbacks.forEach((cb) => cb(false));
      this.scheduleReconnect();
    };

    this.ws.onerror = () => {
      this.ws?.close();
    };
  }

  private startHeartbeat() {
    this.stopHeartbeat();
    this.heartbeatTimer = window.setInterval(() => {
      if (this.ws?.readyState === WebSocket.OPEN) {
        this.ws.send('ping');
        // If no pong within 5s, connection is dead — force reconnect
        this.pongTimeout = window.setTimeout(() => {
          console.warn('WebSocket: pong timeout, reconnecting...');
          this.ws?.close();
        }, 5000);
      }
    }, 30000);
  }

  private stopHeartbeat() {
    if (this.heartbeatTimer) {
      clearInterval(this.heartbeatTimer);
      this.heartbeatTimer = null;
    }
    if (this.pongTimeout) {
      clearTimeout(this.pongTimeout);
      this.pongTimeout = null;
    }
  }

  private scheduleReconnect() {
    if (this.reconnectTimer) return;
    this.reconnectTimer = window.setTimeout(() => {
      this.reconnectTimer = null;
      this.connect();
    }, 3000);
  }

  onStatusChange(callback: StatusCallback) {
    this.statusCallbacks.push(callback);
    return () => { this.statusCallbacks = this.statusCallbacks.filter((cb) => cb !== callback); };
  }

  onNewMessage(callback: MessageCallback) {
    this.messageCallbacks.push(callback);
    return () => { this.messageCallbacks = this.messageCallbacks.filter((cb) => cb !== callback); };
  }

  onDismiss(callback: DismissCallback) {
    this.dismissCallbacks.push(callback);
    return () => { this.dismissCallbacks = this.dismissCallbacks.filter((cb) => cb !== callback); };
  }

  onModelChange(callback: ModelChangeCallback) {
    this.modelChangeCallbacks.push(callback);
    return () => { this.modelChangeCallbacks = this.modelChangeCallbacks.filter((cb) => cb !== callback); };
  }

  onMaxTokensChange(callback: MaxTokensChangeCallback) {
    this.maxTokensChangeCallbacks.push(callback);
    return () => { this.maxTokensChangeCallbacks = this.maxTokensChangeCallbacks.filter((cb) => cb !== callback); };
  }

  onThinking(callback: ThinkingCallback) {
    this.thinkingCallbacks.push(callback);
    return () => { this.thinkingCallbacks = this.thinkingCallbacks.filter((cb) => cb !== callback); };
  }

  onResponseChunk(callback: ResponseChunkCallback) {
    this.responseChunkCallbacks.push(callback);
    return () => { this.responseChunkCallbacks = this.responseChunkCallbacks.filter((cb) => cb !== callback); };
  }

  onResponseThinking(callback: ResponseThinkingCallback) {
    this.responseThinkingCallbacks.push(callback);
    return () => { this.responseThinkingCallbacks = this.responseThinkingCallbacks.filter((cb) => cb !== callback); };
  }

  onTicketChange(callback: TicketChangeCallback) {
    this.ticketChangeCallbacks.push(callback);
    return () => { this.ticketChangeCallbacks = this.ticketChangeCallbacks.filter((cb) => cb !== callback); };
  }

  onConnectionChange(callback: ConnectionCallback) {
    this.connectionCallbacks.push(callback);
    return () => { this.connectionCallbacks = this.connectionCallbacks.filter((cb) => cb !== callback); };
  }

  onError(callback: ErrorCallback) {
    this.errorCallbacks.push(callback);
    return () => { this.errorCallbacks = this.errorCallbacks.filter((cb) => cb !== callback); };
  }

  onResponseComplete(callback: ResponseCompleteCallback) {
    this.responseCompleteCallbacks.push(callback);
    return () => { this.responseCompleteCallbacks = this.responseCompleteCallbacks.filter((cb) => cb !== callback); };
  }

  disconnect() {
    this.stopHeartbeat();
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
    this.ws?.close();
    this.ws = null;
  }
}

export const wsClient = new WebSocketClient();
