'use client';

/**
 * AgentHandoff Component
 *
 * Agent-to-agent handoff interface for seamless transitions.
 * Part of Layer 3: Orchestration Components
 *
 * Features:
 * - Visual handoff transitions
 * - Context passing display
 * - Handoff history
 * - Agent collaboration tracking
 * - Reasoning display
 * - Handoff approval/rejection
 */

import React, { useState } from 'react';
import { Card, CardHeader, CardBody, Badge, Button, Avatar } from '../primitives';

export type AgentType = 'assessment' | 'gameplan' | 'execution' | 'awards' | 'ecs' | 'programs';

export interface HandoffContext {
  summary: string;
  keyFindings?: string[];
  recommendations?: string[];
  data?: Record<string, any>;
}

export interface AgentHandoffEvent {
  id: string;
  fromAgent: AgentType;
  toAgent: AgentType;
  reason: string;
  context: HandoffContext;
  timestamp: string;
  status: 'pending' | 'accepted' | 'rejected' | 'completed';
  priority?: 'high' | 'medium' | 'low';
}

export interface AgentHandoffProps {
  handoffs?: AgentHandoffEvent[];
  currentHandoff?: AgentHandoffEvent;
  onAcceptHandoff?: (handoffId: string) => void;
  onRejectHandoff?: (handoffId: string, reason: string) => void;
  onCompleteHandoff?: (handoffId: string) => void;
  showHistory?: boolean;
  className?: string;
}

const AGENT_NAMES: Record<AgentType, string> = {
  assessment: 'Assessment Agent',
  gameplan: 'GamePlan Agent',
  execution: 'Execution Agent',
  awards: 'Awards Specialist',
  ecs: 'ECs Specialist',
  programs: 'Programs Specialist',
};

const AGENT_COLORS: Record<AgentType, string> = {
  assessment: '#4F46E5',
  gameplan: '#059669',
  execution: '#8B5CF6',
  awards: '#F59E0B',
  ecs: '#EC4899',
  programs: '#06B6D4',
};

