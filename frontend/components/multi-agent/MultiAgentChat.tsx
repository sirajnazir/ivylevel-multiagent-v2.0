/**
 * Multi-Agent Chat Component
 *
 * Comprehensive chat interface for multi-agent orchestration with:
 * - Message history with agent avatars
 * - Intelligence attribution display
 * - Handoff notifications
 * - Typing indicators
 * - Auto-scroll to latest message
 * - Message input with send button
 * - Agent status sidebar
 * - Goal progress tracking
 *
 * File: frontend/components/multi-agent/MultiAgentChat.tsx
 * Version: 1.0
 * Date: January 9, 2025
 */

'use client';

import React, { useEffect, useRef, useState } from 'react';
import { useOrchestration, type ConversationTurn } from '@/lib/orchestration/useOrchestration';
import { AgentAvatar, AgentCard, type AgentId } from '../core/AgentAvatar';
import { IntelligenceAttribution, IntelligenceSummary } from '../core/IntelligenceAttribution';
import { HandoffBanner } from './HandoffDialog';

// ===== Types =====

export interface MultiAgentChatProps {
  studentId?: string;
  initialAgent?: AgentId;
  showAgentSidebar?: boolean;
  showGoalProgress?: boolean;
  onHandoffAccepted?: (fromAgent: AgentId, toAgent: AgentId) => void;
  className?: string;
}

// ===== Message Component =====

interface MessageProps {
  turn: ConversationTurn;
  isLatest: boolean;
}

