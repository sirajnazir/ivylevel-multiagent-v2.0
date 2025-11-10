/**
 * Specialists Page
 *
 * Specialist agent interface with:
 * - Tabbed navigation (Awards, ECs, Programs, Scholarships)
 * - Recommendation cards for each specialist
 * - Direct consultation links
 * - Integration with orchestration system
 *
 * File: frontend/app/specialists/page.tsx
 * Version: 1.0
 * Date: January 9, 2025
 */

'use client';

import React, { useState } from 'react';
import { ProtectedRoute, useAuth } from '@/lib/auth/AuthContext';
import { useOrchestration } from '@/lib/orchestration/useOrchestration';
import { AgentCard } from '@/components/core/AgentAvatar';
import type { AgentId } from '@/components/core/AgentAvatar';
import Link from 'next/link';

type SpecialistTab = 'awards' | 'extracurriculars' | 'programs' | 'scholarships';

interface Recommendation {
  id: string;
  title: string;
  description: string;
  category: string;
  priority: 'high' | 'medium' | 'low';
  deadline?: string;
  actionRequired?: string;
  url?: string;
  tags?: string[];
}

function SpecialistsContent() {
  const { user } = useAuth();
  const { orchestrationStatus } = useOrchestration();
  const [activeTab, setActiveTab] = useState<SpecialistTab>('awards');

  // Sample recommendations for each specialist
  const recommendations: Record<SpecialistTab, Recommendation[]> = {
    awards: [
      {
        id: 'a1',
        title: 'Regeneron Science Talent Search',
        description: 'National STEM competition for high school seniors. Excellent fit for students with research experience.',
        category: 'National Competition',
        priority: 'high',
        deadline: '2026-01-15',
        actionRequired: 'Submit research paper and application',
        url: 'https://www.societyforscience.org/regeneron-sts/',
        tags: ['STEM', 'Research', 'National'],
      },
      {
        id: 'a2',
        title: 'JSHS State Symposium',
        description: 'State-level science symposium with potential to advance to nationals.',
        category: 'State Competition',
        priority: 'high',
        deadline: '2026-02-01',
        tags: ['STEM', 'State', 'Research'],
      },
      {
        id: 'a3',
        title: 'Congressional App Challenge',
        description: 'Create an app for your congressional district. Great for CS students.',
        category: 'National Competition',
        priority: 'medium',
        deadline: '2026-09-15',
        tags: ['Computer Science', 'App Development'],
      },
      {
        id: 'a4',
        title: 'National Merit Scholarship',
        description: 'Based on PSAT/NMSQT scores. Automatic consideration if you qualify.',
        category: 'Scholarship Award',
        priority: 'high',
        tags: ['Academic', 'Test-Based'],
      },
    ],
    extracurriculars: [
      {
        id: 'ec1',
        title: 'Science Club Leadership',
        description: 'Run for president of Science Club to demonstrate leadership in your passion area.',
        category: 'Leadership',
        priority: 'high',
        actionRequired: 'Prepare campaign and platform',
        tags: ['Leadership', 'School Club', 'STEM'],
      },
      {
        id: 'ec2',
        title: 'Start a STEM Outreach Program',
        description: 'Create a program to teach coding or science to elementary school students.',
        category: 'Service Initiative',
        priority: 'high',
        tags: ['Entrepreneurship', 'Service', 'STEM'],
      },
      {
        id: 'ec3',
        title: 'Join Math Team',
        description: 'Competitive math team participation shows academic rigor and teamwork.',
        category: 'Academic Team',
        priority: 'medium',
        tags: ['Math', 'Competition', 'Team'],
      },
      {
        id: 'ec4',
        title: 'Research Internship',
        description: 'Seek a research position at local university or research institute.',
        category: 'Research',
        priority: 'high',
        actionRequired: 'Contact professors, prepare resume',
        tags: ['Research', 'Professional', 'STEM'],
      },
    ],
    programs: [
      {
        id: 'p1',
        title: 'RSI (Research Science Institute)',
        description: 'Prestigious summer research program at MIT. Highly selective.',
        category: 'Summer Program',
        priority: 'high',
        deadline: '2026-01-10',
        url: 'https://www.cee.org/rsi',
        tags: ['Research', 'MIT', 'Selective'],
      },
      {
        id: 'p2',
        title: 'PROMYS',
        description: 'Program in Mathematics for Young Scientists at Boston University.',
        category: 'Summer Program',
        priority: 'high',
        deadline: '2026-02-01',
        tags: ['Math', 'Boston University'],
      },
      {
        id: 'p3',
        title: 'NASA SEES Internship',
        description: 'Virtual internship with NASA. Great for aspiring aerospace engineers.',
        category: 'Internship',
        priority: 'medium',
        deadline: '2026-03-15',
        url: 'https://www.nasa.gov/stem',
        tags: ['NASA', 'Engineering', 'Virtual'],
      },
      {
        id: 'p4',
        title: 'SSP (Summer Science Program)',
        description: 'Hands-on research in astrophysics or biochemistry.',
        category: 'Summer Program',
        priority: 'high',
        deadline: '2026-02-15',
        tags: ['Research', 'Astrophysics', 'Biochemistry'],
      },
    ],
    scholarships: [
      {
        id: 's1',
        title: 'Coca-Cola Scholars Program',
        description: '$20,000 scholarship for high-achieving students with leadership.',
        category: 'Merit Scholarship',
        priority: 'high',
        deadline: '2025-10-31',
        url: 'https://www.coca-colascholarsfoundation.org/',
        tags: ['Merit', 'Leadership', '$20,000'],
      },
      {
        id: 's2',
        title: 'Gates Scholarship',
        description: 'Full-ride scholarship for Pell-eligible minority students.',
        category: 'Full-Ride Scholarship',
        priority: 'high',
        deadline: '2025-09-15',
        tags: ['Full-Ride', 'Minority', 'Pell-Eligible'],
      },
      {
        id: 's3',
        title: 'Dell Scholars Program',
        description: '$20,000 scholarship for students overcoming obstacles.',
        category: 'Merit Scholarship',
        priority: 'high',
        deadline: '2025-12-01',
        tags: ['Merit', 'Financial Need', '$20,000'],
      },
      {
        id: 's4',
        title: 'Jack Kent Cooke Foundation',
        description: 'Up to $40,000 per year for high-achieving students with financial need.',
        category: 'Merit Scholarship',
        priority: 'high',
        deadline: '2025-11-15',
        tags: ['Merit', 'Financial Need', 'Up to $40k/year'],
      },
    ],
  };

  const tabs: Array<{ id: SpecialistTab; label: string; agentId: AgentId; icon: string }> = [
    { id: 'awards', label: 'Awards & Competitions', agentId: 'awards', icon: '🏆' },
    { id: 'extracurriculars', label: 'Extracurriculars', agentId: 'extracurriculars', icon: '🎯' },
    { id: 'programs', label: 'Summer Programs', agentId: 'programs', icon: '🎓' },
    { id: 'scholarships', label: 'Scholarships', agentId: 'scholarships', icon: '💰' },
  ];

  const currentTab = tabs.find(t => t.id === activeTab)!;
  const currentRecommendations = recommendations[activeTab];

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high':
        return 'text-red-600 dark:text-red-400 bg-red-50 dark:bg-red-900/20';
      case 'medium':
        return 'text-yellow-600 dark:text-yellow-400 bg-yellow-50 dark:bg-yellow-900/20';
      case 'low':
        return 'text-green-600 dark:text-green-400 bg-green-50 dark:bg-green-900/20';
      default:
        return 'text-gray-600 dark:text-gray-400 bg-gray-50 dark:bg-gray-900/20';
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="md:flex md:items-center md:justify-between">
            <div className="flex-1 min-w-0">
              <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
                Specialist Recommendations
              </h1>
              <p className="mt-1 text-sm text-gray-600 dark:text-gray-400">
                Personalized opportunities curated by our AI specialists
              </p>
            </div>
            <div className="mt-4 flex md:mt-0 md:ml-4">
              <Link
                href="/orchestration"
                className="inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
              >
                Chat with Specialists
              </Link>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Specialist Agent Cards */}
        <div className="mb-8">
          <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
            Your Specialist Team
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {tabs.map((tab) => {
              const agentStatus = orchestrationStatus?.agents.find((a) => a.id === tab.agentId);

              return (
                <Link key={tab.id} href="/orchestration">
                  <AgentCard
                    agentId={tab.agentId}
                    status={agentStatus?.status || 'idle'}
                    progress={agentStatus?.progress}
                    active={orchestrationStatus?.current_agent === tab.agentId}
                  />
                </Link>
              );
            })}
          </div>
        </div>

        {/* Tabs */}
        <div className="mb-6">
          <div className="border-b border-gray-200 dark:border-gray-700">
            <nav className="-mb-px flex space-x-8" aria-label="Tabs">
              {tabs.map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`
                    whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm transition-colors
                    ${
                      activeTab === tab.id
                        ? 'border-blue-500 text-blue-600 dark:text-blue-400'
                        : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300 dark:text-gray-400 dark:hover:text-gray-300'
                    }
                  `}
                >
                  <span className="mr-2">{tab.icon}</span>
                  {tab.label}
                </button>
              ))}
            </nav>
          </div>
        </div>

        {/* Tab Content - Recommendations */}
        <div>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold text-gray-900 dark:text-white">
              {currentTab.label}
            </h2>
            <span className="text-sm text-gray-600 dark:text-gray-400">
              {currentRecommendations.length} recommendations
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {currentRecommendations.map((rec) => (
              <div
                key={rec.id}
                className="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6 hover:border-blue-500 dark:hover:border-blue-400 transition-colors"
              >
                {/* Header */}
                <div className="flex items-start justify-between mb-3">
                  <div className="flex-1">
                    <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-1">
                      {rec.title}
                    </h3>
                    <span className="text-sm text-gray-600 dark:text-gray-400">
                      {rec.category}
                    </span>
                  </div>
                  <span
                    className={`
                      px-2 py-1 text-xs font-medium rounded-md capitalize
                      ${getPriorityColor(rec.priority)}
                    `}
                  >
                    {rec.priority}
                  </span>
                </div>

                {/* Description */}
                <p className="text-gray-700 dark:text-gray-300 text-sm mb-4">
                  {rec.description}
                </p>

                {/* Deadline */}
                {rec.deadline && (
                  <div className="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400 mb-3">
                    <svg
                      className="w-4 h-4"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"
                      />
                    </svg>
                    <span>Deadline: {new Date(rec.deadline).toLocaleDateString()}</span>
                  </div>
                )}

                {/* Action Required */}
                {rec.actionRequired && (
                  <div className="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-md p-3 mb-3">
                    <div className="flex items-start gap-2">
                      <svg
                        className="w-4 h-4 text-blue-600 dark:text-blue-400 mt-0.5 flex-shrink-0"
                        fill="currentColor"
                        viewBox="0 0 20 20"
                      >
                        <path
                          fillRule="evenodd"
                          d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z"
                          clipRule="evenodd"
                        />
                      </svg>
                      <div className="flex-1">
                        <div className="text-xs font-medium text-blue-900 dark:text-blue-300 mb-1">
                          Action Required
                        </div>
                        <div className="text-xs text-blue-800 dark:text-blue-400">
                          {rec.actionRequired}
                        </div>
                      </div>
                    </div>
                  </div>
                )}

                {/* Tags */}
                {rec.tags && rec.tags.length > 0 && (
                  <div className="flex flex-wrap gap-2 mb-4">
                    {rec.tags.map((tag) => (
                      <span
                        key={tag}
                        className="px-2 py-1 text-xs font-medium bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 rounded-md"
                      >
                        {tag}
                      </span>
                    ))}
                  </div>
                )}

                {/* Actions */}
                <div className="flex gap-2">
                  {rec.url && (
                    <a
                      href={rec.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex-1 inline-flex items-center justify-center px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm text-sm font-medium text-gray-700 dark:text-gray-300 bg-white dark:bg-gray-800 hover:bg-gray-50 dark:hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                    >
                      <svg
                        className="w-4 h-4 mr-2"
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"
                        />
                      </svg>
                      Visit Website
                    </a>
                  )}
                  <Link
                    href="/orchestration"
                    className="flex-1 inline-flex items-center justify-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                  >
                    Discuss with Agent
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export default function SpecialistsPage() {
  return (
    <ProtectedRoute requiredRoles={['student', 'coach']}>
      <SpecialistsContent />
    </ProtectedRoute>
  );
}
