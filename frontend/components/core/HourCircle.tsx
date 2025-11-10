/**
 * HourCircle Component
 *
 * 168-hour weekly schedule visualization with:
 * - Circular SVG layout representing 24 hours
 * - 7 concentric rings for each day of the week
 * - Color-coded activity categories
 * - Current time indicator
 * - Interactive hover states
 * - Activity breakdown legend
 * - Responsive sizing
 *
 * File: frontend/components/core/HourCircle.tsx
 * Version: 1.0
 * Date: January 9, 2025
 */

'use client';

import React, { useMemo, useState } from 'react';

// ===== Types =====

export interface TimeBlock {
  day: number; // 0-6 (Sunday-Saturday)
  startHour: number; // 0-23
  endHour: number; // 0-23
  category: ActivityCategory;
  title: string;
  description?: string;
}

export type ActivityCategory =
  | 'school'
  | 'study'
  | 'extracurricular'
  | 'sleep'
  | 'meals'
  | 'personal'
  | 'work'
  | 'free';

export interface HourCircleProps {
  schedule: TimeBlock[];
  size?: number;
  showLegend?: boolean;
  showCurrentTime?: boolean;
  onBlockClick?: (block: TimeBlock) => void;
  className?: string;
}

// ===== Category Configuration =====

interface CategoryConfig {
  color: string;
  gradient: [string, string];
  label: string;
  icon: string;
}

const CATEGORY_CONFIG: Record<ActivityCategory, CategoryConfig> = {
  school: {
    color: '#3b82f6',
    gradient: ['#3b82f6', '#2563eb'],
    label: 'School',
    icon: '🏫',
  },
  study: {
    color: '#8b5cf6',
    gradient: ['#8b5cf6', '#7c3aed'],
    label: 'Study Time',
    icon: '📚',
  },
  extracurricular: {
    color: '#ec4899',
    gradient: ['#ec4899', '#db2777'],
    label: 'Activities',
    icon: '🎭',
  },
  sleep: {
    color: '#475569',
    gradient: ['#475569', '#334155'],
    label: 'Sleep',
    icon: '😴',
  },
  meals: {
    color: '#f59e0b',
    gradient: ['#f59e0b', '#d97706'],
    label: 'Meals',
    icon: '🍽️',
  },
  personal: {
    color: '#22c55e',
    gradient: ['#22c55e', '#16a34a'],
    label: 'Personal',
    icon: '🧘',
  },
  work: {
    color: '#06b6d4',
    gradient: ['#06b6d4', '#0891b2'],
    label: 'Work',
    icon: '💼',
  },
  free: {
    color: '#e5e7eb',
    gradient: ['#e5e7eb', '#d1d5db'],
    label: 'Free Time',
    icon: '🎮',
  },
};

const DAY_LABELS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

// ===== Helper Functions =====

function polarToCartesian(
  centerX: number,
  centerY: number,
  radius: number,
  angleInDegrees: number
): { x: number; y: number } {
  const angleInRadians = ((angleInDegrees - 90) * Math.PI) / 180.0;
  return {
    x: centerX + radius * Math.cos(angleInRadians),
    y: centerY + radius * Math.sin(angleInRadians),
  };
}

function describeArc(
  x: number,
  y: number,
  radius: number,
  startAngle: number,
  endAngle: number
): string {
  const start = polarToCartesian(x, y, radius, endAngle);
  const end = polarToCartesian(x, y, radius, startAngle);
  const largeArcFlag = endAngle - startAngle <= 180 ? '0' : '1';

  return [
    'M',
    start.x,
    start.y,
    'A',
    radius,
    radius,
    0,
    largeArcFlag,
    0,
    end.x,
    end.y,
  ].join(' ');
}

// ===== Legend Component =====

interface LegendProps {
  schedule: TimeBlock[];
}