export const AgentHandoff: React.FC<AgentHandoffProps> = ({
  handoffs = [],
  currentHandoff,
  onAcceptHandoff,
  onRejectHandoff,
  onCompleteHandoff,
  showHistory = true,
  className = '',
}) => {
  const [rejectReason, setRejectReason] = useState('');
  const [showRejectForm, setShowRejectForm] = useState(false);

  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleString('en-US', {
      month: 'short',
      day: 'numeric',
      hour: 'numeric',
      minute: '2-digit',
    });
  };

  const getStatusBadge = (status: AgentHandoffEvent['status']) => {
    switch (status) {
      case 'pending':
        return { variant: 'warning' as const, label: 'Pending' };
      case 'accepted':
        return { variant: 'info' as const, label: 'Accepted' };
      case 'rejected':
        return { variant: 'error' as const, label: 'Rejected' };
      case 'completed':
        return { variant: 'success' as const, label: 'Completed' };
    }
  };

  const getPriorityBadge = (priority?: 'high' | 'medium' | 'low') => {
    if (!priority) return null;
    switch (priority) {
      case 'high':
        return { variant: 'error' as const, label: 'High Priority' };
      case 'medium':
        return { variant: 'warning' as const, label: 'Medium Priority' };
      case 'low':
        return { variant: 'info' as const, label: 'Low Priority' };
    }
  };

  const handleReject = (handoffId: string) => {
    if (rejectReason.trim()) {
      onRejectHandoff?.(handoffId, rejectReason);
      setRejectReason('');
      setShowRejectForm(false);
    }
  };

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Current Active Handoff */}
      {currentHandoff && (
        <Card variant="elevated" className="border-2 border-ivy-green">
          <CardHeader
            title="Active Handoff"
            action={
              <div className="flex items-center gap-2">
                {currentHandoff.priority && (
                  <Badge variant={getPriorityBadge(currentHandoff.priority)?.variant}>
                    {getPriorityBadge(currentHandoff.priority)?.label}
                  </Badge>
                )}
                <Badge variant={getStatusBadge(currentHandoff.status).variant}>
                  {getStatusBadge(currentHandoff.status).label}
                </Badge>
              </div>
            }
          />
          <CardBody>
            {/* Agent Flow Visualization */}
            <div className="mb-6">
              <div className="flex items-center justify-between">
                {/* From Agent */}
                <div className="flex flex-col items-center">
                  <div
                    className="w-16 h-16 rounded-full flex items-center justify-center text-white font-bold mb-2"
                    style={{ backgroundColor: AGENT_COLORS[currentHandoff.fromAgent] }}
                  >
                    {currentHandoff.fromAgent.slice(0, 2).toUpperCase()}
                  </div>
                  <div className="text-sm font-medium text-gray-900">
                    {AGENT_NAMES[currentHandoff.fromAgent]}
                  </div>
                  <div className="text-xs text-gray-500">Handing off</div>
                </div>

                {/* Arrow */}
                <div className="flex-1 mx-4 relative">
                  <div className="h-0.5 bg-gray-300 w-full" />
                  <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 bg-white px-3">
                    <svg className="w-8 h-8 text-ivy-green" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M13 7l5 5m0 0l-5 5m5-5H6"
                      />
                    </svg>
                  </div>
                </div>

                {/* To Agent */}
                <div className="flex flex-col items-center">
                  <div
                    className="w-16 h-16 rounded-full flex items-center justify-center text-white font-bold mb-2 ring-4 ring-ivy-green-100"
                    style={{ backgroundColor: AGENT_COLORS[currentHandoff.toAgent] }}
                  >
                    {currentHandoff.toAgent.slice(0, 2).toUpperCase()}
                  </div>
                  <div className="text-sm font-medium text-gray-900">
                    {AGENT_NAMES[currentHandoff.toAgent]}
                  </div>
                  <div className="text-xs text-gray-500">Receiving</div>
                </div>
              </div>
            </div>

            {/* Handoff Reason */}
            <div className="mb-4 p-3 bg-ivy-green-50 rounded-lg">
              <h4 className="text-sm font-semibold text-gray-900 mb-1">Reason for Handoff</h4>
              <p className="text-sm text-gray-700">{currentHandoff.reason}</p>
            </div>

            {/* Context Summary */}
            <div className="mb-4">
              <h4 className="text-sm font-semibold text-gray-900 mb-2">Context Summary</h4>
              <p className="text-sm text-gray-700">{currentHandoff.context.summary}</p>
            </div>

            {/* Key Findings */}
            {currentHandoff.context.keyFindings && currentHandoff.context.keyFindings.length > 0 && (
              <div className="mb-4">
                <h4 className="text-sm font-semibold text-gray-900 mb-2">Key Findings</h4>
                <ul className="space-y-1">
                  {currentHandoff.context.keyFindings.map((finding, index) => (
                    <li key={index} className="flex items-start gap-2 text-sm text-gray-700">
                      <svg className="w-4 h-4 text-ivy-green mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                        <path
                          fillRule="evenodd"
                          d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                          clipRule="evenodd"
                        />
                      </svg>
                      {finding}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Recommendations */}
            {currentHandoff.context.recommendations && currentHandoff.context.recommendations.length > 0 && (
              <div className="mb-4">
                <h4 className="text-sm font-semibold text-gray-900 mb-2">Recommendations</h4>
                <ul className="space-y-1">
                  {currentHandoff.context.recommendations.map((rec, index) => (
                    <li key={index} className="flex items-start gap-2 text-sm text-gray-700">
                      <svg className="w-4 h-4 text-blue-500 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                        <path
                          fillRule="evenodd"
                          d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z"
                          clipRule="evenodd"
                        />
                      </svg>
                      {rec}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Timestamp */}
            <div className="text-xs text-gray-500 mb-4">
              Initiated: {formatTimestamp(currentHandoff.timestamp)}
            </div>

            {/* Actions */}
            {currentHandoff.status === 'pending' && (
              <div className="flex gap-3">
                <Button
                  variant="primary"
                  fullWidth
                  onClick={() => onAcceptHandoff?.(currentHandoff.id)}
                >
                  Accept Handoff
                </Button>
                <Button
                  variant="outline"
                  fullWidth
                  onClick={() => setShowRejectForm(!showRejectForm)}
                >
                  Reject
                </Button>
              </div>
            )}

            {currentHandoff.status === 'accepted' && (
              <Button
                variant="primary"
                fullWidth
                onClick={() => onCompleteHandoff?.(currentHandoff.id)}
              >
                Mark as Completed
              </Button>
            )}

            {/* Reject Form */}
            {showRejectForm && (
              <div className="mt-4 p-4 bg-gray-50 rounded-lg space-y-3">
                <label className="block text-sm font-medium text-gray-700">
                  Reason for rejection
                </label>
                <textarea
                  value={rejectReason}
                  onChange={(e) => setRejectReason(e.target.value)}
                  rows={3}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-ivy-green focus:border-transparent"
                  placeholder="Please explain why this handoff cannot be accepted..."
                />
                <div className="flex gap-2">
                  <Button variant="danger" onClick={() => handleReject(currentHandoff.id)}>
                    Confirm Rejection
                  </Button>
                  <Button variant="ghost" onClick={() => setShowRejectForm(false)}>
                    Cancel
                  </Button>
                </div>
              </div>
            )}
          </CardBody>
        </Card>
      )}

      {/* Handoff History */}
      {showHistory && handoffs.length > 0 && (
        <Card variant="default">
          <CardHeader
            title="Handoff History"
            subtitle={`${handoffs.length} total handoffs`}
          />
          <CardBody>
            <div className="space-y-3">
              {handoffs.map((handoff) => {
                const statusBadge = getStatusBadge(handoff.status);

                return (
                  <div
                    key={handoff.id}
                    className="p-4 border border-border-light rounded-lg hover:shadow-md transition-shadow"
                  >
                    <div className="flex items-start justify-between mb-2">
                      <div className="flex items-center gap-3">
                        <div
                          className="w-8 h-8 rounded-full flex items-center justify-center text-white text-xs font-bold"
                          style={{ backgroundColor: AGENT_COLORS[handoff.fromAgent] }}
                        >
                          {handoff.fromAgent.slice(0, 2).toUpperCase()}
                        </div>
                        <svg className="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                        </svg>
                        <div
                          className="w-8 h-8 rounded-full flex items-center justify-center text-white text-xs font-bold"
                          style={{ backgroundColor: AGENT_COLORS[handoff.toAgent] }}
                        >
                          {handoff.toAgent.slice(0, 2).toUpperCase()}
                        </div>
                        <div>
                          <div className="text-sm font-medium text-gray-900">
                            {AGENT_NAMES[handoff.fromAgent]} → {AGENT_NAMES[handoff.toAgent]}
                          </div>
                          <div className="text-xs text-gray-500">{formatTimestamp(handoff.timestamp)}</div>
                        </div>
                      </div>
                      <Badge variant={statusBadge.variant}>{statusBadge.label}</Badge>
                    </div>
                    <p className="text-sm text-gray-600 ml-11">{handoff.reason}</p>
                  </div>
                );
              })}
            </div>
          </CardBody>
        </Card>
      )}
    </div>
  );
};

export default AgentHandoff;
