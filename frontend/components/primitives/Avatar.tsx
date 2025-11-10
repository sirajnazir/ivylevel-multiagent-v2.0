'use client';

/**
 * Avatar Component
 *
 * Primitive avatar component for user and agent representations.
 * Part of the 4-layer component architecture (Layer 1: Primitives).
 *
 * Features:
 * - Image avatar
 * - Initials fallback
 * - Icon support
 * - Status indicator
 * - Multiple sizes
 */

import React, { HTMLAttributes, ReactNode, useState } from 'react';

export interface AvatarProps extends HTMLAttributes<HTMLDivElement> {
  src?: string;
  alt?: string;
  initials?: string;
  icon?: ReactNode;
  size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl' | '2xl';
  status?: 'online' | 'offline' | 'busy' | 'away';
  shape?: 'circle' | 'square';
}

export const Avatar: React.FC<AvatarProps> = ({
  src,
  alt,
  initials,
  icon,
  size = 'md',
  status,
  shape = 'circle',
  className = '',
  ...props
}) => {
  const [imageError, setImageError] = useState(false);

  // Size classes
  const sizeClasses = {
    xs: 'w-6 h-6 text-xs',
    sm: 'w-8 h-8 text-sm',
    md: 'w-10 h-10 text-base',
    lg: 'w-12 h-12 text-lg',
    xl: 'w-16 h-16 text-xl',
    '2xl': 'w-24 h-24 text-3xl',
  };

  // Status dot size
  const statusSizeClasses = {
    xs: 'w-1.5 h-1.5',
    sm: 'w-2 h-2',
    md: 'w-2.5 h-2.5',
    lg: 'w-3 h-3',
    xl: 'w-4 h-4',
    '2xl': 'w-5 h-5',
  };

  // Status colors
  const statusColors = {
    online: 'bg-green-500',
    offline: 'bg-gray-400',
    busy: 'bg-red-500',
    away: 'bg-yellow-500',
  };

  // Shape classes
  const shapeClasses = shape === 'circle' ? 'rounded-full' : 'rounded-lg';

  // Base classes
  const baseClasses = 'relative inline-flex items-center justify-center overflow-hidden bg-ivy-green-100 text-ivy-green-900 font-semibold';

  const classes = `
    ${baseClasses}
    ${sizeClasses[size]}
    ${shapeClasses}
    ${className}
  `.trim().replace(/\s+/g, ' ');

  // Render content
  const renderContent = () => {
    // Try to show image first
    if (src && !imageError) {
      return (
        <img
          src={src}
          alt={alt || 'Avatar'}
          className="w-full h-full object-cover"
          onError={() => setImageError(true)}
        />
      );
    }

    // Then icon
    if (icon) {
      return <div className="flex items-center justify-center">{icon}</div>;
    }

    // Then initials
    if (initials) {
      return <span>{initials.slice(0, 2).toUpperCase()}</span>;
    }

    // Fallback to generic icon
    return (
      <svg
        className="w-3/4 h-3/4 text-gray-400"
        fill="currentColor"
        viewBox="0 0 20 20"
        xmlns="http://www.w3.org/2000/svg"
      >
        <path
          fillRule="evenodd"
          d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z"
          clipRule="evenodd"
        />
      </svg>
    );
  };

  return (
    <div className={classes} {...props}>
      {renderContent()}

      {/* Status indicator */}
      {status && (
        <span
          className={`absolute bottom-0 right-0 block ${statusSizeClasses[size]} ${statusColors[status]} rounded-full ring-2 ring-white`}
        />
      )}
    </div>
  );
};

/**
 * Avatar Group Component
 *
 * For displaying multiple avatars in a stack
 */
export interface AvatarGroupProps extends HTMLAttributes<HTMLDivElement> {
  children: ReactNode;
  max?: number;
  size?: AvatarProps['size'];
}

export const AvatarGroup: React.FC<AvatarGroupProps> = ({
  children,
  max = 5,
  size = 'md',
  className = '',
  ...props
}) => {
  const childrenArray = React.Children.toArray(children);
  const displayedChildren = max ? childrenArray.slice(0, max) : childrenArray;
  const remaining = childrenArray.length - displayedChildren.length;

  return (
    <div className={`flex items-center -space-x-2 ${className}`} {...props}>
      {displayedChildren}
      {remaining > 0 && (
        <Avatar
          size={size}
          initials={`+${remaining}`}
          className="bg-gray-200 text-gray-700"
        />
      )}
    </div>
  );
};

export default Avatar;
