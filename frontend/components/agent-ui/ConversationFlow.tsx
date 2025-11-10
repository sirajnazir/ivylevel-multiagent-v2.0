'use client';

/**
 * ConversationFlow Component
 *
 * Conversation state visualization for multi-agent collaboration.
 * Part of Layer 3: Orchestration Components
 *
 * Features:
 * - Visual conversation flow
 * - Agent participation tracking
 * - State transitions
 * - Decision points
 * - Handoff visualization
 * - Timeline view
 */

import React, { useState } from 'react';
import { Card, CardHeader, CardBody, Badge } from '../primitives';

export type AgentType = 'assessment' | 'gameplan' | 'execution' | 'awards' | 'ecs' | 'programs';

export interface ConversationNode {
  id: string;
  type: 'message' | 'handoff' | 'decision' | 'collaboration';
  agentType?: AgentType;
  contributingAgents?: AgentType[];
  timestamp: string;
  title: string;
  description?: string;
  decision?: string;
  nextNodes?: string[];
}

export interface ConversationFlowProps {
  nodes?: ConversationNode[];
  currentNodeId?: string;
  onNodeClick?: (nodeId: string) => void;
  viewMode?: 'timeline' | 'flowchart';
  showDetails?: boolean;
  className?: string;
}

const AGENT_CONFIG: Record<AgentType, { name: string; shortName: string; color: string }> = {
  assessment: { name: 'Assessment Agent', shortName: 'AS', color: '#4F46E5' },
  gameplan: { name: 'GamePlan Agent', shortName: 'GP', color: '#059669' },
  execution: { name: 'Execution Agent', shortName: 'EX', color: '#8B5CF6' },
  awards: { name: 'Awards Specialist', shortName: 'AW', color: '#F59E0B' },
  ecs: { name: 'ECs Specialist', shortName: 'EC', color: '#EC4899' },
  programs: { name: 'Programs Specialist', shortName: 'PR', color: '#06B6D4' },
};

