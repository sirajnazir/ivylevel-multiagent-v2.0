'use client';

/**
 * CheckInForm Component
 *
 * Weekly check-in form for students to reflect on progress.
 * Part of Layer 2: Agent UI Components (Execution)
 *
 * Features:
 * - Weekly reflection questions
 * - Goal progress tracking
 * - Mood/energy assessment
 * - Challenges and wins logging
 * - Next week planning
 * - Multi-step form flow
 */

import React, { useState } from 'react';
import { Card, CardHeader, CardBody, CardFooter, Badge, Button, Input } from '../primitives';
import { ProgressBar } from './ProgressBar';

export interface CheckInData {
  weekOf: string; // ISO date string (Monday of the week)
  mood: 1 | 2 | 3 | 4 | 5; // 1 = Very Low, 5 = Excellent
  energy: 1 | 2 | 3 | 4 | 5;
  hoursWorked: number;
  goalsCompleted: number;
  goalsPlanned: number;
  wins: string[];
  challenges: string[];
  lessonsLearned: string;
  nextWeekFocus: string;
  needsSupport: boolean;
  supportNeeded?: string;
}

export interface CheckInFormProps {
  initialData?: Partial<CheckInData>;
  onSubmit?: (data: CheckInData) => void;
  onCancel?: () => void;
  weekOf?: string;
  className?: string;
}

const MOOD_LABELS = ['Very Low', 'Low', 'Okay', 'Good', 'Excellent'];
const ENERGY_LABELS = ['Exhausted', 'Tired', 'Moderate', 'Energized', 'Peak'];

