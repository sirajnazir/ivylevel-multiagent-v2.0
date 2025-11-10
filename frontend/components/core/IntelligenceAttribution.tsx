/**
 * Intelligence Attribution Component
 *
 * Displays intelligence type attribution with:
 * - Color-coded confidence levels
 * - Expandable reasoning/evidence
 * - Compact and full modes
 * - Tooltips for quick info
 *
 * File: frontend/components/core/IntelligenceAttribution.tsx
 * Version: 1.0
 * Date: January 9, 2025
 */

'use client';

import React, { useState } from 'react';

// ===== Types =====

export interface IntelligenceData {
  intelligence_type: string;
  confidence: number;
  reasoning?: string;
  evidence?: string[];
  timestamp?: string;
}

export interface IntelligenceAttributionProps {
  data: IntelligenceData;
  compact?: boolean;
  showExpanded?: boolean;
  className?: string;
}

// ===== Utility Functions =====

function getConfidenceColor(confidence: number): { bg: string; text: string; border: string } {
  if (confidence >= 0.9) {
    return {
      bg: 'bg-green-50 dark:bg-green-900/20',
      text: 'text-green-700 dark:text-green-400',
      border: 'border-green-200 dark:border-green-800',
    };
  } else if (confidence >= 0.7) {
    return {
      bg: 'bg-blue-50 dark:bg-blue-900/20',
      text: 'text-blue-700 dark:text-blue-400',
      border: 'border-blue-200 dark:border-blue-800',
    };
  } else if (confidence >= 0.5) {
    return {
      bg: 'bg-yellow-50 dark:bg-yellow-900/20',
      text: 'text-yellow-700 dark:text-yellow-400',
      border: 'border-yellow-200 dark:border-yellow-800',
    };
  } else {
    return {
      bg: 'bg-gray-50 dark:bg-gray-900/20',
      text: 'text-gray-700 dark:text-gray-400',
      border: 'border-gray-200 dark:border-gray-800',
    };
  }
}

function getConfidenceLabel(confidence: number): string {
  if (confidence >= 0.9) return 'High Confidence';
  if (confidence >= 0.7) return 'Medium Confidence';
  if (confidence >= 0.5) return 'Low Confidence';
  return 'Very Low Confidence';
}

function formatIntelligenceType(type: string): string {
  // Remove TYPE- prefix and format nicely
  const cleanType = type.replace(/^TYPE-/, '');
  return `Intelligence ${cleanType}`;
}

// ===== Compact Version =====

export function IntelligenceAttributionCompact({
  data,
  className = '',
}: IntelligenceAttributionProps) {
  const colors = getConfidenceColor(data.confidence);

  return (
    <div
      className={`
        inline-flex items-center gap-2 px-2 py-1 rounded-md border
        ${colors.bg} ${colors.border}
        ${className}
      `}
      title={`${getConfidenceLabel(data.confidence)} - ${formatIntelligenceType(data.intelligence_type)}`}
    >
      {/* Icon */}
      <svg
        className={`w-3 h-3 ${colors.text}`}
        fill="currentColor"
        viewBox="0 0 20 20"
      >
        <path d="M10 3.5a1.5 1.5 0 013 0V4a1 1 0 001 1h3a1 1 0 011 1v3a1 1 0 01-1 1h-.5a1.5 1.5 0 000 3h.5a1 1 0 011 1v3a1 1 0 01-1 1h-3a1 1 0 01-1-1v-.5a1.5 1.5 0 00-3 0v.5a1 1 0 01-1 1H6a1 1 0 01-1-1v-3a1 1 0 00-1-1h-.5a1.5 1.5 0 010-3H4a1 1 0 001-1V6a1 1 0 011-1h3a1 1 0 001-1v-.5z" />
      </svg>

      {/* Type */}
      <span className={`text-xs font-medium ${colors.text}`}>
        {formatIntelligenceType(data.intelligence_type)}
      </span>

      {/* Confidence Badge */}
      <span className={`text-xs font-bold ${colors.text}`}>
        {Math.round(data.confidence * 100)}%
      </span>
    </div>
  );
}

// ===== Full Version =====

