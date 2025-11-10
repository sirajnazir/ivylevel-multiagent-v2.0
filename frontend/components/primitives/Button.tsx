'use client';

/**
 * Button Component
 *
 * Primitive button component with multiple variants and sizes.
 * Part of the 4-layer component architecture (Layer 1: Primitives).
 *
 * Variants:
 * - primary: IvyLevel brand green
 * - secondary: Academic gold
 * - outline: Bordered with transparent background
 * - ghost: No background or border
 * - danger: Error state
 *
 * Sizes: sm, md, lg
 */

import React, { ButtonHTMLAttributes, ReactNode } from 'react';

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  loading?: boolean;
  leftIcon?: ReactNode;
  rightIcon?: ReactNode;
  fullWidth?: boolean;
  children: ReactNode;
}

export const Button: React.FC<ButtonProps> = ({
  variant = 'primary',
  size = 'md',
  loading = false,
  leftIcon,
  rightIcon,
  fullWidth = false,
  disabled,
  className = '',
  children,
  ...props
}) => {
  // Base classes
  const baseClasses = 'btn focus-ring transition-all inline-flex items-center justify-center gap-2 font-medium';

  // Variant classes
  const variantClasses = {
    primary: 'bg-ivy-green text-white hover:bg-ivy-green-dark active:bg-ivy-green-900 shadow-sm',
    secondary: 'bg-academic-gold text-gray-900 hover:bg-academic-gold-dark active:bg-academic-gold-dark shadow-sm',
    outline: 'border-2 border-ivy-green text-ivy-green bg-transparent hover:bg-ivy-green-50 active:bg-ivy-green-100',
    ghost: 'text-ivy-green bg-transparent hover:bg-ivy-green-50 active:bg-ivy-green-100',
    danger: 'bg-error text-white hover:bg-red-600 active:bg-red-700 shadow-sm',
  };

  // Size classes
  const sizeClasses = {
    sm: 'px-3 py-1.5 text-sm rounded-md',
    md: 'px-4 py-2.5 text-base rounded-lg',
    lg: 'px-6 py-3 text-lg rounded-lg',
  };

  // Width classes
  const widthClasses = fullWidth ? 'w-full' : '';

  // Disabled/loading classes
  const stateClasses = (disabled || loading) ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer';

  const classes = `
    ${baseClasses}
    ${variantClasses[variant]}
    ${sizeClasses[size]}
    ${widthClasses}
    ${stateClasses}
    ${className}
  `.trim().replace(/\s+/g, ' ');

  return (
    <button
      className={classes}
      disabled={disabled || loading}
      {...props}
    >
      {loading && (
        <svg
          className="animate-spin h-4 w-4"
          xmlns="http://www.w3.org/2000/svg"
          fill="none"
          viewBox="0 0 24 24"
        >
          <circle
            className="opacity-25"
            cx="12"
            cy="12"
            r="10"
            stroke="currentColor"
            strokeWidth="4"
          />
          <path
            className="opacity-75"
            fill="currentColor"
            d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
          />
        </svg>
      )}
      {!loading && leftIcon && <span className="flex items-center">{leftIcon}</span>}
      <span>{children}</span>
      {!loading && rightIcon && <span className="flex items-center">{rightIcon}</span>}
    </button>
  );
};

export default Button;
