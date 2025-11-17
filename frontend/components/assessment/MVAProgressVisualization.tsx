/**
 * MVA Progress Visualization Component (v3.2.0)
 *
 * Shows user-friendly progress: "3 of 6 questions" with visual bar.
 * Displays when user can skip to strategy (4+ facts collected).
 *
 * Created: 2025-11-17
 * Part of: v3.2.0 MVA Optimization
 */

'use client';

import { Card } from '@/components/primitives/Card';
import { Badge } from '@/components/primitives/Badge';

interface MVAProgressProps {
  count: number;
  total: number;
  percentage: number;
  canSkipToStrategy: boolean;
  collected?: string[];
  missing?: string[];
}

export function MVAProgressVisualization({
  count,
  total,
  percentage,
  canSkipToStrategy,
  collected = [],
  missing = [],
}: MVAProgressProps) {
  return (
    <Card className="p-4 bg-gradient-to-r from-blue-50 to-indigo-50 border-blue-200">
      <div className="space-y-3">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-sm font-semibold text-gray-700">
              Assessment Progress
            </h3>
            <p className="text-lg font-bold text-blue-600">
              {count} of {total} questions
            </p>
          </div>

          {canSkipToStrategy && (
            <Badge variant="success" className="animate-pulse">
              Ready for Strategy!
            </Badge>
          )}
        </div>

        {/* Progress Bar */}
        <div className="space-y-1">
          <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
            <div
              className="bg-gradient-to-r from-blue-500 to-indigo-600 h-3 rounded-full transition-all duration-500 ease-out"
              style={{ width: `${percentage}%` }}
            />
          </div>
          <p className="text-xs text-gray-600 text-right">
            {Math.round(percentage)}% complete
          </p>
        </div>

        {/* Skip to Strategy Message */}
        {canSkipToStrategy && (
          <div className="p-3 bg-green-50 border border-green-200 rounded-lg">
            <p className="text-sm text-green-800">
              Great progress! You've answered enough questions to start discussing your college strategy.
              You can type <span className="font-mono bg-green-100 px-1 rounded">"skip"</span> anytime to jump ahead.
            </p>
          </div>
        )}

        {/* Fact Status (Optional - only show if data available) */}
        {collected.length > 0 && (
          <details className="text-xs text-gray-600">
            <summary className="cursor-pointer hover:text-gray-800 font-medium">
              View details
            </summary>
            <div className="mt-2 space-y-2 pl-4">
              {collected.length > 0 && (
                <div>
                  <p className="font-medium text-green-700">Collected:</p>
                  <ul className="list-disc list-inside">
                    {collected.map((fact, idx) => (
                      <li key={idx} className="text-green-600">
                        {formatFactKind(fact)}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              {missing.length > 0 && (
                <div>
                  <p className="font-medium text-gray-700">Remaining:</p>
                  <ul className="list-disc list-inside">
                    {missing.map((fact, idx) => (
                      <li key={idx} className="text-gray-500">
                        {formatFactKind(fact)}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </details>
        )}
      </div>
    </Card>
  );
}

/**
 * Format fact kind for display
 */
function formatFactKind(kind: string): string {
  const friendlyNames: Record<string, string> = {
    'profile_grade_level': 'Grade Level',
    'context_educational_setting': 'School',
    'interests_academic_subject': 'Academic Interests',
    'activities_project': 'Current Activities',
    'gpa_unweighted': 'GPA',
    'context_goal': 'Dream Schools',
  };

  return friendlyNames[kind] || kind.replace(/_/g, ' ').replace(/\b\w/g, (l) => l.toUpperCase());
}