export const ConversationFlow: React.FC<ConversationFlowProps> = ({
  nodes = [],
  currentNodeId,
  onNodeClick,
  viewMode = 'timeline',
  showDetails = true,
  className = '',
}) => {
  const [selectedNode, setSelectedNode] = useState<string | null>(null);

  const formatTime = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' });
  };

  const getNodeIcon = (type: ConversationNode['type']) => {
    switch (type) {
      case 'message':
        return (
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"
            />
          </svg>
        );
      case 'handoff':
        return (
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
          </svg>
        );
      case 'decision':
        return (
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
            />
          </svg>
        );
      case 'collaboration':
        return (
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"
            />
          </svg>
        );
    }
  };

  const getTypeLabel = (type: ConversationNode['type']) => {
    switch (type) {
      case 'message':
        return 'Message';
      case 'handoff':
        return 'Handoff';
      case 'decision':
        return 'Decision Point';
      case 'collaboration':
        return 'Collaboration';
    }
  };

  const handleNodeClick = (nodeId: string) => {
    setSelectedNode(nodeId);
    onNodeClick?.(nodeId);
  };

  if (viewMode === 'timeline') {
    return (
      <Card variant="default" className={className}>
        <CardHeader
          title="Conversation Flow"
          subtitle={`${nodes.length} events in timeline`}
          action={<Badge variant="ivy">{viewMode}</Badge>}
        />
        <CardBody>
          <div className="relative">
            {/* Timeline Line */}
            <div className="absolute left-6 top-0 bottom-0 w-0.5 bg-gray-200" />

            {/* Timeline Nodes */}
            <div className="space-y-6">
              {nodes.map((node, index) => {
                const isCurrent = node.id === currentNodeId;
                const isSelected = node.id === selectedNode;
                const agentConfig = node.agentType ? AGENT_CONFIG[node.agentType] : null;

                return (
                  <div key={node.id} className="relative pl-14">
                    {/* Timeline Marker */}
                    <div
                      className={`
                        absolute left-3 top-1 w-6 h-6 rounded-full flex items-center justify-center
                        ${isCurrent ? 'bg-ivy-green ring-4 ring-ivy-green-100' : 'bg-gray-300'}
                        ${isSelected ? 'ring-4 ring-blue-100' : ''}
                      `}
                      style={
                        agentConfig
                          ? {
                              backgroundColor: agentConfig.color,
                              color: 'white',
                            }
                          : undefined
                      }
                    >
                      {agentConfig ? (
                        <span className="text-xs font-bold">{agentConfig.shortName}</span>
                      ) : (
                        getNodeIcon(node.type)
                      )}
                    </div>

                    {/* Node Content */}
                    <div
                      onClick={() => handleNodeClick(node.id)}
                      className={`
                        p-4 rounded-lg border cursor-pointer transition-all
                        ${isCurrent ? 'border-ivy-green bg-ivy-green-50' : 'border-gray-200 bg-white hover:shadow-md'}
                        ${isSelected ? 'ring-2 ring-blue-500' : ''}
                      `}
                    >
                      {/* Header */}
                      <div className="flex items-start justify-between mb-2">
                        <div className="flex-1">
                          <div className="flex items-center gap-2 mb-1">
                            <Badge variant="default" size="sm">
                              {getTypeLabel(node.type)}
                            </Badge>
                            {node.agentType && (
                              <span className="text-xs font-medium text-gray-700">
                                {AGENT_CONFIG[node.agentType].name}
                              </span>
                            )}
                          </div>
                          <h4 className="text-sm font-semibold text-gray-900">{node.title}</h4>
                        </div>
                        <div className="text-xs text-gray-500">{formatTime(node.timestamp)}</div>
                      </div>

                      {/* Description */}
                      {showDetails && node.description && (
                        <p className="text-sm text-gray-600 mb-2">{node.description}</p>
                      )}

                      {/* Decision */}
                      {node.decision && (
                        <div className="mt-2 p-2 bg-yellow-50 border border-yellow-200 rounded">
                          <div className="text-xs font-semibold text-yellow-800 mb-1">Decision Made</div>
                          <div className="text-xs text-gray-700">{node.decision}</div>
                        </div>
                      )}

                      {/* Collaboration */}
                      {node.type === 'collaboration' && node.contributingAgents && (
                        <div className="mt-2 flex items-center gap-1">
                          <span className="text-xs text-gray-600">Collaborating:</span>
                          {node.contributingAgents.map((agent) => (
                            <div
                              key={agent}
                              className="w-6 h-6 rounded-full flex items-center justify-center text-white text-xs font-bold"
                              style={{ backgroundColor: AGENT_CONFIG[agent].color }}
                              title={AGENT_CONFIG[agent].name}
                            >
                              {AGENT_CONFIG[agent].shortName}
                            </div>
                          ))}
                        </div>
                      )}
                    </div>

                    {/* Connector to next node */}
                    {index < nodes.length - 1 && (
                      <div className="absolute left-6 top-12 w-px h-6 bg-gray-200" />
                    )}
                  </div>
                );
              })}
            </div>

            {/* Empty State */}
            {nodes.length === 0 && (
              <div className="text-center py-12 text-gray-500">
                <svg className="w-12 h-12 mx-auto mb-3 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"
                  />
                </svg>
                <p className="text-sm">No conversation flow yet</p>
                <p className="text-xs text-gray-400 mt-1">Start a conversation to see the flow</p>
              </div>
            )}
          </div>
        </CardBody>
      </Card>
    );
  }

  // Flowchart view (simplified for now)
  return (
    <Card variant="default" className={className}>
      <CardHeader
        title="Conversation Flow"
        subtitle="Flowchart view"
        action={<Badge variant="ivy">{viewMode}</Badge>}
      />
      <CardBody>
        <div className="text-center py-12 text-gray-500">
          <p className="text-sm">Flowchart view coming soon</p>
          <p className="text-xs text-gray-400 mt-1">Use timeline view for now</p>
        </div>
      </CardBody>
    </Card>
  );
};

export default ConversationFlow;
