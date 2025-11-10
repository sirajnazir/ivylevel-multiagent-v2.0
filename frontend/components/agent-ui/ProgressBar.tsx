'use client';

/**
 * ProgressBar Component
 *
 * Visual progress indicator for multi-step processes.
 * Part of Layer 2: Agent UI Components
 *
 * Features:
 * - Percentage-based progress
 * - Step-based progress
 * - Multiple color variants
 * - Animated transitions
 * - Optional label
 */

import React, { HTMLAttributes } from 'react';

export interface ProgressBarProps extends HTMLAttributes<HTMLDivElement> {
  value: number; // 0-100
  max?: number;
  variant?: 'default' | 'success' | 'warning' | 'error' | 'ivy';
  size?: 'sm' | 'md' | 'lg';
  showLabel?: boolean;
  label?: string;
  animated?: boolean;
}

export const ProgressBar: React.FC<ProgressBarProps> = ({
  value,
  max = 100,
  variant = 'default',
  size = 'md',
  showLabel = false,
  label,
  animated = true,
  className = '',
  ...props
}) => {
  const percentage = Math.min(Math.max((value / max) * 100, 0), 100);

  // Size classes
  const sizeClasses = {
    sm: 'h-1',
    md: 'h-2',
    lg: 'h-3',
  };

  // Variant classes
  const variantClasses = {
    default: 'bg-ivy-green',
    success: 'bg-success',
    warning: 'bg-warning',
    error: 'bg-error',
    ivy: 'bg-ivy-green',
  };

  const barClasses = `
    ${variantClasses[variant]}
    ${animated ? 'transition-all duration-300 ease-out' : ''}
    h-full rounded-full
  `.trim().replace(/\s+/g, ' ');

  return (
    <div className={`w-full ${className}`} {...props}>
      {/* Label */}
      {showLabel && (
        <div className="flex justify-between items-center mb-2">
          <span className="text-sm font-medium text-gray-700">
            {label || 'Progress'}
          </span>
          <span className="text-sm font-medium text-gray-600">
            {percentage.toFixed(0)}%
          </span>
        </div>
      )}

      {/* Progress bar track */}
      <div className={`w-full bg-gray-200 rounded-full overflow-hidden ${sizeClasses[size]}`}>
        {/* Progress bar fill */}
        <div
          className={barClasses}
          style={{ width: `${percentage}%` }}
          role="progressbar"
          aria-valuenow={value}
          aria-valuemin={0}
          aria-valuemax={max}
        />
      </div>
    </div>
  );
};

/**
 * StepProgress Component
 *
 * Step-based progress indicator for multi-step forms
 */
export interface StepProgressProps extends HTMLAttributes<HTMLDivElement> {
  steps: Array<{
    label: string;
    description?: string;
  }>;
  currentStep: number; // 0-indexed
  variant?: 'default' | 'ivy';
}

export const StepProgress: React.FC<StepProgressProps> = ({
  steps,
  currentStep,
  variant = 'default',
  className = '',
  ...props
}) => {
  const activeColor = variant === 'ivy' ? 'bg-ivy-green' : 'bg-blue-600';
  const activeTextColor = variant === 'ivy' ? 'text-ivy-green' : 'text-blue-600';

  return (
    <div className={`w-full ${className}`} {...props}>
      <div className="flex items-center justify-between">
        {steps.map((step, index) => {
          const isActive = index === currentStep;
          const isCompleted = index < currentStep;
          const isUpcoming = index > currentStep;

          return (
            <React.Fragment key={index}>
              {/* Step indicator */}
              <div className="flex flex-col items-center flex-1">
                {/* Circle */}
                <div
                  className={`
                    w-10 h-10 rounded-full flex items-center justify-center font-semibold text-sm
                    transition-all duration-300
                    ${isCompleted ? `${activeColor} text-white` : ''}
                    ${isActive ? `${activeColor} text-white ring-4 ring-opacity-20 ${activeColor.replace('bg-', 'ring-')}` : ''}
                    ${isUpcoming ? 'bg-gray-200 text-gray-500' : ''}
                  `}
                >
                  {isCompleted ? (
                    <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                      <path
                        fillRule="evenodd"
                        d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"
                        clipRule="evenodd"
                      />
                    </svg>
                  ) : (
                    <span>{index + 1}</span>
                  )}
                </div>

                {/* Label */}
                <div className="mt-2 text-center">
                  <div
                    className={`
                      text-sm font-medium
                      ${isActive ? activeTextColor : ''}
                      ${isCompleted ? 'text-gray-900' : ''}
                      ${isUpcoming ? 'text-gray-500' : ''}
                    `}
                  >
                    {step.label}
                  </div>
                  {step.description && (
                    <div className="text-xs text-gray-500 mt-0.5">
                      {step.description}
                    </div>
                  )}
                </div>
              </div>

              {/* Connector line */}
              {index < steps.length - 1 && (
                <div className="flex-1 mx-2 mb-8">
                  <div className="h-0.5 bg-gray-200 relative">
                    <div
                      className={`
                        h-full ${activeColor} transition-all duration-300
                        ${index < currentStep ? 'w-full' : 'w-0'}
                      `}
                    />
                  </div>
                </div>
              )}
            </React.Fragment>
          );
        })}
      </div>
    </div>
  );
};

export default ProgressBar;
