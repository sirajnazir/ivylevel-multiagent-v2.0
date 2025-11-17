'use client';

/**
 * ResponseSuggestions Component (v3.3.0)
 *
 * Smart response bubbles that help users answer assessment questions
 *
 * Features:
 * - Context-aware suggestions based on question type
 * - Clickable bubbles that populate input field
 * - 8 categories: grade, school, interests, activities, values, challenges, goals, GPA
 * - Supports editing after selection
 *
 * Part of: BUG #018 Fix - Question Loop Prevention
 */

import React from 'react';

export interface ResponseSuggestion {
  text: string;
  value: string;
}

export interface ResponseSuggestionsProps {
  suggestions: ResponseSuggestion[];
  onSuggestionClick: (suggestion: ResponseSuggestion) => void;
  disabled?: boolean;
}

export const ResponseSuggestions: React.FC<ResponseSuggestionsProps> = ({
  suggestions,
  onSuggestionClick,
  disabled = false,
}) => {
  if (!suggestions || suggestions.length === 0) {
    return null;
  }

  return (
    <div className="mb-3">
      <div className="text-xs text-gray-500 mb-2 font-medium">
        Quick responses:
      </div>
      <div className="flex flex-wrap gap-2">
        {suggestions.map((suggestion, index) => (
          <button
            key={index}
            type="button"
            onClick={() => !disabled && onSuggestionClick(suggestion)}
            disabled={disabled}
            className={`
              px-3 py-2 rounded-full text-sm
              border border-ivy-green-200
              bg-white hover:bg-ivy-green-50
              text-gray-700 hover:text-ivy-green-700
              transition-all duration-200
              shadow-sm hover:shadow-md
              ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
              focus:outline-none focus:ring-2 focus:ring-ivy-green-500 focus:ring-offset-2
            `}
            aria-label={`Quick response: ${suggestion.text}`}
          >
            <span className="font-medium">{suggestion.text}</span>
          </button>
        ))}
      </div>
    </div>
  );
};

export default ResponseSuggestions;
