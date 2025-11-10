'use client';

/**
 * IntelligenceViewer Component
 *
 * Intelligence execution dashboard for monitoring and debugging AI operations.
 * Part of Layer 3: Orchestration Components
 *
 * Features:
 * - Intelligence execution tracking
 * - Real-time status monitoring
 * - LLM prompt/response viewing
 * - Token usage tracking
 * - Error handling display
 * - Performance metrics
 */

import React, { useState } from 'react';
import { Card, CardHeader, CardBody, Badge, Button } from '../primitives';

export interface IntelligenceExecution {
  id: string;
  intelligenceType: string; // e.g., "TYPE-001"
  intelligenceName: string; // e.g., "Profile Analyzer"
  status: 'pending' | 'running' | 'completed' | 'failed';
  startTime: string;
  endTime?: string;
  duration?: number; // in milliseconds
  model?: string;
  promptTokens?: number;
  completionTokens?: number;
  totalTokens?: number;
  cost?: number;
  prompt?: string;
  response?: string;
  error?: string;
  metadata?: Record<string, any>;
}

export interface IntelligenceViewerProps {
  executions?: IntelligenceExecution[];
  onViewDetails?: (executionId: string) => void;
  onRetry?: (executionId: string) => void;
  showPrompts?: boolean;
  showMetrics?: boolean;
  maxExecutions?: number;
  className?: string;
}