function Legend({ schedule }: LegendProps) {
  // Calculate hours per category
  const categoryHours = useMemo(() => {
    const hours: Record<ActivityCategory, number> = {
      school: 0,
      study: 0,
      extracurricular: 0,
      sleep: 0,
      meals: 0,
      personal: 0,
      work: 0,
      free: 0,
    };

    schedule.forEach((block) => {
      const duration = block.endHour - block.startHour;
      hours[block.category] += duration;
    });

    return hours;
  }, [schedule]);

  const totalHours = Object.values(categoryHours).reduce((sum, h) => sum + h, 0);

  return (
    <div className="space-y-2">
      <h3 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3">
        Weekly Breakdown
      </h3>
      {Object.entries(categoryHours)
        .filter(([_, hours]) => hours > 0)
        .sort(([_, a], [__, b]) => b - a)
        .map(([category, hours]) => {
          const config = CATEGORY_CONFIG[category as ActivityCategory];
          const percentage = (hours / totalHours) * 100;

          return (
            <div key={category} className="flex items-center gap-3">
              <div
                className="w-4 h-4 rounded"
                style={{
                  background: `linear-gradient(135deg, ${config.gradient[0]}, ${config.gradient[1]})`,
                }}
              />
              <span className="text-sm flex-1 text-gray-700 dark:text-gray-300">
                {config.icon} {config.label}
              </span>
              <span className="text-sm font-medium text-gray-900 dark:text-white">
                {hours}h
              </span>
              <span className="text-xs text-gray-500 dark:text-gray-400 w-12 text-right">
                {percentage.toFixed(0)}%
              </span>
            </div>
          );
        })}
      <div className="pt-2 border-t border-gray-200 dark:border-gray-700">
        <div className="flex items-center justify-between">
          <span className="text-sm font-semibold text-gray-700 dark:text-gray-300">
            Total
          </span>
          <span className="text-sm font-bold text-gray-900 dark:text-white">
            {totalHours}h / 168h
          </span>
        </div>
      </div>
    </div>
  );
}

// ===== Main Component =====

