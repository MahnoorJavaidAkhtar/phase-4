// TypeScript types for chat messages
export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp?: string;
}

export interface Conversation {
  id: number;
  created_at: string;
  updated_at: string;
}

export interface ToolCall {
  tool: string;
  parameters: Record<string, any>;
  result?: Record<string, any>;
}

export interface ChatResponse {
  conversation_id: number;
  response: string;
  tool_calls: ToolCall[];
}
