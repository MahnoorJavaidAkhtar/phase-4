// Floating AI Chatbot Widget Component
'use client';

import { useState, useEffect } from 'react';
import ChatInterface from './ChatInterface';
import { isAuthenticated } from '@/lib/auth';

/**
 * Generate or retrieve session ID for unauthenticated users
 */
function getOrCreateSessionId(): string {
  if (typeof window === 'undefined') return '';

  let sessionId = sessionStorage.getItem('chat_session_id');
  if (!sessionId) {
    sessionId = `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    sessionStorage.setItem('chat_session_id', sessionId);
  }
  return sessionId;
}

export default function FloatingChatbot() {
  const [isOpen, setIsOpen] = useState(false);
  const [authState, setAuthState] = useState<{
    isAuth: boolean;
    userId?: string;
    authToken?: string;
    sessionId?: string;
  }>({
    isAuth: false,
    sessionId: '',
  });

  useEffect(() => {
    // Check authentication status
    const checkAuth = () => {
      const authenticated = isAuthenticated();

      if (authenticated) {
        const token = localStorage.getItem('access_token');
        const userId = localStorage.getItem('user_id') || 'demo-user';

        setAuthState({
          isAuth: true,
          userId,
          authToken: token || '',
        });
      } else {
        const sessionId = getOrCreateSessionId();
        setAuthState({
          isAuth: false,
          sessionId,
        });
      }
    };

    checkAuth();

    // Re-check auth when window gains focus (in case user logged in/out in another tab)
    window.addEventListener('focus', checkAuth);
    return () => window.removeEventListener('focus', checkAuth);
  }, []);

  return (
    <>
      {/* Floating Robot Icon */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className={`fixed bottom-6 right-6 z-50 transition-all duration-300 ${
          isOpen ? 'scale-0 opacity-0' : 'scale-100 opacity-100'
        }`}
        aria-label="Open AI Assistant"
      >
        <div className="relative group">
          {/* Glow effect */}
          <div className="absolute inset-0 bg-gradient-to-r from-purple-600 to-purple-400 rounded-full blur-xl opacity-60 group-hover:opacity-100 transition-opacity animate-pulse"></div>

          {/* Robot Icon */}
          <div className="relative w-16 h-16 bg-gradient-to-br from-purple-600 to-purple-500 rounded-full flex items-center justify-center shadow-2xl shadow-purple-500/50 border-2 border-purple-400/50 group-hover:scale-110 transition-transform">
            <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
            </svg>

            {/* Notification dot */}
            <div className="absolute -top-1 -right-1 w-4 h-4 bg-green-400 rounded-full border-2 border-black animate-pulse"></div>
          </div>
        </div>
      </button>

      {/* Slide-in Chatbot Panel */}
      <div
        className={`fixed top-0 right-0 h-full w-full md:w-[480px] bg-black/95 backdrop-blur-xl border-l border-purple-500/30 shadow-2xl shadow-purple-900/50 z-50 transition-transform duration-300 ease-in-out ${
          isOpen ? 'translate-x-0' : 'translate-x-full'
        }`}
      >
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-purple-500/30 bg-gradient-to-r from-purple-900/30 to-transparent">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 bg-gradient-to-br from-purple-600 to-purple-500 rounded-full flex items-center justify-center shadow-lg shadow-purple-500/50">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
              </svg>
            </div>
            <div>
              <h2 className="text-lg font-bold text-white">AI Assistant</h2>
              <p className="text-xs text-purple-300">
                {authState.isAuth ? 'Manage todos with natural language' : 'Chat without signing in'}
              </p>
            </div>
          </div>

          <button
            onClick={() => setIsOpen(false)}
            className="p-2 text-gray-400 hover:text-white hover:bg-purple-900/30 rounded-lg transition-all border border-transparent hover:border-purple-500/30"
            aria-label="Close AI Assistant"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {/* Chatbot Content */}
        <div className="h-[calc(100%-73px)]">
          {isOpen && (
            <ChatInterface
              userId={authState.userId}
              authToken={authState.authToken}
              sessionId={authState.sessionId}
            />
          )}
        </div>
      </div>

      {/* Backdrop overlay for mobile */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/60 backdrop-blur-sm z-40 md:hidden"
          onClick={() => setIsOpen(false)}
        />
      )}
    </>
  );
}