export function HourCircle({
  schedule,
  size = 400,
  showLegend = true,
  showCurrentTime = true,
  onBlockClick,
  className = '',
}: HourCircleProps) {
  const [hoveredBlock, setHoveredBlock] = useState<TimeBlock | null>(null);

  const center = size / 2;
  const outerRadius = size / 2 - 20;
  const innerRadius = size / 5;
  const ringWidth = (outerRadius - innerRadius) / 7;

  // Calculate current time angle (if showing)
  const currentTimeAngle = useMemo(() => {
    if (!showCurrentTime) return null;

    const now = new Date();
    const currentDay = now.getDay();
    const currentHour = now.getHours();
    const currentMinute = now.getMinutes();

    // Each day is one ring, each hour is 15 degrees (360/24)
    const hourAngle = ((currentHour + currentMinute / 60) / 24) * 360;

    return { day: currentDay, angle: hourAngle };
  }, [showCurrentTime]);

  // Render time blocks
  const renderBlocks = useMemo(() => {
    return schedule.map((block, index) => {
      const config = CATEGORY_CONFIG[block.category];
      const radius = innerRadius + (6 - block.day) * ringWidth + ringWidth / 2;

      // Each hour is 15 degrees (360 / 24)
      const startAngle = (block.startHour / 24) * 360;
      const endAngle = (block.endHour / 24) * 360;

      const strokeWidth = ringWidth * 0.9;

      // Create gradient ID
      const gradientId = `gradient-${block.category}-${index}`;

      return (
        <g key={index}>
          {/* Define gradient */}
          <defs>
            <linearGradient id={gradientId} x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor={config.gradient[0]} />
              <stop offset="100%" stopColor={config.gradient[1]} />
            </linearGradient>
          </defs>

          {/* Arc path */}
          <path
            d={describeArc(center, center, radius, startAngle, endAngle)}
            fill="none"
            stroke={`url(#${gradientId})`}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            className="transition-opacity cursor-pointer"
            opacity={hoveredBlock === block ? 1 : 0.85}
            onMouseEnter={() => setHoveredBlock(block)}
            onMouseLeave={() => setHoveredBlock(null)}
            onClick={() => onBlockClick?.(block)}
          />
        </g>
      );
    });
  }, [schedule, center, innerRadius, ringWidth, hoveredBlock, onBlockClick]);

  // Render hour markers
  const renderHourMarkers = useMemo(() => {
    const markers = [];
    for (let hour = 0; hour < 24; hour += 3) {
      const angle = (hour / 24) * 360;
      const point = polarToCartesian(center, center, outerRadius + 10, angle);

      markers.push(
        <text
          key={hour}
          x={point.x}
          y={point.y}
          textAnchor="middle"
          dominantBaseline="middle"
          className="text-xs fill-gray-600 dark:fill-gray-400 font-medium"
        >
          {hour === 0 ? '12am' : hour < 12 ? `${hour}am` : hour === 12 ? '12pm' : `${hour - 12}pm`}
        </text>
      );
    }
    return markers;
  }, [center, outerRadius]);

  // Render day labels
  const renderDayLabels = useMemo(() => {
    return DAY_LABELS.map((day, index) => {
      const radius = innerRadius + (6 - index) * ringWidth + ringWidth / 2;
      const point = polarToCartesian(center, center, radius, -90);

      return (
        <text
          key={day}
          x={point.x - 25}
          y={point.y}
          textAnchor="end"
          dominantBaseline="middle"
          className="text-xs fill-gray-700 dark:fill-gray-300 font-semibold"
        >
          {day}
        </text>
      );
    });
  }, [center, innerRadius, ringWidth]);

  // Render current time indicator
  const renderCurrentTime = useMemo(() => {
    if (!currentTimeAngle) return null;

    const radius = innerRadius + (6 - currentTimeAngle.day) * ringWidth + ringWidth / 2;
    const point = polarToCartesian(center, center, radius, currentTimeAngle.angle);

    return (
      <g>
        {/* Pulse circle */}
        <circle
          cx={point.x}
          cy={point.y}
          r="6"
          className="fill-red-500 animate-ping opacity-75"
        />
        {/* Solid circle */}
        <circle
          cx={point.x}
          cy={point.y}
          r="4"
          className="fill-red-500"
        />
      </g>
    );
  }, [currentTimeAngle, center, innerRadius, ringWidth]);

  return (
    <div className={`flex flex-col lg:flex-row gap-6 ${className}`}>
      {/* SVG Circle */}
      <div className="relative flex-shrink-0">
        <svg
          width={size}
          height={size}
          viewBox={`0 0 ${size} ${size}`}
          className="mx-auto"
        >
          {/* Background circle */}
          <circle
            cx={center}
            cy={center}
            r={outerRadius}
            fill="none"
            stroke="#e5e7eb"
            strokeWidth="1"
            className="dark:stroke-gray-700"
          />

          {/* Day rings */}
          {[0, 1, 2, 3, 4, 5, 6].map((day) => (
            <circle
              key={day}
              cx={center}
              cy={center}
              r={innerRadius + day * ringWidth}
              fill="none"
              stroke="#f3f4f6"
              strokeWidth="1"
              className="dark:stroke-gray-800"
            />
          ))}

          {/* Time blocks */}
          {renderBlocks}

          {/* Hour markers */}
          {renderHourMarkers}

          {/* Day labels */}
          {renderDayLabels}

          {/* Current time indicator */}
          {renderCurrentTime}

          {/* Center decoration */}
          <circle
            cx={center}
            cy={center}
            r={innerRadius - 5}
            className="fill-gray-50 dark:fill-gray-900"
          />
          <text
            x={center}
            y={center}
            textAnchor="middle"
            dominantBaseline="middle"
            className="text-sm fill-gray-600 dark:fill-gray-400 font-semibold"
          >
            168h
          </text>
        </svg>

        {/* Hover tooltip */}
        {hoveredBlock && (
          <div className="absolute top-4 left-1/2 -translate-x-1/2 bg-gray-900 dark:bg-gray-100 text-white dark:text-gray-900 px-4 py-2 rounded-lg shadow-lg text-sm whitespace-nowrap z-10">
            <div className="font-semibold">{hoveredBlock.title}</div>
            <div className="text-xs opacity-90">
              {DAY_LABELS[hoveredBlock.day]} {hoveredBlock.startHour}:00 - {hoveredBlock.endHour}:00
            </div>
            {hoveredBlock.description && (
              <div className="text-xs opacity-75 mt-1">{hoveredBlock.description}</div>
            )}
          </div>
        )}
      </div>

      {/* Legend */}
      {showLegend && (
        <div className="flex-1 min-w-[200px]">
          <Legend schedule={schedule} />
        </div>
      )}
    </div>
  );
}

// ===== Example Usage =====

/*
const exampleSchedule: TimeBlock[] = [
  // Monday
  { day: 1, startHour: 7, endHour: 8, category: 'meals', title: 'Breakfast' },
  { day: 1, startHour: 8, endHour: 15, category: 'school', title: 'School' },
  { day: 1, startHour: 15, endHour: 17, category: 'extracurricular', title: 'Soccer Practice' },
  { day: 1, startHour: 17, endHour: 18, category: 'meals', title: 'Dinner' },
  { day: 1, startHour: 18, endHour: 21, category: 'study', title: 'Homework' },
  { day: 1, startHour: 22, endHour: 7, category: 'sleep', title: 'Sleep' },

  // ... repeat for other days
];

<HourCircle
  schedule={exampleSchedule}
  size={500}
  showLegend={true}
  showCurrentTime={true}
  onBlockClick={(block) => console.log('Clicked:', block)}
/>
*/
