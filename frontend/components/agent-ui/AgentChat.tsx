'use client';

/**
 * AgentChat Component
 *
 * Chat interface for agent conversations.
 * Part of Layer 2: Agent UI Components
 *
 * Features:
 * - Message history display
 * - User and agent messages
 * - Typing indicator
 * - Input with send button
 * - Auto-scroll to latest message
 * - Agent avatar with states
 */

import React, { useState, useRef, useEffect } from 'react';
import { Button, Input, Avatar, Badge, Loading } from '../primitives';
import { AgentType } from '../primitives/Badge';
import { CitationDisplay } from '../assessment/CitationDisplay';
import { ResponseSuggestions, ResponseSuggestion } from '../assessment/ResponseSuggestions';

export interface ChatMessage {
  id: string;
  role: 'user' | 'agent';
  content: string;
  timestamp: Date;
  agentType?: AgentType;
  citations?: any; // v1.5: Intelligence citations from backend
  suggestions?: ResponseSuggestion[]; // v3.3.0: Smart response suggestions
}

export interface AgentChatProps {
  agentType: AgentType;
  agentName: string;
  messages: ChatMessage[];
  onSendMessage: (message: string) => void | Promise<void>;
  isTyping?: boolean;
  placeholder?: string;
  disabled?: boolean;
  className?: string;
}

export const AgentChat: React.FC<AgentChatProps> = ({
  agentType,
  agentName,
  messages,
  onSendMessage,
  isTyping = false,
  placeholder = 'Type your message...',
  disabled = false,
  className = '',
}) => {
  const [input, setInput] = useState('');
  const [isSending, setIsSending] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const messagesContainerRef = useRef<HTMLDivElement>(null);
  const [currentSuggestions, setCurrentSuggestions] = useState<ResponseSuggestion[]>([]); // v3.3.0: Current suggestions

  /**
   * Auto-scroll to bottom when new messages arrive
   */
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  /**
   * v3.3.0: Update suggestions when new agent message arrives
   */
  useEffect(() => {
    // Get suggestions from the last agent message
    const lastAgentMessage = [...messages].reverse().find(m => m.role === 'agent');
    if (lastAgentMessage?.suggestions && lastAgentMessage.suggestions.length > 0) {
      setCurrentSuggestions(lastAgentMessage.suggestions);
      console.log('[AgentChat v3.3.0] Loaded suggestions:', lastAgentMessage.suggestions);
    } else {
      setCurrentSuggestions([]);
    }
  }, [messages]);

  /**
   * Handle send message
   */
  const handleSend = async () => {
    if (!input.trim() || isSending || disabled) return;

    const message = input.trim();
    setInput('');
    setIsSending(true);

    // v3.3.0: Clear suggestions after sending
    setCurrentSuggestions([]);

    try {
      await onSendMessage(message);
    } catch (error) {
      console.error('Failed to send message:', error);
    } finally {
      setIsSending(false);
    }
  };

  /**
   * v3.3.0: Handle suggestion click
   */
  const handleSuggestionClick = (suggestion: ResponseSuggestion) => {
    console.log('[AgentChat v3.3.0] Suggestion clicked:', suggestion);
    // Populate input field with suggestion text (user can edit before sending)
    setInput(suggestion.text);
    // Don't clear suggestions yet - let user see what they selected
  };

  /**
   * Handle Enter key press
   */
  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  /**
   * Format timestamp
   */
  const formatTime = (date: Date) => {
    return new Date(date).toLocaleTimeString('en-US', {
      hour: 'numeric',
      minute: '2-digit',
    });
  };

  return (
    <div className={`flex flex-col h-full ${className}`}>
      {/* Chat header */}
      <div className="flex items-center gap-3 p-4 border-b border-border-light bg-surface">
        <Avatar
          initials={agentName[0]}
          size="md"
          status={isTyping ? 'busy' : 'online'}
        />
        <div className="flex-1">
          <div className="font-semibold text-gray-900">{agentName}</div>
          <div className="text-xs text-gray-500">
            <Badge agentType={agentType} size="sm">
              {agentType.toUpperCase()}
            </Badge>
          </div>
        </div>
        {isTyping && (
          <div className="text-xs text-gray-500 italic">
            typing...
          </div>
        )}
      </div>

      {/* Messages container */}
      <div
        ref={messagesContainerRef}
        className="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-50"
      >
        {messages.length === 0 && (
          <div className="text-center py-12">
            <div className="text-4xl mb-4">💬</div>
            <p className="text-gray-500">
              Start a conversation with {agentName}
            </p>
          </div>
        )}

        {messages.map((message) => (
          <div
            key={message.id}
            className={`flex gap-3 ${message.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}
          >
            {/* Avatar */}
            {message.role === 'agent' && (
              <Avatar
                initials={agentName[0]}
                size="sm"
                className="flex-shrink-0"
              />
            )}

            {/* Message bubble and citations container */}
            <div className="max-w-[70%] flex flex-col gap-2">
              {/* Message bubble */}
              <div
                className={`
                  rounded-lg px-4 py-2.5 shadow-sm
                  ${message.role === 'user'
                    ? 'bg-ivy-green text-white'
                    : 'bg-white text-gray-900 border border-border-light'
                  }
                `}
              >
                {/* Message content */}
                <div className="text-sm whitespace-pre-wrap break-words">
                  {message.content}
                </div>

                {/* Timestamp */}
                <div
                  className={`
                    text-xs mt-1
                    ${message.role === 'user' ? 'text-ivy-green-100' : 'text-gray-500'}
                  `}
                >
                  {formatTime(message.timestamp)}
                </div>
              </div>

              {/* v1.5: Intelligence citations (agent messages only) */}
              {message.role === 'agent' && message.citations && (
                <CitationDisplay citations={message.citations} />
              )}
            </div>

            {/* User avatar placeholder */}
            {message.role === 'user' && (
              <div className="w-8 h-8 flex-shrink-0" />
            )}
          </div>
        ))}

        {/* Typing indicator */}
        {isTyping && (
          <div className="flex gap-3">
            <Avatar
              initials={agentName[0]}
              size="sm"
              className="flex-shrink-0"
            />
            <div className="bg-white rounded-lg px-4 py-3 shadow-sm border border-border-light">
              <Loading variant="dots" size="sm" />
            </div>
          </div>
        )}

        {/* Scroll anchor */}
        <div ref={messagesEndRef} />
      </div>

      {/* Input area */}
      <div className="p-4 border-t border-border-light bg-white">
        {/* v3.3.0: Smart response suggestions */}
        {currentSuggestions.length > 0 && (
          <ResponseSuggestions
            suggestions={currentSuggestions}
            onSuggestionClick={handleSuggestionClick}
            disabled={disabled || isSending}
          />
        )}

        <div className="flex gap-2">
          <Input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder={placeholder}
            disabled={disabled || isSending}
            className="flex-1"
          />
          <Button
            variant="primary"
            onClick={handleSend}
            loading={isSending}
            disabled={disabled || !input.trim()}
          >
            Send
          </Button>
        </div>
      </div>
    </div>
  );
};

export default AgentChat;
