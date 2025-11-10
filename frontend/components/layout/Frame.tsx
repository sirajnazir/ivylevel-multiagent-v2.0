/**
 * Frame Component
 *
 * Wrapper component for consistent page layout:
 * - Includes UnifiedHeader
 * - Main content area with padding
 * - Optional sidebar
 * - Optional footer
 * - Responsive design
 *
 * File: frontend/components/layout/Frame.tsx
 * Version: 1.0
 * Date: January 9, 2025
 */

'use client';

import React from 'react';
import { UnifiedHeader } from './UnifiedHeader';

// ===== Types =====

export interface FrameProps {
  children: React.ReactNode;
  showHeader?: boolean;
  showFooter?: boolean;
  sidebar?: React.ReactNode;
  maxWidth?: 'sm' | 'md' | 'lg' | 'xl' | '2xl' | '7xl' | 'full';
  className?: string;
}

// ===== Max Width Configuration =====

const MAX_WIDTH_CLASSES = {
  sm: 'max-w-sm',
  md: 'max-w-md',
  lg: 'max-w-lg',
  xl: 'max-w-xl',
  '2xl': 'max-w-2xl',
  '7xl': 'max-w-7xl',
  full: 'max-w-full',
};

// ===== Footer Component =====

function Footer() {
  return (
    <footer className="bg-white dark:bg-gray-900 border-t border-gray-200 dark:border-gray-800 mt-auto">
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          {/* Company */}
          <div>
            <h3 className="text-sm font-semibold text-gray-900 dark:text-white mb-4">
              IvyLevel
            </h3>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              AI-powered college admissions coaching platform
            </p>
          </div>

          {/* Product */}
          <div>
            <h3 className="text-sm font-semibold text-gray-900 dark:text-white mb-4">
              Product
            </h3>
            <ul className="space-y-2">
              <li>
                <a href="/features" className="text-sm text-gray-600 dark:text-gray-400 hover:text-blue-600 dark:hover:text-blue-400">
                  Features
                </a>
              </li>
              <li>
                <a href="/pricing" className="text-sm text-gray-600 dark:text-gray-400 hover:text-blue-600 dark:hover:text-blue-400">
                  Pricing
                </a>
              </li>
              <li>
                <a href="/about" className="text-sm text-gray-600 dark:text-gray-400 hover:text-blue-600 dark:hover:text-blue-400">
                  About Us
                </a>
              </li>
            </ul>
          </div>

          {/* Resources */}
          <div>
            <h3 className="text-sm font-semibold text-gray-900 dark:text-white mb-4">
              Resources
            </h3>
            <ul className="space-y-2">
              <li>
                <a href="/help" className="text-sm text-gray-600 dark:text-gray-400 hover:text-blue-600 dark:hover:text-blue-400">
                  Help Center
                </a>
              </li>
              <li>
                <a href="/docs" className="text-sm text-gray-600 dark:text-gray-400 hover:text-blue-600 dark:hover:text-blue-400">
                  Documentation
                </a>
              </li>
              <li>
                <a href="/blog" className="text-sm text-gray-600 dark:text-gray-400 hover:text-blue-600 dark:hover:text-blue-400">
                  Blog
                </a>
              </li>
            </ul>
          </div>

          {/* Legal */}
          <div>
            <h3 className="text-sm font-semibold text-gray-900 dark:text-white mb-4">
              Legal
            </h3>
            <ul className="space-y-2">
              <li>
                <a href="/privacy" className="text-sm text-gray-600 dark:text-gray-400 hover:text-blue-600 dark:hover:text-blue-400">
                  Privacy Policy
                </a>
              </li>
              <li>
                <a href="/terms" className="text-sm text-gray-600 dark:text-gray-400 hover:text-blue-600 dark:hover:text-blue-400">
                  Terms of Service
                </a>
              </li>
              <li>
                <a href="/contact" className="text-sm text-gray-600 dark:text-gray-400 hover:text-blue-600 dark:hover:text-blue-400">
                  Contact
                </a>
              </li>
            </ul>
          </div>
        </div>

        <div className="border-t border-gray-200 dark:border-gray-800 mt-8 pt-8 text-center">
          <p className="text-sm text-gray-600 dark:text-gray-400">
            © {new Date().getFullYear()} IvyLevel. All rights reserved.
          </p>
        </div>
      </div>
    </footer>
  );
}

// ===== Main Component =====

export function Frame({
  children,
  showHeader = true,
  showFooter = false,
  sidebar,
  maxWidth = '7xl',
  className = '',
}: FrameProps) {
  return (
    <div className="min-h-screen flex flex-col bg-gray-50 dark:bg-gray-950">
      {/* Header */}
      {showHeader && <UnifiedHeader />}

      {/* Main Content */}
      <main className={`flex-1 ${className}`}>
        {sidebar ? (
          // With Sidebar Layout
          <div className="flex h-full">
            {/* Sidebar */}
            <aside className="w-64 bg-white dark:bg-gray-900 border-r border-gray-200 dark:border-gray-800 overflow-y-auto">
              {sidebar}
            </aside>

            {/* Content */}
            <div className="flex-1 overflow-y-auto">
              <div className={`${MAX_WIDTH_CLASSES[maxWidth]} mx-auto px-4 py-6`}>
                {children}
              </div>
            </div>
          </div>
        ) : (
          // Without Sidebar Layout
          <div className={`${MAX_WIDTH_CLASSES[maxWidth]} mx-auto px-4 py-6`}>
            {children}
          </div>
        )}
      </main>

      {/* Footer */}
      {showFooter && <Footer />}
    </div>
  );
}

// ===== Simplified Frame (No Header/Footer) =====

export function SimpleFrame({ children, maxWidth = '7xl' }: { children: React.ReactNode; maxWidth?: FrameProps['maxWidth'] }) {
  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-950">
      <div className={`${MAX_WIDTH_CLASSES[maxWidth]} mx-auto px-4 py-6`}>
        {children}
      </div>
    </div>
  );
}
