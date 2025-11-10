'use client';

/**
 * VersionDisplay Component
 * 
 * Displays the current application version in the footer.
 * MANDATORY: Must be present on every page per CLAUDE.md Frontend Rule 3.
 * 
 * Version is read from environment variable NEXT_PUBLIC_VERSION
 * which should match the VERSION file in project root.
 */

import React from 'react';

interface VersionDisplayProps {
  className?: string;
  showLabel?: boolean;
  variant?: 'default' | 'minimal' | 'detailed';
}

export const VersionDisplay: React.FC<VersionDisplayProps> = ({
  className = '',
  showLabel = true,
  variant = 'default'
}) => {
  const version = process.env.NEXT_PUBLIC_VERSION || '1.0.0-alpha.1';
  const appName = process.env.NEXT_PUBLIC_APP_NAME || 'IvyLevel';
  const environment = process.env.NEXT_PUBLIC_ENVIRONMENT || 'development';

  const renderContent = () => {
    switch (variant) {
      case 'minimal':
        return <span className="text-xs text-gray-400">{version}</span>;

      case 'detailed':
        return (
          <div className="text-xs text-gray-400 space-y-1">
            <div>
              {showLabel && `${appName} `}
              <span className="font-mono">{version}</span>
            </div>
            {environment !== 'production' && (
              <div className="text-yellow-500 font-semibold">
                {environment.toUpperCase()}
              </div>
            )}
          </div>
        );

      case 'default':
      default:
        return (
          <span className="text-xs text-gray-400">
            {showLabel && `${appName} `}
            <span className="font-mono">{version}</span>
          </span>
        );
    }
  };

  return (
    <div className={`version-display ${className}`} data-testid="version-display">
      {renderContent()}
    </div>
  );
};

// Export as default for easier imports
export default VersionDisplay;