export const IntelligenceViewer: React.FC<IntelligenceViewerProps> = ({
  executions = [],
  onViewDetails,
  onRetry,
  showPrompts = false,
  showMetrics = true,
  maxExecutions = 10,
  className = '',
}) => {
  const [expandedExecution, setExpandedExecution] = useState<string | null>(null);
  const [showPromptFor, setShowPromptFor] = useState<string | null>(null);

  const displayExecutions = executions.slice(0, maxExecutions);

  const getStatusBadge = (status: IntelligenceExecution['status']) => {
    switch (status) {
      case 'pending':
        return { variant: 'default' as const, label: 'Pending', color: 'text-gray-600' };
      case 'running':
        return { variant: 'info' as const, label: 'Running', color: 'text-blue-600' };
      case 'completed':
        return { variant: 'success' as const, label: 'Completed', color: 'text-success' };
      case 'failed':
        return { variant: 'error' as const, label: 'Failed', color: 'text-error' };
    }
  };

  const formatDuration = (ms?: number) => {
    if (!ms) return '-';
    if (ms < 1000) return `${ms}ms`;
    return `${(ms / 1000).toFixed(2)}s`;
  };

  const formatTokens = (tokens?: number) => {
    if (!tokens) return '-';
    return tokens.toLocaleString();
  };

  const formatCost = (cost?: number) => {
    if (!cost) return '-';
    return `$${cost.toFixed(4)}`;
  };

  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit', second: '2-digit' });
  };

  // Calculate aggregate metrics
  const totalExecutions = executions.length;
  const completedExecutions = executions.filter(e => e.status === 'completed').length;
  const failedExecutions = executions.filter(e => e.status === 'failed').length;
  const totalTokens = executions.reduce((sum, e) => sum + (e.totalTokens || 0), 0);
  const totalCost = executions.reduce((sum, e) => sum + (e.cost || 0), 0);
  const avgDuration = executions.filter(e => e.duration).reduce((sum, e) => sum + (e.duration || 0), 0) / (executions.filter(e => e.duration).length || 1);

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Metrics Summary */}
      {showMetrics && (
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
          <Card variant="flat">
            <CardBody className="text-center p-3">
              <div className="text-2xl font-bold text-gray-900">{totalExecutions}</div>
              <div className="text-xs text-gray-600">Total Executions</div>
            </CardBody>
          </Card>
          <Card variant="flat">
            <CardBody className="text-center p-3">
              <div className="text-2xl font-bold text-success">{completedExecutions}</div>
              <div className="text-xs text-gray-600">Completed</div>
            </CardBody>
          </Card>
          <Card variant="flat">
            <CardBody className="text-center p-3">
              <div className="text-2xl font-bold text-error">{failedExecutions}</div>
              <div className="text-xs text-gray-600">Failed</div>
            </CardBody>
          </Card>
          <Card variant="flat">
            <CardBody className="text-center p-3">
              <div className="text-2xl font-bold text-blue-600">{formatTokens(totalTokens)}</div>
              <div className="text-xs text-gray-600">Total Tokens</div>
            </CardBody>
          </Card>
          <Card variant="flat">
            <CardBody className="text-center p-3">
              <div className="text-2xl font-bold text-academic-gold">{formatCost(totalCost)}</div>
              <div className="text-xs text-gray-600">Total Cost</div>
            </CardBody>
          </Card>
          <Card variant="flat">
            <CardBody className="text-center p-3">
              <div className="text-2xl font-bold text-purple-600">{formatDuration(avgDuration)}</div>
              <div className="text-xs text-gray-600">Avg Duration</div>
            </CardBody>
          </Card>
        </div>
      )}

      {/* Executions List */}
      <Card variant="default">
        <CardHeader
          title="Intelligence Executions"
          subtitle={`Showing ${displayExecutions.length} of ${totalExecutions} executions`}
        />
        <CardBody>
          <div className="space-y-3">
            {displayExecutions.map((execution) => {
              const statusBadge = getStatusBadge(execution.status);
              const isExpanded = expandedExecution === execution.id;

              return (
                <div
                  key={execution.id}
                  className="p-4 border border-border-light rounded-lg hover:shadow-md transition-shadow"
                >
                  {/* Header */}
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-1">
                        <Badge variant="ivy" size="sm">
                          {execution.intelligenceType}
                        </Badge>
                        <h4 className="text-sm font-medium text-gray-900">{execution.intelligenceName}</h4>
                      </div>
                      <div className="flex items-center gap-3 text-xs text-gray-600">
                        <span>{formatTimestamp(execution.startTime)}</span>
                        {execution.model && <span>Model: {execution.model}</span>}
                        {execution.duration && <span>{formatDuration(execution.duration)}</span>}
                      </div>
                    </div>
                    <Badge variant={statusBadge.variant}>{statusBadge.label}</Badge>
                  </div>

                  {/* Metrics */}
                  {execution.status === 'completed' && (
                    <div className="grid grid-cols-3 gap-3 mb-2">
                      <div className="text-center p-2 bg-gray-50 rounded">
                        <div className="text-sm font-bold text-gray-900">{formatTokens(execution.promptTokens)}</div>
                        <div className="text-xs text-gray-600">Prompt Tokens</div>
                      </div>
                      <div className="text-center p-2 bg-gray-50 rounded">
                        <div className="text-sm font-bold text-gray-900">{formatTokens(execution.completionTokens)}</div>
                        <div className="text-xs text-gray-600">Completion Tokens</div>
                      </div>
                      <div className="text-center p-2 bg-gray-50 rounded">
                        <div className="text-sm font-bold text-academic-gold">{formatCost(execution.cost)}</div>
                        <div className="text-xs text-gray-600">Cost</div>
                      </div>
                    </div>
                  )}

                  {/* Error Display */}
                  {execution.status === 'failed' && execution.error && (
                    <div className="mb-2 p-2 bg-error-50 border border-error-200 rounded">
                      <div className="text-xs font-semibold text-error mb-1">Error</div>
                      <div className="text-xs text-gray-700">{execution.error}</div>
                    </div>
                  )}

                  {/* Actions */}
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => setExpandedExecution(isExpanded ? null : execution.id)}
                      className="text-xs text-ivy-green hover:underline"
                    >
                      {isExpanded ? 'Hide' : 'View'} Details
                    </button>
                    {showPrompts && execution.prompt && (
                      <>
                        <span className="text-xs text-gray-300">•</span>
                        <button
                          onClick={() => setShowPromptFor(showPromptFor === execution.id ? null : execution.id)}
                          className="text-xs text-blue-600 hover:underline"
                        >
                          {showPromptFor === execution.id ? 'Hide' : 'View'} Prompt
                        </button>
                      </>
                    )}
                    {execution.status === 'failed' && onRetry && (
                      <>
                        <span className="text-xs text-gray-300">•</span>
                        <button
                          onClick={() => onRetry(execution.id)}
                          className="text-xs text-orange-600 hover:underline"
                        >
                          Retry
                        </button>
                      </>
                    )}
                  </div>

                  {/* Expanded Details */}
                  {isExpanded && (
                    <div className="mt-3 space-y-2">
                      {/* Response */}
                      {execution.response && (
                        <div className="p-3 bg-gray-50 rounded border border-gray-200">
                          <div className="text-xs font-semibold text-gray-700 mb-1">Response</div>
                          <div className="text-xs text-gray-900 whitespace-pre-wrap max-h-48 overflow-y-auto">
                            {execution.response}
                          </div>
                        </div>
                      )}

                      {/* Metadata */}
                      {execution.metadata && Object.keys(execution.metadata).length > 0 && (
                        <div className="p-3 bg-blue-50 rounded border border-blue-200">
                          <div className="text-xs font-semibold text-gray-700 mb-1">Metadata</div>
                          <pre className="text-xs text-gray-900 overflow-x-auto">
                            {JSON.stringify(execution.metadata, null, 2)}
                          </pre>
                        </div>
                      )}
                    </div>
                  )}

                  {/* Prompt Display */}
                  {showPromptFor === execution.id && execution.prompt && (
                    <div className="mt-3 p-3 bg-yellow-50 rounded border border-yellow-200">
                      <div className="text-xs font-semibold text-gray-700 mb-1">Prompt</div>
                      <div className="text-xs text-gray-900 whitespace-pre-wrap max-h-48 overflow-y-auto">
                        {execution.prompt}
                      </div>
                    </div>
                  )}
                </div>
              );
            })}

            {executions.length === 0 && (
              <div className="text-center py-8 text-gray-500">
                <svg className="w-12 h-12 mx-auto mb-3 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                  />
                </svg>
                <p className="text-sm">No intelligence executions yet</p>
              </div>
            )}

            {executions.length > maxExecutions && (
              <div className="text-center pt-3">
                <button className="text-sm text-ivy-green hover:underline">
                  View all {executions.length} executions
                </button>
              </div>
            )}
          </div>
        </CardBody>
      </Card>
    </div>
  );
};

export default IntelligenceViewer;
