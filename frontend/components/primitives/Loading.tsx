'use client';

/**
 * Loading Component
 *
 * Primitive loading component with multiple variants.
 * Part of the 4-layer component architecture (Layer 1: Primitives).
 *
 * Variants:
 * - spinner: Circular spinner
 * - dots: Three bouncing dots
 * - pulse: Pulsing circle
 * - skeleton: Content placeholder
 */

import React, { HTMLAttributes } from 'react';

export interface LoadingProps extends HTMLAttributes<HTMLDivElement> {
  variant?: 'spinner' | 'dots' | 'pulse' | 'skeleton';
  size?: 'sm' | 'md' | 'lg';
  color?: 'primary' | 'secondary' | 'white';
  text?: string;
}

export const Loading: React.FC<LoadingProps> = ({
  variant = 'spinner',
  size = 'md',
  color = 'primary',
  text,
  className = '',
  ...props
}) => {
  // Size classes
  const sizeClasses = {
    spinner: {
      sm: 'w-4 h-4',
      md: 'w-8 h-8',
      lg: 'w-12 h-12',
    },
    dots: {
      sm: 'w-1.5 h-1.5',
      md: 'w-2.5 h-2.5',
      lg: 'w-3.5 h-3.5',
    },
    pulse: {
      sm: 'w-8 h-8',
      md: 'w-12 h-12',
      lg: 'w-16 h-16',
    },
  };

  // Color classes
  const colorClasses = {
    primary: 'text-ivy-green',
    secondary: 'text-academic-gold',
    white: 'text-white',
  };

  const renderSpinner = () => (
    <svg
      className={`animate-spin ${sizeClasses.spinner[size]} ${colorClasses[color]}`}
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
  );

  const renderDots = () => (
    <div className="flex items-center gap-1">
      {[0, 1, 2].map((i) => (
        <div
          key={i}
          className={`${sizeClasses.dots[size]} rounded-full bg-current ${colorClasses[color]} animate-bounce`}
          style={{
            animationDelay: `${i * 0.15}s`,
            animationDuration: '0.6s',
          }}
        />
      ))}
    </div>
  );

  const renderPulse = () => (
    <div className={`${sizeClasses.pulse[size]} relative`}>
      <div className={`absolute inset-0 rounded-full bg-current ${colorClasses[color]} opacity-75 animate-ping`} />
      <div className={`relative rounded-full bg-current ${colorClasses[color]} w-full h-full`} />
    </div>
  );

  const renderContent = () => {
    switch (variant) {
      case 'spinner':
        return renderSpinner();
      case 'dots':
        return renderDots();
      case 'pulse':
        return renderPulse();
      default:
        return renderSpinner();
    }
  };

  return (
    <div className={`flex flex-col items-center justify-center gap-3 ${className}`} {...props}>
      {renderContent()}
      {text && (
        <p className="text-sm text-gray-600 font-medium">{text}</p>
      )}
    </div>
  );
};

/**
 * Skeleton Component
 *
 * Content placeholder for loading states
 */
export interface SkeletonProps extends HTMLAttributes<HTMLDivElement> {
  width?: string | number;
  height?: string | number;
  circle?: boolean;
  count?: number;
}

export const Skeleton: React.FC<SkeletonProps> = ({
  width,
  height = '1rem',
  circle = false,
  count = 1,
  className = '',
  ...props
}) => {
  const baseClasses = 'animate-pulse bg-gray-200';
  const shapeClasses = circle ? 'rounded-full' : 'rounded';

  const style: React.CSSProperties = {
    width: width || (circle ? height : '100%'),
    height,
  };

  if (count === 1) {
    return (
      <div
        className={`${baseClasses} ${shapeClasses} ${className}`}
        style={style}
        {...props}
      />
    );
  }

  return (
    <div className={`flex flex-col gap-2 ${className}`}>
      {Array.from({ length: count }).map((_, i) => (
        <div
          key={i}
          className={`${baseClasses} ${shapeClasses}`}
          style={style}
          {...props}
        />
      ))}
    </div>
  );
};

/**
 * Full Page Loading
 *
 * Centered loading indicator for full page loads
 */
export interface FullPageLoadingProps {
  text?: string;
}

export const FullPageLoading: React.FC<FullPageLoadingProps> = ({ text = 'Loading...' }) => {
  return (
    <div className="fixed inset-0 flex items-center justify-center bg-surface">
      <Loading variant="spinner" size="lg" text={text} />
    </div>
  );
};

export default Loading;