export const CheckInForm: React.FC<CheckInFormProps> = ({
  initialData,
  onSubmit,
  onCancel,
  weekOf,
  className = '',
}) => {
  const [currentStep, setCurrentStep] = useState(0);
  const [formData, setFormData] = useState<Partial<CheckInData>>({
    weekOf: weekOf || new Date().toISOString().split('T')[0],
    mood: 3,
    energy: 3,
    hoursWorked: 0,
    goalsCompleted: 0,
    goalsPlanned: 0,
    wins: [''],
    challenges: [''],
    lessonsLearned: '',
    nextWeekFocus: '',
    needsSupport: false,
    ...initialData,
  });

  const updateField = <K extends keyof CheckInData>(field: K, value: CheckInData[K]) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
  };

  const addItem = (field: 'wins' | 'challenges') => {
    const current = formData[field] || [''];
    updateField(field, [...current, ''] as any);
  };

  const updateItem = (field: 'wins' | 'challenges', index: number, value: string) => {
    const current = formData[field] || [''];
    const updated = [...current];
    updated[index] = value;
    updateField(field, updated as any);
  };

  const removeItem = (field: 'wins' | 'challenges', index: number) => {
    const current = formData[field] || [''];
    if (current.length > 1) {
      updateField(field, current.filter((_, i) => i !== index) as any);
    }
  };

  const handleNext = () => {
    if (currentStep < steps.length - 1) {
      setCurrentStep(currentStep + 1);
    }
  };

  const handleBack = () => {
    if (currentStep > 0) {
      setCurrentStep(currentStep - 1);
    }
  };

  const handleSubmit = () => {
    const cleanedData: CheckInData = {
      ...formData,
      wins: formData.wins?.filter((w) => w.trim()) || [],
      challenges: formData.challenges?.filter((c) => c.trim()) || [],
    } as CheckInData;

    onSubmit?.(cleanedData);
  };

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' });
  };

  const steps = [
    {
      title: 'Mood & Energy',
      content: (
        <div className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-3">
              How was your mood this week?
            </label>
            <div className="flex gap-2">
              {[1, 2, 3, 4, 5].map((value) => (
                <button
                  key={value}
                  type="button"
                  onClick={() => updateField('mood', value as any)}
                  className={`
                    flex-1 p-4 rounded-lg border-2 transition-all
                    ${
                      formData.mood === value
                        ? 'border-ivy-green bg-ivy-green-50'
                        : 'border-gray-200 hover:border-gray-300'
                    }
                  `}
                >
                  <div className="text-2xl mb-1">
                    {value === 1 && '😔'}
                    {value === 2 && '😕'}
                    {value === 3 && '😐'}
                    {value === 4 && '😊'}
                    {value === 5 && '😄'}
                  </div>
                  <div className="text-xs text-gray-600">{MOOD_LABELS[value - 1]}</div>
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-3">
              How was your energy level this week?
            </label>
            <div className="flex gap-2">
              {[1, 2, 3, 4, 5].map((value) => (
                <button
                  key={value}
                  type="button"
                  onClick={() => updateField('energy', value as any)}
                  className={`
                    flex-1 p-4 rounded-lg border-2 transition-all
                    ${
                      formData.energy === value
                        ? 'border-ivy-green bg-ivy-green-50'
                        : 'border-gray-200 hover:border-gray-300'
                    }
                  `}
                >
                  <div className="text-2xl mb-1">
                    {value === 1 && '🔋'}
                    {value === 2 && '🪫'}
                    {value === 3 && '⚡'}
                    {value === 4 && '⚡⚡'}
                    {value === 5 && '⚡⚡⚡'}
                  </div>
                  <div className="text-xs text-gray-600">{ENERGY_LABELS[value - 1]}</div>
                </button>
              ))}
            </div>
          </div>
        </div>
      ),
    },
    {
      title: 'Progress Tracking',
      content: (
        <div className="space-y-6">
          <Input
            type="number"
            label="Hours worked on college prep this week"
            value={formData.hoursWorked?.toString() || ''}
            onChange={(e) => updateField('hoursWorked', parseFloat(e.target.value) || 0)}
            min={0}
            max={168}
            helperText="Include academics, test prep, extracurriculars, etc."
          />

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Goals Completion</label>
            <div className="grid grid-cols-2 gap-4">
              <Input
                type="number"
                label="Goals Completed"
                value={formData.goalsCompleted?.toString() || ''}
                onChange={(e) => updateField('goalsCompleted', parseInt(e.target.value) || 0)}
                min={0}
              />
              <Input
                type="number"
                label="Goals Planned"
                value={formData.goalsPlanned?.toString() || ''}
                onChange={(e) => updateField('goalsPlanned', parseInt(e.target.value) || 0)}
                min={0}
              />
            </div>
            {formData.goalsPlanned! > 0 && (
              <div className="mt-3">
                <ProgressBar
                  value={formData.goalsCompleted || 0}
                  max={formData.goalsPlanned || 1}
                  variant="ivy"
                  showLabel
                  label="Goal Completion Rate"
                />
              </div>
            )}
          </div>
        </div>
      ),
    },
    {
      title: 'Wins & Challenges',
      content: (
        <div className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              What were your wins this week?
            </label>
            <div className="space-y-2">
              {formData.wins?.map((win, index) => (
                <div key={index} className="flex gap-2">
                  <Input
                    value={win}
                    onChange={(e) => updateItem('wins', index, e.target.value)}
                    placeholder="Describe a win or achievement"
                    className="flex-1"
                  />
                  {formData.wins!.length > 1 && (
                    <Button variant="ghost" size="sm" onClick={() => removeItem('wins', index)}>
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                      </svg>
                    </Button>
                  )}
                </div>
              ))}
              <Button variant="outline" size="sm" onClick={() => addItem('wins')}>
                + Add Another Win
              </Button>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              What challenges did you face?
            </label>
            <div className="space-y-2">
              {formData.challenges?.map((challenge, index) => (
                <div key={index} className="flex gap-2">
                  <Input
                    value={challenge}
                    onChange={(e) => updateItem('challenges', index, e.target.value)}
                    placeholder="Describe a challenge or obstacle"
                    className="flex-1"
                  />
                  {formData.challenges!.length > 1 && (
                    <Button variant="ghost" size="sm" onClick={() => removeItem('challenges', index)}>
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                      </svg>
                    </Button>
                  )}
                </div>
              ))}
              <Button variant="outline" size="sm" onClick={() => addItem('challenges')}>
                + Add Another Challenge
              </Button>
            </div>
          </div>
        </div>
      ),
    },
    {
      title: 'Reflection & Planning',
      content: (
        <div className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              What did you learn this week?
            </label>
            <textarea
              value={formData.lessonsLearned || ''}
              onChange={(e) => updateField('lessonsLearned', e.target.value)}
              rows={4}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-ivy-green focus:border-transparent"
              placeholder="Reflect on lessons learned, insights gained, or realizations..."
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              What's your main focus for next week?
            </label>
            <textarea
              value={formData.nextWeekFocus || ''}
              onChange={(e) => updateField('nextWeekFocus', e.target.value)}
              rows={3}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-ivy-green focus:border-transparent"
              placeholder="Set your intention and priorities for the upcoming week..."
            />
          </div>

          <div>
            <label className="flex items-center gap-2">
              <input
                type="checkbox"
                checked={formData.needsSupport || false}
                onChange={(e) => updateField('needsSupport', e.target.checked)}
                className="w-4 h-4 text-ivy-green border-gray-300 rounded focus:ring-ivy-green"
              />
              <span className="text-sm font-medium text-gray-700">I need support from my coach</span>
            </label>

            {formData.needsSupport && (
              <div className="mt-3">
                <textarea
                  value={formData.supportNeeded || ''}
                  onChange={(e) => updateField('supportNeeded', e.target.value)}
                  rows={3}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-ivy-green focus:border-transparent"
                  placeholder="What kind of support do you need?"
                />
              </div>
            )}
          </div>
        </div>
      ),
    },
  ];

  const completionPercentage = ((formData.goalsCompleted || 0) / (formData.goalsPlanned || 1)) * 100;

  return (
    <Card variant="elevated" className={className}>
      <CardHeader
        title={`Weekly Check-In`}
        subtitle={`Week of ${formatDate(formData.weekOf || '')}`}
        action={
          <Badge variant="ivy">
            Step {currentStep + 1} of {steps.length}
          </Badge>
        }
      />

      <CardBody>
        {/* Progress Indicator */}
        <div className="mb-6">
          <div className="flex items-center justify-between mb-2">
            {steps.map((step, index) => (
              <div key={index} className="flex items-center flex-1">
                <div
                  className={`
                    w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium
                    ${
                      index === currentStep
                        ? 'bg-ivy-green text-white'
                        : index < currentStep
                        ? 'bg-success text-white'
                        : 'bg-gray-200 text-gray-600'
                    }
                  `}
                >
                  {index < currentStep ? (
                    <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                      <path
                        fillRule="evenodd"
                        d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"
                        clipRule="evenodd"
                      />
                    </svg>
                  ) : (
                    index + 1
                  )}
                </div>
                {index < steps.length - 1 && (
                  <div
                    className={`h-0.5 flex-1 mx-2 ${index < currentStep ? 'bg-success' : 'bg-gray-200'}`}
                  />
                )}
              </div>
            ))}
          </div>
          <div className="text-center">
            <h3 className="text-lg font-semibold text-gray-900">{steps[currentStep].title}</h3>
          </div>
        </div>

        {/* Step Content */}
        <div className="min-h-[400px]">{steps[currentStep].content}</div>
      </CardBody>

      <CardFooter className="flex items-center justify-between">
        <Button variant="outline" onClick={currentStep === 0 ? onCancel : handleBack} disabled={!onCancel && currentStep === 0}>
          {currentStep === 0 ? 'Cancel' : '← Back'}
        </Button>

        <Button variant="primary" onClick={currentStep === steps.length - 1 ? handleSubmit : handleNext}>
          {currentStep === steps.length - 1 ? 'Submit Check-In' : 'Next →'}
        </Button>
      </CardFooter>
    </Card>
  );
};

export default CheckInForm;
