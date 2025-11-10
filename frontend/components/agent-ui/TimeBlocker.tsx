'use client';

/**
 * TimeBlocker Component
 *
 * Time blocking interface for creating and managing focused work sessions.
 * Part of Layer 2: Agent UI Components (Execution)
 *
 * Features:
 * - Quick time block creation
 * - Category-based blocks
 * - Duration presets
 * - Recurring block templates
 * - Block optimization suggestions
 * - Conflict detection
 */

import React, { useState } from 'react';
import { Card, CardHeader, CardBody, Badge, Button, Input } from '../primitives';

export interface TimeBlockTemplate {
  id: string;
  title: string;
  category: string;
  duration: number; // in minutes
  color: string;
  description?: string;
  suggestedTime?: string; // e.g., "morning", "afternoon", "evening"
}

export interface TimeBlockerProps {
  templates?: TimeBlockTemplate[];
  onCreateBlock?: (template: TimeBlockTemplate, startTime: string, dayOfWeek: number) => void;
  onCreateCustomBlock?: (block: Partial<TimeBlockTemplate>) => void;
  suggestedBlocks?: TimeBlockTemplate[];
  totalHoursScheduled?: number;
  className?: string;
}

const DEFAULT_TEMPLATES: TimeBlockTemplate[] = [
  {
    id: 'deep-work',
    title: 'Deep Work Session',
    category: 'Academic',
    duration: 120,
    color: '#4F46E5',
    description: 'Focused study session without distractions',
    suggestedTime: 'morning',
  },
  {
    id: 'test-prep',
    title: 'Test Prep',
    category: 'Test Prep',
    duration: 90,
    color: '#059669',
    description: 'SAT/ACT practice and review',
    suggestedTime: 'afternoon',
  },
  {
    id: 'ec-block',
    title: 'Extracurricular Activity',
    category: 'Extracurricular',
    duration: 60,
    color: '#8B5CF6',
    description: 'Club meetings, sports, or other ECs',
    suggestedTime: 'afternoon',
  },
  {
    id: 'project-time',
    title: 'Passion Project',
    category: 'Passion Project',
    duration: 90,
    color: '#EC4899',
    description: 'Work on personal projects and initiatives',
    suggestedTime: 'evening',
  },
  {
    id: 'reading',
    title: 'Reading Block',
    category: 'Academic',
    duration: 45,
    color: '#4F46E5',
    description: 'Reading for class or personal enrichment',
    suggestedTime: 'evening',
  },
  {
    id: 'exercise',
    title: 'Exercise/Wellness',
    category: 'Self-care',
    duration: 60,
    color: '#06B6D4',
    description: 'Physical activity and wellness',
    suggestedTime: 'morning',
  },
];

const DURATION_PRESETS = [30, 45, 60, 90, 120, 180];