function Message({ turn, isLatest }: MessageProps) {
  const isUser = turn.role === 'user';
  const isSystem = turn.role === 'system';

  if (isSystem) {
    return (
      <div className="flex justify-center my-4">
        <div className="bg-purple-50 dark:bg-purple-900/20 border border-purple-200 dark:border-purple-800 rounded-full px-4 py-2 text-sm text-purple-700 dark:text-purple-300">
          {turn.content}
        </div>
      </div>
    );
  }

  return (
    <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : 'flex-row'} mb-6`}>
      {/* Avatar */}
      {!isUser && turn.agent && (
        <AgentAvatar
          agentId={turn.agent}
          size="md"
          status={isLatest ? 'active' : 'idle'}
          showStatus={isLatest}
        />
      )}

      {/* Message Content */}
      <div className={`flex-1 max-w-2xl ${isUser ? 'items-end' : 'items-start'} flex flex-col gap-2`}>
        {/* Message Bubble */}
        <div
          className={`
            rounded-2xl px-4 py-3
            ${isUser
              ? 'bg-blue-600 text-white ml-auto'
              : 'bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700'
            }
          `}
        >
          <p className={`text-sm leading-relaxed whitespace-pre-wrap ${isUser ? 'text-white' : 'text-gray-900 dark:text-white'}`}>
            {turn.content}
          </p>
        </div>

        {/* Timestamp */}
        <span className="text-xs text-gray-500 dark:text-gray-400 px-2">
          {new Date(turn.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </span>

        {/* Intelligence Attribution */}
        {!isUser && turn.intelligence_used && turn.intelligence_used.length > 0 && (
          <div className="px-2">
            <IntelligenceAttribution
              intelligence={turn.intelligence_used}
              compact
              maxDisplay={3}
            />
          </div>
        )}

        {/* Handoff Notification */}
        {!isUser && turn.handoff && (
          <div className="w-full">
            <div className="bg-gradient-to-r from-blue-50 to-purple-50 dark:from-blue-900/20 dark:to-purple-900/20 border border-blue-200 dark:border-blue-800 rounded-lg p-3">
              <div className="flex items-center gap-2 text-sm">
                <svg className="w-5 h-5 text-blue-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
                </svg>
                <span className="font-medium text-blue-900 dark:text-blue-200">
                  Ready to hand off to {turn.handoff.to_agent}
                </span>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

// ===== Typing Indicator =====

function TypingIndicator({ agentId }: { agentId: AgentId }) {
  return (
    <div className="flex gap-3 mb-6">
      <AgentAvatar
        agentId={agentId}
        size="md"
        status="thinking"
        animated
      />
      <div className="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-2xl px-4 py-3">
        <div className="flex gap-1">
          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
        </div>
      </div>
    </div>
  );
}

// ===== Agent Sidebar =====

interface AgentSidebarProps {
  currentAgent: AgentId;
  onAgentClick?: (agent: AgentId) => void;
}

function AgentSidebar({ currentAgent, onAgentClick }: AgentSidebarProps) {
  const agents: AgentId[] = ['assessment', 'gameplan', 'execution', 'awards', 'extracurriculars', 'programs', 'scholarships'];

  return (
    <div className="w-80 border-l border-gray-200 dark:border-gray-700 p-4 space-y-3 overflow-y-auto">
      <h3 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-4">
        Available Agents
      </h3>
      {agents.map((agent) => (
        <AgentCard
          key={agent}
          agentId={agent}
          status={currentAgent === agent ? 'active' : 'idle'}
          active={currentAgent === agent}
          onClick={() => onAgentClick?.(agent)}
        />
      ))}
    </div>
  );
}

// ===== Main Component =====

export function MultiAgentChat({
  studentId,
  initialAgent = 'assessment',
  showAgentSidebar = true,
  showGoalProgress = false,
  onHandoffAccepted,
  className = '',
}: MultiAgentChatProps) {
  const {
    currentAgent,
    conversation,
    isLoading,
    error,
    pendingHandoff,
    sendMessage,
    acceptHandoff,
    declineHandoff,
    switchAgent,
  } = useOrchestration(studentId);

  const [message, setMessage] = useState('');
  const [showHandoffBanner, setShowHandoffBanner] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Auto-scroll to latest message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [conversation]);

  // Show handoff banner when handoff is pending
  useEffect(() => {
    setShowHandoffBanner(!!pendingHandoff);
  }, [pendingHandoff]);

  // Focus input on mount
  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  // Handle send message
  const handleSend = async () => {
    if (!message.trim() || isLoading) return;

    const userMessage = message;
    setMessage('');

    await sendMessage(userMessage);
  };

  // Handle key press
  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // Handle handoff acceptance
  const handleAcceptHandoff = async () => {
    if (!pendingHandoff) return;

    const fromAgent = currentAgent;
    const success = await acceptHandoff(pendingHandoff);

    if (success) {
      setShowHandoffBanner(false);
      onHandoffAccepted?.(fromAgent, pendingHandoff.to_agent);
    }
  };

  // Handle handoff decline
  const handleDeclineHandoff = async () => {
    if (!pendingHandoff) return;

    await declineHandoff(pendingHandoff);
    setShowHandoffBanner(false);
  };

  return (
    <div className={`flex h-full bg-gray-50 dark:bg-gray-900 ${className}`}>
      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 p-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <AgentAvatar
                agentId={currentAgent}
                size="lg"
                status="active"
                showName
                animated={isLoading}
              />
            </div>

            {error && (
              <div className="text-sm text-red-600 dark:text-red-400">
                {error}
              </div>
            )}
          </div>
        </div>

        {/* Handoff Banner */}
        {showHandoffBanner && pendingHandoff && (
          <div className="p-4">
            <HandoffBanner
              fromAgent={currentAgent}
              toAgent={pendingHandoff.to_agent}
              reason={pendingHandoff.reason}
              onAccept={handleAcceptHandoff}
              onDecline={handleDeclineHandoff}
              isLoading={isLoading}
            />
          </div>
        )}

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {conversation.length === 0 && (
            <div className="flex flex-col items-center justify-center h-full text-center">
              <AgentAvatar
                agentId={currentAgent}
                size="xl"
                status="idle"
                showName
              />
              <p className="mt-4 text-gray-600 dark:text-gray-400 max-w-md">
                Welcome! I'm your {currentAgent} agent. How can I help you today?
              </p>
            </div>
          )}

          {conversation.map((turn, index) => (
            <Message
              key={index}
              turn={turn}
              isLatest={index === conversation.length - 1}
            />
          ))}

          {isLoading && <TypingIndicator agentId={currentAgent} />}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="bg-white dark:bg-gray-800 border-t border-gray-200 dark:border-gray-700 p-4">
          <div className="flex gap-3">
            <input
              ref={inputRef}
              type="text"
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder={`Message ${currentAgent} agent...`}
              disabled={isLoading}
              className="flex-1 px-4 py-3 bg-gray-50 dark:bg-gray-900 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 dark:focus:ring-blue-400 disabled:opacity-50 text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400"
            />
            <button
              onClick={handleSend}
              disabled={isLoading || !message.trim()}
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium flex items-center gap-2"
            >
              <span>Send</span>
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
              </svg>
            </button>
          </div>

          {/* Hints */}
          <div className="mt-2 text-xs text-gray-500 dark:text-gray-400">
            Press <kbd className="px-1.5 py-0.5 bg-gray-200 dark:bg-gray-700 rounded">Enter</kbd> to send,{' '}
            <kbd className="px-1.5 py-0.5 bg-gray-200 dark:bg-gray-700 rounded">Shift+Enter</kbd> for new line
          </div>
        </div>
      </div>

      {/* Agent Sidebar */}
      {showAgentSidebar && (
        <AgentSidebar
          currentAgent={currentAgent}
          onAgentClick={switchAgent}
        />
      )}
    </div>
  );
}

// ===== Compact Chat Component =====

export interface CompactChatProps {
  studentId?: string;
  maxHeight?: number;
  className?: string;
}

export function CompactChat({ studentId, maxHeight = 500, className = '' }: CompactChatProps) {
  const {
    currentAgent,
    conversation,
    isLoading,
    sendMessage,
  } = useOrchestration(studentId);

  const [message, setMessage] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [conversation]);

  const handleSend = async () => {
    if (!message.trim() || isLoading) return;
    const userMessage = message;
    setMessage('');
    await sendMessage(userMessage);
  };

  return (
    <div className={`bg-white dark:bg-gray-800 rounded-lg shadow-lg border border-gray-200 dark:border-gray-700 overflow-hidden ${className}`}>
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-purple-600 p-3">
        <div className="flex items-center gap-2">
          <AgentAvatar agentId={currentAgent} size="sm" status="active" />
          <span className="text-white font-medium text-sm">Chat with {currentAgent}</span>
        </div>
      </div>

      {/* Messages */}
      <div
        className="overflow-y-auto p-3 space-y-3"
        style={{ maxHeight }}
      >
        {conversation.map((turn, index) => (
          <div
            key={index}
            className={`flex gap-2 ${turn.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`
                max-w-[80%] rounded-lg px-3 py-2 text-sm
                ${turn.role === 'user'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-white'
                }
              `}
            >
              {turn.content}
            </div>
          </div>
        ))}
        {isLoading && <TypingIndicator agentId={currentAgent} />}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="border-t border-gray-200 dark:border-gray-700 p-3">
        <div className="flex gap-2">
          <input
            type="text"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSend()}
            placeholder="Type a message..."
            disabled={isLoading}
            className="flex-1 px-3 py-2 bg-gray-50 dark:bg-gray-900 border border-gray-300 dark:border-gray-600 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50 text-gray-900 dark:text-white"
          />
          <button
            onClick={handleSend}
            disabled={isLoading || !message.trim()}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 text-sm font-medium"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}

// ===== Example Usage =====

/*
// Full chat
<MultiAgentChat
  studentId="new-huda"
  initialAgent="assessment"
  showAgentSidebar={true}
  showGoalProgress={true}
  onHandoffAccepted={(from, to) => {
    console.log(`Handoff: ${from} → ${to}`);
  }}
/>

// Compact chat
<CompactChat
  studentId="new-huda"
  maxHeight={400}
/>
*/
