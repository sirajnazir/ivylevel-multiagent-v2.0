'use client';

/**
 * Input Component
 *
 * Primitive input component with validation states and icons.
 * Part of the 4-layer component architecture (Layer 1: Primitives).
 *
 * Features:
 * - Multiple input types
 * - Label and helper text
 * - Error state with message
 * - Left/right icons
 * - Disabled state
 */

import React, { InputHTMLAttributes, ReactNode } from 'react';

export interface InputProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'size'> {
  label?: string;
  helperText?: string;
  error?: string;
  leftIcon?: ReactNode;
  rightIcon?: ReactNode;
  fullWidth?: boolean;
  inputSize?: 'sm' | 'md' | 'lg';
}

export const Input: React.FC<InputProps> = ({
  label,
  helperText,
  error,
  leftIcon,
  rightIcon,
  fullWidth = false,
  inputSize = 'md',
  className = '',
  disabled,
  id,
  ...props
}) => {
  const inputId = id || `input-${Math.random().toString(36).substr(2, 9)}`;

  // Size classes
  const sizeClasses = {
    sm: 'px-3 py-1.5 text-sm',
    md: 'px-4 py-2.5 text-base',
    lg: 'px-4 py-3 text-lg',
  };

  // Base input classes
  const baseClasses = 'input w-full';

  // State classes
  const stateClasses = error
    ? 'border-error focus:border-error focus:ring-red-100'
    : 'border-border-medium focus:border-ivy-green focus:ring-ivy-green-50';

  // Width classes
  const widthClasses = fullWidth ? 'w-full' : '';

  // Icon padding
  const iconPaddingClasses = leftIcon ? 'pl-10' : rightIcon ? 'pr-10' : '';

  const inputClasses = `
    ${baseClasses}
    ${sizeClasses[inputSize]}
    ${stateClasses}
    ${iconPaddingClasses}
    ${className}
  `.trim().replace(/\s+/g, ' ');

  return (
    <div className={`flex flex-col gap-1.5 ${widthClasses}`}>
      {/* Label */}
      {label && (
        <label
          htmlFor={inputId}
          className="text-sm font-medium text-gray-700"
        >
          {label}
        </label>
      )}

      {/* Input with icons */}
      <div className="relative">
        {/* Left icon */}
        {leftIcon && (
          <div className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400">
            {leftIcon}
          </div>
        )}

        {/* Input field */}
        <input
          id={inputId}
          className={inputClasses}
          disabled={disabled}
          {...props}
        />

        {/* Right icon */}
        {rightIcon && (
          <div className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400">
            {rightIcon}
          </div>
        )}
      </div>

      {/* Helper text or error */}
      {error ? (
        <p className="text-xs text-error">{error}</p>
      ) : helperText ? (
        <p className="text-xs text-gray-500">{helperText}</p>
      ) : null}
    </div>
  );
};

export default Input;
