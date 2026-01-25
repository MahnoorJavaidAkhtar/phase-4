// Chat API client for frontend
import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp?: string;
}

export interface ChatRequest {
  conversation_id?: number;
  message: string;
}

export interface ChatResponse {
  conversation_id: number;
  response: string;
  tool_calls: Array<{
    tool: string;
    parameters: any;
    result?: any;
  }>;
}

export class ChatApiClient {
  private userId: string;
  private authToken: string;

  constructor(userId: string, authToken: string) {
    this.userId = userId;
    this.authToken = authToken;
  }

  async sendMessage(request: ChatRequest): Promise<ChatResponse> {
    try {
      const response = await axios.post<ChatResponse>(
        `${API_URL}/api/${this.userId}/chat`,
        request,
        {
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${this.authToken}`,
          },
        }
      );
      return response.data;
    } catch (error) {
      if (axios.isAxiosError(error)) {
        throw new Error(error.response?.data?.detail || 'Failed to send message');
      }
      throw error;
    }
  }

  /**
   * Send a message to the public chat endpoint (for unauthenticated users)
   * @param sessionId - Session ID for tracking conversation
   * @param message - User message
   * @returns Chat response
   */
  static async sendPublicMessage(sessionId: string, message: string): Promise<ChatResponse> {
    try {
      const response = await axios.post<ChatResponse>(
        `${API_URL}/api/public/chat`,
        { message },
        {
          headers: {
            'Content-Type': 'application/json',
            'X-Session-ID': sessionId,
          },
        }
      );
      return response.data;
    } catch (error) {
      if (axios.isAxiosError(error)) {
        throw new Error(error.response?.data?.detail || 'Failed to send message');
      }
      throw error;
    }
  }
}