export const TimeBlocker: React.FC<TimeBlockerProps> = ({
  templates = DEFAULT_TEMPLATES,
  onCreateBlock,
  onCreateCustomBlock,
  suggestedBlocks = [],
  totalHoursScheduled = 0,
  className = '',
}) => {
  const [showCustomForm, setShowCustomForm] = useState(false);
  const [customBlock, setCustomBlock] = useState<Partial<TimeBlockTemplate>>({
    title: '',
    category: 'Academic',
    duration: 60,
    color: '#4F46E5',
  });

  const handleCreateCustom = () => {
    if (customBlock.title && customBlock.category && customBlock.duration) {
      onCreateCustomBlock?.(customBlock);
      setCustomBlock({ title: '', category: 'Academic', duration: 60, color: '#4F46E5' });
      setShowCustomForm(false);
    }
  };

  const formatDuration = (minutes: number) => {
    if (minutes < 60) return `${minutes}m`;
    const hours = Math.floor(minutes / 60);
    const mins = minutes % 60;
    return mins > 0 ? `${hours}h ${mins}m` : `${hours}h`;
  };

  const getTimeOfDayIcon = (suggestedTime?: string) => {
    switch (suggestedTime) {
      case 'morning':
        return '🌅';
      case 'afternoon':
        return '☀️';
      case 'evening':
        return '🌙';
      default:
        return '⏰';
    }
  };

  const utilizationPercentage = (totalHoursScheduled / 168) * 100;

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Header Stats */}
      <Card variant="flat">
        <CardBody>
          <div className="grid grid-cols-3 gap-4 text-center">
            <div>
              <div className="text-3xl font-bold text-ivy-green">{totalHoursScheduled}h</div>
              <div className="text-xs text-gray-600">Total Scheduled</div>
            </div>
            <div>
              <div className="text-3xl font-bold text-gray-900">{168 - totalHoursScheduled}h</div>
              <div className="text-xs text-gray-600">Available</div>
            </div>
            <div>
              <div className="text-3xl font-bold text-blue-600">{utilizationPercentage.toFixed(0)}%</div>
              <div className="text-xs text-gray-600">Utilization</div>
            </div>
          </div>
        </CardBody>
      </Card>

      {/* Suggested Blocks */}
      {suggestedBlocks.length > 0 && (
        <Card variant="elevated">
          <CardHeader
            title="Suggested Time Blocks"
            subtitle="AI-recommended blocks based on your goals"
            action={<Badge variant="ivy">Optimized</Badge>}
          />
          <CardBody>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {suggestedBlocks.map((template) => (
                <div
                  key={template.id}
                  className="p-3 border-2 border-ivy-green bg-ivy-green-50 rounded-lg"
                >
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <div className="w-3 h-3 rounded" style={{ backgroundColor: template.color }} />
                      <span className="font-medium text-sm">{template.title}</span>
                    </div>
                    <Badge variant="success" size="sm">
                      Recommended
                    </Badge>
                  </div>
                  <div className="text-xs text-gray-600 mb-2">{template.description}</div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2 text-xs text-gray-600">
                      <span>{getTimeOfDayIcon(template.suggestedTime)}</span>
                      <span>{formatDuration(template.duration)}</span>
                    </div>
                    <Button size="sm" variant="primary" onClick={() => console.log('Add suggested block')}>
                      Add to Schedule
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          </CardBody>
        </Card>
      )}

      {/* Template Library */}
      <Card variant="default">
        <CardHeader
          title="Time Block Templates"
          subtitle="Quick-add common time blocks"
          action={
            <Button size="sm" variant="outline" onClick={() => setShowCustomForm(!showCustomForm)}>
              {showCustomForm ? 'Cancel' : '+ Custom Block'}
            </Button>
          }
        />
        <CardBody>
          {/* Custom Block Form */}
          {showCustomForm && (
            <div className="mb-6 p-4 bg-gray-50 rounded-lg space-y-4">
              <h4 className="font-semibold text-sm text-gray-900">Create Custom Time Block</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <Input
                  label="Block Title"
                  value={customBlock.title || ''}
                  onChange={(e) => setCustomBlock({ ...customBlock, title: e.target.value })}
                  placeholder="e.g., College Essay Writing"
                />
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Category</label>
                  <select
                    value={customBlock.category || 'Academic'}
                    onChange={(e) => setCustomBlock({ ...customBlock, category: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-ivy-green focus:border-transparent"
                  >
                    <option value="Academic">Academic</option>
                    <option value="Test Prep">Test Prep</option>
                    <option value="Extracurricular">Extracurricular</option>
                    <option value="Leadership">Leadership</option>
                    <option value="Passion Project">Passion Project</option>
                    <option value="Self-care">Self-care</option>
                    <option value="Other">Other</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Duration</label>
                  <div className="flex gap-2">
                    {DURATION_PRESETS.map((duration) => (
                      <button
                        key={duration}
                        type="button"
                        onClick={() => setCustomBlock({ ...customBlock, duration })}
                        className={`
                          flex-1 py-2 px-3 text-xs font-medium rounded-md transition-colors
                          ${
                            customBlock.duration === duration
                              ? 'bg-ivy-green text-white'
                              : 'bg-white border border-gray-300 text-gray-700 hover:bg-gray-50'
                          }
                        `}
                      >
                        {formatDuration(duration)}
                      </button>
                    ))}
                  </div>
                </div>
                <Input
                  label="Description (optional)"
                  value={customBlock.description || ''}
                  onChange={(e) => setCustomBlock({ ...customBlock, description: e.target.value })}
                  placeholder="What will you work on?"
                />
              </div>
              <Button variant="primary" fullWidth onClick={handleCreateCustom}>
                Create Time Block
              </Button>
            </div>
          )}

          {/* Templates Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {templates.map((template) => (
              <div
                key={template.id}
                className="p-4 border border-border-light rounded-lg hover:shadow-md transition-shadow cursor-pointer"
              >
                <div className="flex items-start justify-between mb-3">
                  <div className="flex items-center gap-2">
                    <div className="w-4 h-4 rounded" style={{ backgroundColor: template.color }} />
                    <h4 className="font-medium text-sm text-gray-900">{template.title}</h4>
                  </div>
                  <span className="text-xl">{getTimeOfDayIcon(template.suggestedTime)}</span>
                </div>

                <p className="text-xs text-gray-600 mb-3">{template.description}</p>

                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Badge variant="default" size="sm">
                      {template.category}
                    </Badge>
                    <span className="text-xs text-gray-600">{formatDuration(template.duration)}</span>
                  </div>
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => console.log('Quick add:', template.id)}
                  >
                    Quick Add
                  </Button>
                </div>
              </div>
            ))}
          </div>
        </CardBody>
      </Card>

      {/* Tips & Best Practices */}
      <Card variant="flat">
        <CardHeader title="Time Blocking Tips" />
        <CardBody>
          <div className="space-y-3">
            <div className="flex items-start gap-3">
              <div className="flex-shrink-0 w-8 h-8 bg-ivy-green-100 rounded-full flex items-center justify-center">
                <svg className="w-4 h-4 text-ivy-green" fill="currentColor" viewBox="0 0 20 20">
                  <path
                    fillRule="evenodd"
                    d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                    clipRule="evenodd"
                  />
                </svg>
              </div>
              <div>
                <p className="font-medium text-sm text-gray-900">Schedule deep work in the morning</p>
                <p className="text-xs text-gray-600">
                  Your focus and energy are highest in the morning hours
                </p>
              </div>
            </div>

            <div className="flex items-start gap-3">
              <div className="flex-shrink-0 w-8 h-8 bg-ivy-green-100 rounded-full flex items-center justify-center">
                <svg className="w-4 h-4 text-ivy-green" fill="currentColor" viewBox="0 0 20 20">
                  <path
                    fillRule="evenodd"
                    d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                    clipRule="evenodd"
                  />
                </svg>
              </div>
              <div>
                <p className="font-medium text-sm text-gray-900">Include buffer time between blocks</p>
                <p className="text-xs text-gray-600">
                  Add 10-15 minute breaks to prevent burnout and stay flexible
                </p>
              </div>
            </div>

            <div className="flex items-start gap-3">
              <div className="flex-shrink-0 w-8 h-8 bg-ivy-green-100 rounded-full flex items-center justify-center">
                <svg className="w-4 h-4 text-ivy-green" fill="currentColor" viewBox="0 0 20 20">
                  <path
                    fillRule="evenodd"
                    d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                    clipRule="evenodd"
                  />
                </svg>
              </div>
              <div>
                <p className="font-medium text-sm text-gray-900">Batch similar tasks together</p>
                <p className="text-xs text-gray-600">
                  Group related activities to minimize context switching
                </p>
              </div>
            </div>
          </div>
        </CardBody>
      </Card>
    </div>
  );
};

export default TimeBlocker;