export function IntelligenceAttribution({
  data,
  compact = false,
  showExpanded = false,
  className = '',
}: IntelligenceAttributionProps) {
  const [isExpanded, setIsExpanded] = useState(showExpanded);
  const colors = getConfidenceColor(data.confidence);

  if (compact) {
    return <IntelligenceAttributionCompact data={data} className={className} />;
  }

  return (
    <div className={`bg-white dark:bg-gray-800 rounded-lg border ${colors.border} ${className}`}>
      {/* Header */}
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="w-full px-4 py-3 flex items-center justify-between hover:bg-gray-50 dark:hover:bg-gray-700/50 transition-colors"
      >
        <div className="flex items-center gap-3">
          {/* Icon */}
          <div className={`p-2 rounded-lg ${colors.bg}`}>
            <svg
              className={`w-5 h-5 ${colors.text}`}
              fill="currentColor"
              viewBox="0 0 20 20"
            >
              <path d="M10 3.5a1.5 1.5 0 013 0V4a1 1 0 001 1h3a1 1 0 011 1v3a1 1 0 01-1 1h-.5a1.5 1.5 0 000 3h.5a1 1 0 011 1v3a1 1 0 01-1 1h-3a1 1 0 01-1-1v-.5a1.5 1.5 0 00-3 0v.5a1 1 0 01-1 1H6a1 1 0 01-1-1v-3a1 1 0 00-1-1h-.5a1.5 1.5 0 010-3H4a1 1 0 001-1V6a1 1 0 011-1h3a1 1 0 001-1v-.5z" />
            </svg>
          </div>

          {/* Info */}
          <div className="text-left">
            <div className="flex items-center gap-2">
              <span className="font-semibold text-gray-900 dark:text-white">
                {formatIntelligenceType(data.intelligence_type)}
              </span>
              <span className={`text-xs font-medium px-2 py-0.5 rounded ${colors.bg} ${colors.text}`}>
                {getConfidenceLabel(data.confidence)}
              </span>
            </div>
            <div className="text-sm text-gray-600 dark:text-gray-400">
              Confidence: {Math.round(data.confidence * 100)}%
            </div>
          </div>
        </div>

        {/* Expand Icon */}
        <svg
          className={`w-5 h-5 text-gray-400 transition-transform ${
            isExpanded ? 'rotate-180' : ''
          }`}
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M19 9l-7 7-7-7"
          />
        </svg>
      </button>

      {/* Expanded Content */}
      {isExpanded && (
        <div className="px-4 pb-4 space-y-4 border-t border-gray-200 dark:border-gray-700">
          {/* Reasoning */}
          {data.reasoning && (
            <div className="pt-4">
              <h4 className="text-sm font-semibold text-gray-900 dark:text-white mb-2">
                Reasoning
              </h4>
              <p className="text-sm text-gray-700 dark:text-gray-300">
                {data.reasoning}
              </p>
            </div>
          )}

          {/* Evidence */}
          {data.evidence && data.evidence.length > 0 && (
            <div>
              <h4 className="text-sm font-semibold text-gray-900 dark:text-white mb-2">
                Evidence
              </h4>
              <ul className="space-y-2">
                {data.evidence.map((item, index) => (
                  <li
                    key={index}
                    className="flex items-start gap-2 text-sm text-gray-700 dark:text-gray-300"
                  >
                    <svg
                      className="w-5 h-5 text-blue-500 flex-shrink-0 mt-0.5"
                      fill="currentColor"
                      viewBox="0 0 20 20"
                    >
                      <path
                        fillRule="evenodd"
                        d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                        clipRule="evenodd"
                      />
                    </svg>
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Timestamp */}
          {data.timestamp && (
            <div className="text-xs text-gray-500 dark:text-gray-500">
              Generated: {new Date(data.timestamp).toLocaleString()}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

// ===== Intelligence Summary (Multiple Intelligence) =====

interface IntelligenceSummaryProps {
  intelligences: IntelligenceData[];
  className?: string;
}

export function IntelligenceSummary({ intelligences, className = '' }: IntelligenceSummaryProps) {
  if (intelligences.length === 0) return null;

  return (
    <div className={`space-y-2 ${className}`}>
      <h4 className="text-sm font-semibold text-gray-900 dark:text-white">
        Intelligence Attribution
      </h4>
      <div className="flex flex-wrap gap-2">
        {intelligences.map((intel, index) => (
          <IntelligenceAttributionCompact key={index} data={intel} />
        ))}
      </div>
    </div>
  );
}
