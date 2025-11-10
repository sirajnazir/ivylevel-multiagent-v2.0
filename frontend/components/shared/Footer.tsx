'use client';

/**
 * Footer Component
 * 
 * Application footer with version display.
 * This component should be included in the root layout to appear on all pages.
 */

import React from 'react';
import { VersionDisplay } from './VersionDisplay';

interface FooterProps {
  className?: string;
}

export const Footer: React.FC<FooterProps> = ({ className = '' }) => {
  return (
    <footer className={`w-full border-t border-gray-200 bg-white ${className}`}>
      <div className="container mx-auto px-4 py-6">
        <div className="flex flex-col md:flex-row items-center justify-between gap-4">
          {/* Left side - Version */}
          <div className="flex items-center gap-2">
            <VersionDisplay variant="default" />
          </div>

          {/* Center - Copyright */}
          <div className="text-xs text-gray-500">
            © {new Date().getFullYear()} IvyLevel. All rights reserved.
          </div>

          {/* Right side - Links (placeholder for future) */}
          <div className="flex items-center gap-4 text-xs text-gray-500">
            {/* Add footer links here as needed */}
          </div>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
