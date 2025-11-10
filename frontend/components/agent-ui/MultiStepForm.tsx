'use client';

/**
 * MultiStepForm Component
 *
 * Multi-step form container with progress tracking and navigation.
 * Part of Layer 2: Agent UI Components
 *
 * Features:
 * - Step-based navigation
 * - Progress tracking
 * - Validation before step change
 * - Back/Next/Submit buttons
 * - Customizable step content
 */

import React, { useState, ReactNode } from 'react';
import { Button } from '../primitives';
import { StepProgress } from './ProgressBar';
import { Card, CardHeader, CardBody, CardFooter } from '../primitives';

export interface FormStep {
  label: string;
  description?: string;
  content: ReactNode;
  validate?: () => boolean | Promise<boolean>;
}

export interface MultiStepFormProps {
  steps: FormStep[];
  onSubmit: (data: any) => void | Promise<void>;
  onStepChange?: (step: number) => void;
  submitButtonText?: string;
  showProgress?: boolean;
  allowSkip?: boolean;
  className?: string;
}

export const MultiStepForm: React.FC<MultiStepFormProps> = ({
  steps,
  onSubmit,
  onStepChange,
  submitButtonText = 'Submit',
  showProgress = true,
  allowSkip = false,
  className = '',
}) => {
  const [currentStep, setCurrentStep] = useState(0);
  const [isValidating, setIsValidating] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const isFirstStep = currentStep === 0;
  const isLastStep = currentStep === steps.length - 1;

  /**
   * Go to next step with validation
   */
  const handleNext = async () => {
    const step = steps[currentStep];

    // Validate current step if validation function exists
    if (step.validate && !allowSkip) {
      setIsValidating(true);
      try {
        const isValid = await step.validate();
        if (!isValid) {
          setIsValidating(false);
          return;
        }
      } catch (error) {
        console.error('Validation error:', error);
        setIsValidating(false);
        return;
      }
      setIsValidating(false);
    }

    // Move to next step
    const nextStep = currentStep + 1;
    setCurrentStep(nextStep);
    onStepChange?.(nextStep);
  };

  /**
   * Go to previous step
   */
  const handleBack = () => {
    const prevStep = currentStep - 1;
    setCurrentStep(prevStep);
    onStepChange?.(prevStep);
  };

  /**
   * Submit form
   */
  const handleSubmit = async () => {
    const step = steps[currentStep];

    // Validate final step
    if (step.validate && !allowSkip) {
      setIsValidating(true);
      try {
        const isValid = await step.validate();
        if (!isValid) {
          setIsValidating(false);
          return;
        }
      } catch (error) {
        console.error('Validation error:', error);
        setIsValidating(false);
        return;
      }
      setIsValidating(false);
    }

    // Submit form
    setIsSubmitting(true);
    try {
      await onSubmit({});
    } catch (error) {
      console.error('Submit error:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  /**
   * Jump to specific step
   */
  const goToStep = (stepIndex: number) => {
    if (stepIndex >= 0 && stepIndex < steps.length && allowSkip) {
      setCurrentStep(stepIndex);
      onStepChange?.(stepIndex);
    }
  };

  return (
    <div className={`w-full ${className}`}>
      {/* Progress indicator */}
      {showProgress && (
        <div className="mb-8">
          <StepProgress
            steps={steps}
            currentStep={currentStep}
            variant="ivy"
          />
        </div>
      )}

      {/* Current step content */}
      <Card variant="elevated">
        <CardHeader
          title={steps[currentStep].label}
          subtitle={steps[currentStep].description}
        />
        <CardBody>
          <div className="min-h-[300px]">
            {steps[currentStep].content}
          </div>
        </CardBody>
        <CardFooter>
          <div className="flex justify-between items-center w-full">
            {/* Back button */}
            <div>
              {!isFirstStep && (
                <Button
                  variant="ghost"
                  onClick={handleBack}
                  disabled={isValidating || isSubmitting}
                >
                  ← Back
                </Button>
              )}
            </div>

            {/* Next/Submit button */}
            <div className="flex gap-3">
              {allowSkip && !isLastStep && (
                <Button
                  variant="ghost"
                  onClick={handleNext}
                  disabled={isValidating || isSubmitting}
                >
                  Skip
                </Button>
              )}

              {!isLastStep ? (
                <Button
                  variant="primary"
                  onClick={handleNext}
                  loading={isValidating}
                  disabled={isSubmitting}
                >
                  Next →
                </Button>
              ) : (
                <Button
                  variant="primary"
                  onClick={handleSubmit}
                  loading={isSubmitting}
                  disabled={isValidating}
                >
                  {submitButtonText}
                </Button>
              )}
            </div>
          </div>
        </CardFooter>
      </Card>

      {/* Step indicators (dots) */}
      {!showProgress && (
        <div className="flex justify-center gap-2 mt-6">
          {steps.map((_, index) => (
            <button
              key={index}
              onClick={() => allowSkip && goToStep(index)}
              className={`
                w-2 h-2 rounded-full transition-all
                ${index === currentStep ? 'bg-ivy-green w-6' : 'bg-gray-300'}
                ${allowSkip ? 'cursor-pointer hover:bg-ivy-green-light' : 'cursor-default'}
              `}
              disabled={!allowSkip}
            />
          ))}
        </div>
      )}
    </div>
  );
};

export default MultiStepForm;
