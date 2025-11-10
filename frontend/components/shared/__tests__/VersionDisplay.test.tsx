/**
 * VersionDisplay Component Tests
 * 
 * Tests for the VersionDisplay component to ensure version is displayed correctly.
 */

import React from 'react';
import { render, screen } from '@testing-library/react';
import { VersionDisplay } from '../VersionDisplay';

// Mock environment variables
const mockEnv = {
  NEXT_PUBLIC_VERSION: '1.0.0-alpha.1',
  NEXT_PUBLIC_APP_NAME: 'IvyLevel',
  NEXT_PUBLIC_ENVIRONMENT: 'development'
};

describe('VersionDisplay', () => {
  beforeEach(() => {
    // Set up environment variables
    process.env = { ...process.env, ...mockEnv };
  });

  it('renders version number', () => {
    render(<VersionDisplay />);
    const versionElement = screen.getByTestId('version-display');
    expect(versionElement).toBeInTheDocument();
    expect(versionElement).toHaveTextContent('1.0.0-alpha.1');
  });

  it('renders with app name when showLabel is true', () => {
    render(<VersionDisplay showLabel={true} />);
    const versionElement = screen.getByTestId('version-display');
    expect(versionElement).toHaveTextContent('IvyLevel');
    expect(versionElement).toHaveTextContent('1.0.0-alpha.1');
  });

  it('renders without app name when showLabel is false', () => {
    render(<VersionDisplay showLabel={false} />);
    const versionElement = screen.getByTestId('version-display');
    expect(versionElement).not.toHaveTextContent('IvyLevel');
    expect(versionElement).toHaveTextContent('1.0.0-alpha.1');
  });

  it('renders minimal variant correctly', () => {
    render(<VersionDisplay variant="minimal" />);
    const versionElement = screen.getByTestId('version-display');
    expect(versionElement).toHaveTextContent('1.0.0-alpha.1');
  });

  it('renders detailed variant with environment indicator', () => {
    render(<VersionDisplay variant="detailed" />);
    const versionElement = screen.getByTestId('version-display');
    expect(versionElement).toHaveTextContent('1.0.0-alpha.1');
    expect(versionElement).toHaveTextContent('DEVELOPMENT');
  });

  it('uses default version when environment variable is not set', () => {
    delete process.env.NEXT_PUBLIC_VERSION;
    render(<VersionDisplay />);
    const versionElement = screen.getByTestId('version-display');
    expect(versionElement).toHaveTextContent('1.0.0-alpha.1');
  });

  it('applies custom className', () => {
    render(<VersionDisplay className="custom-class" />);
    const versionElement = screen.getByTestId('version-display');
    expect(versionElement).toHaveClass('custom-class');
  });
});
