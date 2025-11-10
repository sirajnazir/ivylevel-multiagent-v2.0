'use client';

/**
 * Badge Component
 *
 * Primitive badge component for status indicators and labels.
 * Part of the 4-layer component architecture (Layer 1: Primitives).
 *
 * Variants:
 * - default: Gray
 * - success: Green
 * - warning: Yellow/Orange
 * - error: Red
 * - info: Blue
 * - agent-*: Agent-specific colors
 */

import React, { HTMLAttributes, ReactNode } from 'react';

export type AgentType =
  | 'assessment'
  | 'gameplan'
  | 'execution'
  | 'awards'
  | 'ecs'
  | 'programs'
  | 'scholarships'
  | 'essays';

export interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  variant?: 'default' | 'success' | 'warning' | 'error' | 'info' | 'ivy';
  agentType?: AgentType;
  size?: 'sm' | 'md' | 'lg';
  dot?: boolean;
  children: ReactNode;
}

export const Badge: React.FC<BadgeProps> = ({
  variant = 'default',
  agentType,
  size = 'md',
  dot = false,
  className = '',
  children,
  ...props
}) => {
  // Base classes
  const baseClasses = 'inline-flex items-center gap-1.5 font-medium rounded-full';

  // Size classes
  const sizeClasses = {
    sm: 'px-2 py-0.5 text-xs',
    md: 'px-2.5 py-1 text-sm',
    lg: 'px-3 py-1.5 text-base',
  };

  // Variant classes
  const variantClasses = agentType
    ? {
        assessment: 'bg-indigo-100 text-indigo-800',
        gameplan: 'bg-emerald-100 text-emerald-800',
        execution: 'bg-red-100 text-red-800',
        awards: 'bg-amber-100 text-amber-800',
        ecs: 'bg-violet-100 text-violet-800',
        programs: 'bg-cyan-100 text-cyan-800',
        scholarships: 'bg-green-100 text-green-800',
        essays: 'bg-pink-100 text-pink-800',
      }[agentType]
    : {
        default: 'bg-gray-100 text-gray-800',
        success: 'bg-green-100 text-green-800',
        warning: 'bg-amber-100 text-amber-800',
        error: 'bg-red-100 text-red-800',
        info: 'bg-blue-100 text-blue-800',
        ivy: 'bg-ivy-green-100 text-ivy-green-900',
      }[variant];

  // Dot color classes
  const dotClasses = agentType
    ? {
        assessment: 'bg-indigo-600',
        gameplan: 'bg-emerald-600',
        execution: 'bg-red-600',
        awards: 'bg-amber-600',
        ecs: 'bg-violet-600',
        programs: 'bg-cyan-600',
        scholarships: 'bg-green-600',
        essays: 'bg-pink-600',
      }[agentType]
    : {
        default: 'bg-gray-600',
        success: 'bg-green-600',
        warning: 'bg-amber-600',
        error: 'bg-red-600',
        info: 'bg-blue-600',
        ivy: 'bg-ivy-green',
      }[variant];

  const classes = `
    ${baseClasses}
    ${sizeClasses[size]}
    ${variantClasses}
    ${className}
  `.trim().replace(/\s+/g, ' ');

  return (
    <span className={classes} {...props}>
      {dot && <span className={`w-1.5 h-1.5 rounded-full ${dotClasses}`} />}
      {children}
    </span>
  );
};

export default Badge;
