'use client';

/**
 * GamePlan Agent Page
 *
 * Strategic roadmap and multi-year planning interface.
 * Demonstrates Phase 3 components in action.
 *
 * Features:
 * - Multi-year roadmap
 * - Year-by-year plans
 * - Milestone tracking
 * - Resource allocation
 * - Timeline visualization
 */

import { useState } from 'react';
import { useStudent } from '@/lib/context';
import {
  Card,
  CardHeader,
  CardBody,
  Badge,
  Button,
  Skeleton,
} from '@/components/primitives';
import {
  Timeline,
  MilestoneCard,
  ResourceAllocationChart,
  YearPlanCard,
  TimelineEvent,
  Milestone,
  ResourceCategory,
  YearPlan,
} from '@/components/agent-ui';

export default function GamePlanPage() {
  const { student, loading } = useStudent();
  const [activeTab, setActiveTab] = useState<'roadmap' | 'milestones' | 'resources'>('roadmap');

  // Sample timeline events
  const sampleEvents: TimelineEvent[] = [
    {
      id: '1',
      title: 'Complete SAT Prep Course',
      description: 'Finish 8-week SAT preparation program with practice tests',
      date: '2024-12-15',
      status: 'in-progress',
      category: 'Academic',
      priority: 'high',
    },
    {
      id: '2',
      title: 'Launch School Coding Club',
      description: 'Found and establish weekly coding club meetings',
      date: '2025-01-10',
      status: 'upcoming',
      category: 'Leadership',
      priority: 'high',
    },
    {
      id: '3',
      title: 'Submit Science Fair Project',
      description: 'Complete and submit project to regional science fair',
      date: '2025-02-01',
      status: 'upcoming',
      category: 'Awards',
      priority: 'medium',
    },
    {
      id: '4',
      title: 'Volunteer Program Milestone',
      description: 'Reach 100 hours of community service',
      date: '2025-03-15',
      status: 'upcoming',
      category: 'Extracurricular',
      priority: 'medium',
    },
  ];

  // Sample milestones
  const sampleMilestones: Milestone[] = [
    {
      id: '1',
      title: 'SAT Target Score Achievement',
      description: 'Achieve target SAT score of 1500+',
      deadline: '2025-06-15',
      status: 'in-progress',
      priority: 'high',
      category: 'Academic',
      progress: 65,
      tasks: [
        { id: 't1', title: 'Complete math section practice', completed: true },
        { id: 't2', title: 'Reading comprehension drills', completed: true },
        { id: 't3', title: 'Take 3 full practice tests', completed: false },
        { id: 't4', title: 'Essay writing practice', completed: false },
      ],
    },
    {
      id: '2',
      title: 'Leadership Position Secured',
      description: 'Obtain leadership role in 2 clubs/organizations',
      deadline: '2025-09-01',
      status: 'in-progress',
      priority: 'high',
      category: 'Leadership',
      progress: 50,
      tasks: [
        { id: 't5', title: 'Run for Student Council', completed: true },
        { id: 't6', title: 'Apply for Club President', completed: false },
        { id: 't7', title: 'Prepare campaign materials', completed: false },
      ],
    },
    {
      id: '3',
      title: 'Summer Program Application',
      description: 'Apply to top 5 summer STEM programs',
      deadline: '2025-02-28',
      status: 'not-started',
      priority: 'medium',
      category: 'Programs',
      progress: 0,
      tasks: [
        { id: 't8', title: 'Research programs', completed: false },
        { id: 't9', title: 'Prepare application essays', completed: false },
        { id: 't10', title: 'Secure recommendations', completed: false },
      ],
    },
  ];

  // Sample resource allocation
  const sampleResources: ResourceCategory[] = [
    { name: 'Academic/Study', hours: 45, color: '#4F46E5' },
    { name: 'Extracurriculars', hours: 20, color: '#8B5CF6' },
    { name: 'Test Prep', hours: 15, color: '#059669' },
    { name: 'Leadership Activities', hours: 10, color: '#F59E0B' },
    { name: 'Passion Projects', hours: 8, color: '#EC4899' },
    { name: 'Sleep & Self-care', hours: 56, color: '#10B981' },
    { name: 'Free Time', hours: 14, color: '#6B7280' },
  ];

  // Sample year plans
  const sampleYearPlans: YearPlan[] = [
    {
      year: 2024,
      grade: 10,
      theme: 'Foundation Building',
      description: 'Establish strong academic foundation and explore interests',
      milestoneCount: 8,
      completedMilestones: 5,
      focus: ['Academics', 'EC Exploration', 'Test Prep Start'],
      goals: [
        { id: 'g1', title: 'Achieve 4.0 GPA', category: 'Academic', completed: true },
        { id: 'g2', title: 'Join 3 clubs', category: 'EC', completed: true },
        { id: 'g3', title: 'Take PSAT', category: 'Testing', completed: false },
      ],
    },
    {
      year: 2025,
      grade: 11,
      theme: 'Leadership & Excellence',
      description: 'Take on leadership roles and achieve academic excellence',
      milestoneCount: 12,
      completedMilestones: 3,
      focus: ['Leadership', 'SAT/ACT', 'AP Exams', 'Awards'],
      goals: [
        { id: 'g4', title: 'Score 1500+ on SAT', category: 'Testing', completed: false },
        { id: 'g5', title: 'Lead 2 organizations', category: 'Leadership', completed: false },
        { id: 'g6', title: 'Win regional competition', category: 'Awards', completed: false },
        { id: 'g7', title: 'Complete 5 AP courses', category: 'Academic', completed: false },
      ],
    },
    {
      year: 2026,
      grade: 12,
      theme: 'College Applications',
      description: 'Focus on college applications and maintaining excellence',
      milestoneCount: 15,
      completedMilestones: 0,
      focus: ['Applications', 'Essays', 'Interviews', 'Final Push'],
      goals: [
        { id: 'g8', title: 'Apply to 12-15 schools', category: 'Applications', completed: false },
        { id: 'g9', title: 'Complete all essays', category: 'Essays', completed: false },
        { id: 'g10', title: 'Submit early applications', category: 'Applications', completed: false },
      ],
    },
  ];

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <Skeleton height="3rem" className="mb-6" />
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <Skeleton height="500px" className="lg:col-span-2" />
          <Skeleton height="500px" />
        </div>
      </div>
    );
  }

  const currentYear = new Date().getFullYear();

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Page Header */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <h1 className="text-3xl font-bold text-gray-900">GamePlan Agent</h1>
          <Badge agentType="gameplan" size="lg">
            GP
          </Badge>
        </div>
        <p className="text-gray-600">
          Your strategic roadmap to college admissions success
        </p>
      </div>

      {/* Tabs */}
      <div className="mb-6 border-b border-border-light">
        <div className="flex gap-6">
          {[
            { id: 'roadmap', label: 'Multi-Year Roadmap' },
            { id: 'milestones', label: 'Active Milestones' },
            { id: 'resources', label: 'Time Allocation' },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`
                pb-3 px-1 text-sm font-medium border-b-2 transition-colors
                ${
                  activeTab === tab.id
                    ? 'border-ivy-green text-ivy-green'
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }
              `}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Tab Content */}
      {activeTab === 'roadmap' && (
        <div className="space-y-8">
          {/* Year Plans */}
          <div>
            <h2 className="text-2xl font-bold text-gray-900 mb-6">3-Year Strategic Plan</h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {sampleYearPlans.map((plan) => (
                <YearPlanCard
                  key={plan.year}
                  plan={plan}
                  isCurrentYear={plan.year === currentYear}
                />
              ))}
            </div>
          </div>

          {/* Timeline */}
          <div>
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Upcoming Milestones</h2>
            <Card variant="default">
              <CardBody>
                <Timeline events={sampleEvents} />
              </CardBody>
            </Card>
          </div>
        </div>
      )}

      {activeTab === 'milestones' && (
        <div className="space-y-6">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h2 className="text-2xl font-bold text-gray-900">Active Milestones</h2>
              <p className="text-gray-600 text-sm mt-1">
                {sampleMilestones.length} milestones in progress
              </p>
            </div>
            <Button variant="primary">Add Milestone</Button>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {sampleMilestones.map((milestone) => (
              <MilestoneCard key={milestone.id} milestone={milestone} />
            ))}
          </div>
        </div>
      )}

      {activeTab === 'resources' && (
        <div className="space-y-6">
          <div className="mb-6">
            <h2 className="text-2xl font-bold text-gray-900">168-Hour Weekly Allocation</h2>
            <p className="text-gray-600 text-sm mt-1">
              How you're spending your time each week
            </p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <ResourceAllocationChart categories={sampleResources} />

            <Card variant="default">
              <CardHeader title="Optimization Tips" />
              <CardBody>
                <div className="space-y-4">
                  <div className="flex items-start gap-3">
                    <div className="flex-shrink-0 w-8 h-8 bg-success-100 rounded-full flex items-center justify-center">
                      <svg className="w-4 h-4 text-success" fill="currentColor" viewBox="0 0 20 20">
                        <path
                          fillRule="evenodd"
                          d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"
                          clipRule="evenodd"
                        />
                      </svg>
                    </div>
                    <div>
                      <p className="font-medium text-gray-900">Good balance</p>
                      <p className="text-sm text-gray-600">
                        Your academic and EC time is well-distributed
                      </p>
                    </div>
                  </div>

                  <div className="flex items-start gap-3">
                    <div className="flex-shrink-0 w-8 h-8 bg-warning-100 rounded-full flex items-center justify-center">
                      <svg className="w-4 h-4 text-warning" fill="currentColor" viewBox="0 0 20 20">
                        <path
                          fillRule="evenodd"
                          d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                          clipRule="evenodd"
                        />
                      </svg>
                    </div>
                    <div>
                      <p className="font-medium text-gray-900">Increase test prep</p>
                      <p className="text-sm text-gray-600">
                        Consider adding 5 more hours for SAT preparation
                      </p>
                    </div>
                  </div>

                  <div className="flex items-start gap-3">
                    <div className="flex-shrink-0 w-8 h-8 bg-info-100 rounded-full flex items-center justify-center">
                      <svg className="w-4 h-4 text-info" fill="currentColor" viewBox="0 0 20 20">
                        <path
                          fillRule="evenodd"
                          d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z"
                          clipRule="evenodd"
                        />
                      </svg>
                    </div>
                    <div>
                      <p className="font-medium text-gray-900">Maintain self-care</p>
                      <p className="text-sm text-gray-600">
                        Great job prioritizing sleep and wellness
                      </p>
                    </div>
                  </div>
                </div>
              </CardBody>
            </Card>
          </div>
        </div>
      )}
    </div>
  );
}
