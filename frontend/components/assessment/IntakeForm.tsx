/**
 * Intake Form Component (v3.2.0 MVA Optimization)
 *
 * Quick 2-3 minute form that pre-populates 6 MVA facts:
 * - Grade Level (P0)
 * - School (P0)
 * - Interests/Passion (P0)
 * - Current Activities (P1)
 * - GPA (P1)
 * - Dream School (P1)
 *
 * Created: 2025-11-17
 * Part of: v3.2.0 MVA Optimization
 */

'use client';

import { useState } from 'react';
import { Card } from '@/components/primitives/Card';
import { Input } from '@/components/primitives/Input';
import { Button } from '@/components/primitives/Button';
import { intakeApi } from '@/lib/api/endpoints';

interface IntakeFormProps {
  studentId: string;
  studentName: string;
  onComplete: (data: IntakeFormData) => void;
  onSkip?: () => void;
}

export interface IntakeFormData {
  student_id: string;
  student_name: string;
  grade: string;
  school_name: string;
  interests: string;
  activities?: string;
  gpa?: number;
  dream_school?: string;
}

export function IntakeForm({
  studentId,
  studentName,
  onComplete,
  onSkip,
}: IntakeFormProps) {
  const [formData, setFormData] = useState<Partial<IntakeFormData>>({
    student_id: studentId,
    student_name: studentName,
    grade: '',
    school_name: '',
    interests: '',
    activities: '',
    gpa: undefined,
    dream_school: '',
  });

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    // Validate P0 (required) fields
    if (!formData.grade || !formData.school_name || !formData.interests) {
      setError('Please complete the first 3 questions (Grade, School, and Interests)');
      return;
    }

    setIsSubmitting(true);

    try {
      const response = await intakeApi.submit(formData as IntakeFormData);

      if (response.success) {
        onComplete(formData as IntakeFormData);
      } else {
        setError('Failed to save your responses. Please try again.');
      }
    } catch (err) {
      console.error('Intake form submission error:', err);
      setError('An error occurred. Please try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const updateField = (field: keyof IntakeFormData, value: string | number) => {
    setFormData((prev) => ({
      ...prev,
      [field]: value,
    }));
  };

  return (
    <Card className="max-w-2xl mx-auto p-8">
      <div className="mb-6">
        <h2 className="text-2xl font-semibold mb-2">
          Welcome to IvyLevel, {studentName}!
        </h2>
        <p className="text-gray-600">
          Let's start with 6 quick questions (2-3 minutes) to understand your background.
          This will help us have a more productive conversation.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* P0 QUESTIONS (Required) */}
        <div className="space-y-4">
          <div className="pb-2 border-b border-gray-200">
            <p className="text-sm font-medium text-gray-500 uppercase tracking-wide">
              Required (3 questions)
            </p>
          </div>

          {/* Question 1: Grade */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              1. What grade are you in? <span className="text-red-500">*</span>
            </label>
            <select
              value={formData.grade}
              onChange={(e) => updateField('grade', e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              required
            >
              <option value="">Select your grade</option>
              <option value="9th">9th Grade (Freshman)</option>
              <option value="10th">10th Grade (Sophomore)</option>
              <option value="11th">11th Grade (Junior)</option>
              <option value="12th">12th Grade (Senior)</option>
            </select>
          </div>

          {/* Question 2: School */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              2. What school do you attend? <span className="text-red-500">*</span>
            </label>
            <Input
              value={formData.school_name}
              onChange={(e) => updateField('school_name', e.target.value)}
              placeholder="E.g., Lincoln High School"
              required
            />
          </div>

          {/* Question 3: Interests */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              3. What are your academic interests and passions? <span className="text-red-500">*</span>
            </label>
            <textarea
              value={formData.interests}
              onChange={(e) => updateField('interests', e.target.value)}
              placeholder="E.g., Computer Science, Math, creative writing, environmental science..."
              rows={3}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
              required
            />
            <p className="mt-1 text-xs text-gray-500">
              What subjects or topics are you most excited about?
            </p>
          </div>
        </div>

        {/* P1 QUESTIONS (Optional but helpful) */}
        <div className="space-y-4">
          <div className="pb-2 border-b border-gray-200">
            <p className="text-sm font-medium text-gray-500 uppercase tracking-wide">
              Optional (but helpful)
            </p>
          </div>

          {/* Question 4: Activities */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              4. What activities or projects are you currently involved in?
            </label>
            <textarea
              value={formData.activities}
              onChange={(e) => updateField('activities', e.target.value)}
              placeholder="E.g., Robotics club, debate team, volunteer tutoring, coding projects..."
              rows={3}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
            />
          </div>

          {/* Question 5: GPA */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              5. What's your current GPA? (if known)
            </label>
            <Input
              type="number"
              step="0.01"
              min="0"
              max="5.0"
              value={formData.gpa || ''}
              onChange={(e) => updateField('gpa', parseFloat(e.target.value))}
              placeholder="E.g., 3.8"
            />
            <p className="mt-1 text-xs text-gray-500">
              Unweighted GPA preferred (out of 4.0)
            </p>
          </div>

          {/* Question 6: Dream School */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              6. Do you have any dream schools or college preferences?
            </label>
            <Input
              value={formData.dream_school}
              onChange={(e) => updateField('dream_school', e.target.value)}
              placeholder="E.g., MIT, Stanford, UC Berkeley, or 'not sure yet'"
            />
          </div>
        </div>

        {/* Error Display */}
        {error && (
          <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-sm text-red-800">{error}</p>
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex gap-3 pt-4">
          <Button
            type="submit"
            disabled={isSubmitting}
            className="flex-1"
          >
            {isSubmitting ? 'Saving...' : 'Continue to Assessment'}
          </Button>

          {onSkip && (
            <Button
              type="button"
              onClick={onSkip}
              variant="outline"
              disabled={isSubmitting}
            >
              Skip for now
            </Button>
          )}
        </div>

        {/* Progress Indicator */}
        <div className="text-center text-sm text-gray-500">
          <p>This should only take 2-3 minutes</p>
        </div>
      </form>
    </Card>
  );
}
