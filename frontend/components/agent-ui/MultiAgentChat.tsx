'use client';

/**
 * MultiAgentChat Component
 *
 * Multi-agent conversation interface with agent switching and collaboration.
 * Part of Layer 3: Orchestration Components
 *
 * Features:
 * - Multi-agent conversations
 * - Agent switching visualization
 * - Collaborative responses
 * - Agent reasoning display
 * - Message threading
 * - Typing indicators per agent
 */

import React, { useState, useRef, useEffect } from 'react';
import { Card, CardHeader, CardBody, Badge, Button, Input, Avatar } from '../primitives';

export type AgentType = 'assessment' | 'gameplan' | 'execution' | 'awards' | 'ecs' | 'programs';

export interface MultiAgentMessage {
  id: string;
  role: 'user' | 'agent';
  agentType?: AgentType;
  content: string;
  timestamp: string;
  reasoning?: string;
  handoffTo?: AgentType;
  collaborative?: boolean;
  contributingAgents?: AgentType[];
}

export interface AgentTypingState {
  agentType: AgentType;
  status: 'thinking' | 'typing' | 'consulting';
}

export interface MultiAgentChatProps {
  messages?: MultiAgentMessage[];
  activeAgents?: AgentType[];
  typingStates?: AgentTypingState[];
  onSendMessage?: (content: string) => void;
  onSwitchAgent?: (agentType: AgentType) => void;
  onRequestHandoff?: (toAgent: AgentType) => void;
  showReasoning?: boolean;
  className?: string;
}

const AGENT_CONFIG: Record<
  AgentType,
  { name: string; shortName: string; color: string; description: string }
> = {
  assessment: {
    name: 'Assessment Agent',
    shortName: 'AS',
    color: '#4F46E5',
    description: 'Profile analysis & gap identification',
  },
  gameplan: {
    name: 'GamePlan Agent',
    shortName: 'GP',
    color: '#059669',
    description: 'Strategic planning & roadmapping',
  },
  execution: {
    name: 'Execution Agent',
    shortName: 'EX',
    color: '#8B5CF6',
    description: '168-hour scheduling & task management',
  },
  awards: {
    name: 'Awards Specialist',
    shortName: 'AW',
    color: '#F59E0B',
    description: 'Award opportunities & applications',
  },
  ecs: {
    name: 'ECs Specialist',
    shortName: 'EC',
    color: '#EC4899',
    description: 'Extracurricular optimization',
  },
  programs: {
    name: 'Programs Specialist',
    shortName: 'PR',
    color: '#06B6D4',
    description: 'Summer programs & opportunities',
  },
};

