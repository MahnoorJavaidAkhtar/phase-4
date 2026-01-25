// Chat interface component for Todo AI Assistant
'use client';

import { useState } from 'react';
import { ChatApiClient, ChatMessage } from '@/services/chatApi';

interface ChatInterfaceProps {
  userId?: string;
  authToken?: string;
  sessionId?: string;
}

export default function ChatInterface({ userId, authToken, sessionId }: ChatInterfaceProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [conversationId, setConversationId] = useState<number | undefined>();
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Determine if user is authenticated
  const isAuthenticated = !!(userId && authToken);

  const handleSendMessage = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage: ChatMessage = {
      role: 'user',
      content: input,
      timestamp: new Date().toISOString()
    };

    // Add user message to UI
    setMessages(prev => [...prev, userMessage]);
    const messageToSend = input;
    setInput('');
    setIsLoading(true);
    setError(null);

    try {
      let response;

      if (isAuthenticated && userId && authToken) {
        // Authenticated chat
        const chatClient = new ChatApiClient(userId, authToken);
        response = await chatClient.sendMessage({
          conversation_id: conversationId,
          message: messageToSend
        });
      } else if (sessionId) {
        // Public chat
        response = await ChatApiClient.sendPublicMessage(sessionId, messageToSend);
      } else {
        throw new Error('No authentication or session ID provided');
      }

      // Update conversation ID if new
      if (!conversationId) {
        setConversationId(response.conversation_id);
      }

      // Add assistant response to UI
      const assistantMessage: ChatMessage = {
        role: 'assistant',
        content: response.response,
        timestamp: new Date().toISOString()
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to send message');
      console.error('Error sending message:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <div className="flex flex-col h-full">
      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 ? (
          <div className="text-center text-gray-400 mt-8">
            <p className="text-base mb-3">👋 Hi! I'm your AI todo assistant.</p>
            {isAuthenticated ? (
              <>
                <p className="text-sm mb-2">Try saying things like:</p>
                <ul className="text-sm space-y-1.5 text-left max-w-xs mx-auto">
                  <li className="flex items-start space-x-2">
                    <span className="text-purple-400">•</span>
                    <span>"Add a task to buy groceries"</span>
                  </li>
                  <li className="flex items-start space-x-2">
                    <span className="text-purple-400">•</span>
                    <span>"Show me my tasks"</span>
                  </li>
                  <li className="flex items-start space-x-2">
                    <span className="text-purple-400">•</span>
                    <span>"Mark task 1 as complete"</span>
                  </li>
                </ul>
              </>
            ) : (
              <>
                <p className="text-sm mb-2">I can help you with:</p>
                <ul className="text-sm space-y-1.5 text-left max-w-xs mx-auto">
                  <li className="flex items-start space-x-2">
                    <span className="text-purple-400">•</span>
                    <span>Questions about the app</span>
                  </li>
                  <li className="flex items-start space-x-2">
                    <span className="text-purple-400">•</span>
                    <span>Help with sign-in issues</span>
                  </li>
                  <li className="flex items-start space-x-2">
                    <span className="text-purple-400">•</span>
                    <span>General assistance</span>
                  </li>
                </ul>
                <p className="text-xs mt-3 text-purple-300">
                  Sign in to manage your todos!
                </p>
              </>
            )}
          </div>
        ) : (
          messages.map((message, index) => (
            <div
              key={index}
              className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-[85%] rounded-2xl px-4 py-3 ${
                  message.role === 'user'
                    ? 'bg-gradient-to-br from-purple-600 to-purple-500 text-white shadow-lg shadow-purple-500/30'
                    : 'bg-gray-900 text-gray-100 border border-purple-500/20'
                }`}
              >
                <p className="whitespace-pre-wrap text-sm leading-relaxed">{message.content}</p>
                {message.timestamp && (
                  <p className="text-xs mt-1.5 opacity-60">
                    {new Date(message.timestamp).toLocaleTimeString()}
                  </p>
                )}
              </div>
            </div>
          ))
        )}
        {isLoading && (
          <div className="flex justify-start">
            <div className="bg-gray-900 border border-purple-500/20 rounded-2xl px-4 py-3">
              <div className="flex space-x-2">
                <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Error Message */}
      {error && (
        <div className="mx-4 mb-3 p-3 bg-red-950/50 border border-red-500/50 text-red-300 rounded-lg text-sm">
          {error}
        </div>
      )}

      {/* Input Area */}
      <div className="p-4 border-t border-purple-500/20 bg-gradient-to-t from-black/50 to-transparent">
        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Type your message..."
            disabled={isLoading}
            className="flex-1 px-4 py-3 bg-gray-900 border border-purple-500/30 rounded-xl focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent disabled:opacity-50 text-white placeholder-gray-500 text-sm"
          />
          <button
            onClick={handleSendMessage}
            disabled={!input.trim() || isLoading}
            className="px-5 py-3 bg-gradient-to-r from-purple-600 to-purple-500 text-white rounded-xl hover:from-purple-500 hover:to-purple-400 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg shadow-purple-500/30 hover:shadow-purple-500/50 font-medium text-sm"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