export const MultiAgentChat: React.FC<MultiAgentChatProps> = ({
  messages = [],
  activeAgents = [],
  typingStates = [],
  onSendMessage,
  onSwitchAgent,
  onRequestHandoff,
  showReasoning = false,
  className = '',
}) => {
  const [input, setInput] = useState('');
  const [expandedReasoning, setExpandedReasoning] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, typingStates]);

  const handleSend = () => {
    if (input.trim()) {
      onSendMessage?.(input.trim());
      setInput('');
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' });
  };

  const getTypingLabel = (status: AgentTypingState['status']) => {
    switch (status) {
      case 'thinking':
        return 'Analyzing...';
      case 'typing':
        return 'Typing...';
      case 'consulting':
        return 'Consulting with team...';
    }
  };

  return (
    <div className={`flex flex-col h-full ${className}`}>
      {/* Header with Active Agents */}
      <Card variant="flat" className="mb-4">
        <CardBody className="p-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="text-sm font-medium text-gray-700">Active Agents:</span>
              {activeAgents.length === 0 ? (
                <Badge variant="default" size="sm">
                  None
                </Badge>
              ) : (
                activeAgents.map((agentType) => (
                  <button
                    key={agentType}
                    onClick={() => onSwitchAgent?.(agentType)}
                    className="flex items-center gap-1.5 px-2 py-1 rounded-lg hover:bg-gray-100 transition-colors"
                  >
                    <div
                      className="w-6 h-6 rounded-full flex items-center justify-center text-white text-xs font-bold"
                      style={{ backgroundColor: AGENT_CONFIG[agentType].color }}
                    >
                      {AGENT_CONFIG[agentType].shortName}
                    </div>
                    <span className="text-xs font-medium text-gray-700">
                      {AGENT_CONFIG[agentType].name}
                    </span>
                  </button>
                ))
              )}
            </div>
            <div className="text-xs text-gray-500">{messages.length} messages</div>
          </div>
        </CardBody>
      </Card>

      {/* Messages Area */}
      <Card variant="default" className="flex-1 flex flex-col overflow-hidden">
        <CardBody className="flex-1 overflow-y-auto p-4">
          <div className="space-y-4">
            {messages.map((message) => {
              const isUser = message.role === 'user';
              const agentConfig = message.agentType ? AGENT_CONFIG[message.agentType] : null;

              return (
                <div key={message.id} className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
                  <div className={`max-w-[80%] ${isUser ? 'order-2' : 'order-1'}`}>
                    {/* Agent Header (for agent messages) */}
                    {!isUser && agentConfig && (
                      <div className="flex items-center gap-2 mb-1">
                        <div
                          className="w-8 h-8 rounded-full flex items-center justify-center text-white text-xs font-bold"
                          style={{ backgroundColor: agentConfig.color }}
                        >
                          {agentConfig.shortName}
                        </div>
                        <div>
                          <div className="text-xs font-medium text-gray-900">{agentConfig.name}</div>
                          {message.collaborative && message.contributingAgents && (
                            <div className="text-[10px] text-gray-500">
                              + {message.contributingAgents.length} other agents
                            </div>
                          )}
                        </div>
                      </div>
                    )}

                    {/* Message Bubble */}
                    <div
                      className={`
                        px-4 py-3 rounded-2xl
                        ${
                          isUser
                            ? 'bg-ivy-green text-white'
                            : 'bg-gray-100 text-gray-900 border border-gray-200'
                        }
                      `}
                    >
                      <p className="text-sm whitespace-pre-wrap">{message.content}</p>

                      {/* Collaborative Badge */}
                      {message.collaborative && (
                        <div className="mt-2 flex items-center gap-1">
                          <Badge variant="info" size="sm">
                            Collaborative Response
                          </Badge>
                          {message.contributingAgents?.map((agent) => (
                            <div
                              key={agent}
                              className="w-5 h-5 rounded-full flex items-center justify-center text-white text-[10px] font-bold"
                              style={{ backgroundColor: AGENT_CONFIG[agent].color }}
                              title={AGENT_CONFIG[agent].name}
                            >
                              {AGENT_CONFIG[agent].shortName}
                            </div>
                          ))}
                        </div>
                      )}

                      {/* Handoff Indicator */}
                      {message.handoffTo && (
                        <div className="mt-2 flex items-center gap-2 text-xs">
                          <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path
                              strokeLinecap="round"
                              strokeLinejoin="round"
                              strokeWidth={2}
                              d="M13 7l5 5m0 0l-5 5m5-5H6"
                            />
                          </svg>
                          <span className={isUser ? 'text-white/80' : 'text-gray-600'}>
                            Handing off to {AGENT_CONFIG[message.handoffTo].name}
                          </span>
                        </div>
                      )}
                    </div>

                    {/* Reasoning (if available) */}
                    {showReasoning && message.reasoning && !isUser && (
                      <div className="mt-2 ml-10">
                        <button
                          onClick={() =>
                            setExpandedReasoning(expandedReasoning === message.id ? null : message.id)
                          }
                          className="text-xs text-gray-500 hover:text-gray-700 flex items-center gap-1"
                        >
                          <svg
                            className={`w-3 h-3 transition-transform ${
                              expandedReasoning === message.id ? 'rotate-90' : ''
                            }`}
                            fill="none"
                            stroke="currentColor"
                            viewBox="0 0 24 24"
                          >
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                          </svg>
                          Show reasoning
                        </button>
                        {expandedReasoning === message.id && (
                          <div className="mt-1 p-2 bg-blue-50 rounded text-xs text-gray-700 border border-blue-100">
                            {message.reasoning}
                          </div>
                        )}
                      </div>
                    )}

                    {/* Timestamp */}
                    <div className={`text-[10px] text-gray-500 mt-1 ${isUser ? 'text-right' : 'ml-10'}`}>
                      {formatTimestamp(message.timestamp)}
                    </div>
                  </div>
                </div>
              );
            })}

            {/* Typing Indicators */}
            {typingStates.map((state) => {
              const agentConfig = AGENT_CONFIG[state.agentType];
              return (
                <div key={state.agentType} className="flex justify-start">
                  <div className="max-w-[80%]">
                    <div className="flex items-center gap-2 mb-1">
                      <div
                        className="w-8 h-8 rounded-full flex items-center justify-center text-white text-xs font-bold"
                        style={{ backgroundColor: agentConfig.color }}
                      >
                        {agentConfig.shortName}
                      </div>
                      <div className="text-xs font-medium text-gray-900">{agentConfig.name}</div>
                    </div>
                    <div className="px-4 py-3 bg-gray-100 rounded-2xl border border-gray-200">
                      <div className="flex items-center gap-2">
                        <div className="flex gap-1">
                          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                        </div>
                        <span className="text-xs text-gray-600">{getTypingLabel(state.status)}</span>
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}

            <div ref={messagesEndRef} />
          </div>
        </CardBody>

        {/* Input Area */}
        <div className="border-t border-border-light p-4">
          <div className="flex gap-2">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type your message..."
              rows={2}
              className="flex-1 px-3 py-2 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-ivy-green focus:border-transparent"
            />
            <Button variant="primary" onClick={handleSend} disabled={!input.trim()}>
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
              </svg>
            </Button>
          </div>

          {/* Quick Actions */}
          {onRequestHandoff && (
            <div className="mt-2 flex items-center gap-2">
              <span className="text-xs text-gray-600">Request handoff to:</span>
              {Object.entries(AGENT_CONFIG).map(([type, config]) => (
                <button
                  key={type}
                  onClick={() => onRequestHandoff(type as AgentType)}
                  className="text-xs px-2 py-1 rounded bg-gray-100 hover:bg-gray-200 transition-colors"
                  title={config.description}
                >
                  {config.shortName}
                </button>
              ))}
            </div>
          )}
        </div>
      </Card>
    </div>
  );
};

export default MultiAgentChat;
