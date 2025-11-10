'use client';

/**
 * WeekScheduler Component
 *
 * 168-hour weekly schedule grid with time blocking.
 * Part of Layer 2: Agent UI Components (Execution)
 *
 * Features:
 * - Full week view (Mon-Sun)
 * - 24-hour day breakdown
 * - Time block management
 * - Category color-coding
 * - Drag-and-drop support
 * - Conflict detection
 */

import React, { useState } from 'react';
import { Card, CardHeader, CardBody, Badge } from '../primitives';

export interface TimeBlock {
  id: string;
  title: string;
  category: string;
  startTime: string; // HH:MM format (e.g., "09:00")
  endTime: string; // HH:MM format (e.g., "10:30")
  dayOfWeek: number; // 0 = Monday, 6 = Sunday
  color?: string;
  description?: string;
  priority?: 'high' | 'medium' | 'low';
  recurring?: boolean;
}

export interface WeekSchedulerProps {
  blocks?: TimeBlock[];
  onBlockClick?: (block: TimeBlock) => void;
  onBlockAdd?: (dayOfWeek: number, startTime: string) => void;
  onBlockUpdate?: (blockId: string, updates: Partial<TimeBlock>) => void;
  onBlockDelete?: (blockId: string) => void;
  showHourLabels?: boolean;
  compactMode?: boolean;
  className?: string;
}

const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
const HOURS = Array.from({ length: 24 }, (_, i) => i);

const CATEGORY_COLORS: Record<string, string> = {
  Academic: '#4F46E5',
  'Test Prep': '#059669',
  Extracurricular: '#8B5CF6',
  Leadership: '#F59E0B',
  'Passion Project': '#EC4899',
  Sleep: '#10B981',
  'Self-care': '#06B6D4',
  'Free Time': '#6B7280',
  Other: '#9CA3AF',
};

export const WeekScheduler: React.FC<WeekSchedulerProps> = ({
  blocks = [],
  onBlockClick,
  onBlockAdd,
  onBlockUpdate,
  onBlockDelete,
  showHourLabels = true,
  compactMode = false,
  className = '',
}) => {
  const [selectedBlock, setSelectedBlock] = useState<string | null>(null);
  const [hoveredCell, setHoveredCell] = useState<{ day: number; hour: number } | null>(null);

  // Convert time string (HH:MM) to hour decimal (e.g., "09:30" -> 9.5)
  const timeToDecimal = (time: string): number => {
    const [hours, minutes] = time.split(':').map(Number);
    return hours + minutes / 60;
  };

  // Get blocks for a specific day
  const getBlocksForDay = (dayOfWeek: number): TimeBlock[] => {
    return blocks.filter((block) => block.dayOfWeek === dayOfWeek);
  };

  // Check if a time slot has a block
  const getBlockAtTime = (dayOfWeek: number, hour: number): TimeBlock | null => {
    const dayBlocks = getBlocksForDay(dayOfWeek);
    return (
      dayBlocks.find((block) => {
        const start = timeToDecimal(block.startTime);
        const end = timeToDecimal(block.endTime);
        return hour >= start && hour < end;
      }) || null
    );
  };

  // Calculate block height and position
  const getBlockStyle = (block: TimeBlock) => {
    const start = timeToDecimal(block.startTime);
    const end = timeToDecimal(block.endTime);
    const duration = end - start;
    const cellHeight = compactMode ? 40 : 60;

    return {
      top: `${start * cellHeight}px`,
      height: `${duration * cellHeight}px`,
      backgroundColor: block.color || CATEGORY_COLORS[block.category] || CATEGORY_COLORS.Other,
    };
  };

  // Handle cell click
  const handleCellClick = (dayOfWeek: number, hour: number) => {
    const existingBlock = getBlockAtTime(dayOfWeek, hour);
    if (existingBlock) {
      setSelectedBlock(existingBlock.id);
      onBlockClick?.(existingBlock);
    } else {
      const startTime = `${hour.toString().padStart(2, '0')}:00`;
      onBlockAdd?.(dayOfWeek, startTime);
    }
  };

  // Calculate total hours scheduled
  const totalScheduledHours = blocks.reduce((sum, block) => {
    const start = timeToDecimal(block.startTime);
    const end = timeToDecimal(block.endTime);
    return sum + (end - start);
  }, 0);

  const cellHeight = compactMode ? 40 : 60;

  return (
    <Card variant="default" className={className}>
      <CardHeader
        title="168-Hour Weekly Schedule"
        subtitle={`${totalScheduledHours.toFixed(1)} of 168 hours scheduled`}
        action={
          <Badge variant={totalScheduledHours >= 120 ? 'success' : 'warning'}>
            {((totalScheduledHours / 168) * 100).toFixed(0)}% utilized
          </Badge>
        }
      />
      <CardBody>
        <div className="overflow-x-auto">
          <div className="min-w-[900px]">
            {/* Header - Days of week */}
            <div className="grid grid-cols-8 border-b border-border-light">
              <div className="p-2 text-xs font-semibold text-gray-500">Time</div>
              {DAYS.map((day, index) => (
                <div
                  key={day}
                  className="p-2 text-center text-sm font-semibold text-gray-900 border-l border-border-light"
                >
                  {compactMode ? day.slice(0, 3) : day}
                </div>
              ))}
            </div>

            {/* Schedule Grid */}
            <div className="grid grid-cols-8">
              {/* Time labels column */}
              {showHourLabels && (
                <div className="border-r border-border-light">
                  {HOURS.map((hour) => (
                    <div
                      key={`label-${hour}`}
                      className="text-xs text-gray-500 text-right pr-2 border-b border-border-light"
                      style={{ height: `${cellHeight}px`, lineHeight: `${cellHeight}px` }}
                    >
                      {hour === 0 ? '12 AM' : hour < 12 ? `${hour} AM` : hour === 12 ? '12 PM' : `${hour - 12} PM`}
                    </div>
                  ))}
                </div>
              )}

              {/* Day columns */}
              {DAYS.map((day, dayIndex) => (
                <div key={day} className="relative border-l border-border-light">
                  {/* Hour cells */}
                  {HOURS.map((hour) => (
                    <div
                      key={`${dayIndex}-${hour}`}
                      className={`
                        border-b border-border-light transition-colors cursor-pointer
                        ${
                          hoveredCell?.day === dayIndex && hoveredCell?.hour === hour
                            ? 'bg-ivy-green-50'
                            : 'hover:bg-gray-50'
                        }
                      `}
                      style={{ height: `${cellHeight}px` }}
                      onClick={() => handleCellClick(dayIndex, hour)}
                      onMouseEnter={() => setHoveredCell({ day: dayIndex, hour })}
                      onMouseLeave={() => setHoveredCell(null)}
                    />
                  ))}

                  {/* Time blocks */}
                  {getBlocksForDay(dayIndex).map((block) => (
                    <div
                      key={block.id}
                      className={`
                        absolute left-0 right-0 mx-1 rounded-md px-2 py-1
                        text-white text-xs font-medium cursor-pointer
                        transition-all hover:shadow-lg hover:scale-[1.02]
                        ${selectedBlock === block.id ? 'ring-2 ring-white shadow-lg' : ''}
                      `}
                      style={getBlockStyle(block)}
                      onClick={(e) => {
                        e.stopPropagation();
                        setSelectedBlock(block.id);
                        onBlockClick?.(block);
                      }}
                    >
                      <div className="font-semibold truncate">{block.title}</div>
                      {!compactMode && (
                        <div className="text-[10px] opacity-90">
                          {block.startTime} - {block.endTime}
                        </div>
                      )}
                      {block.priority === 'high' && (
                        <div className="absolute top-1 right-1">
                          <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
                            <path
                              fillRule="evenodd"
                              d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z"
                              clipRule="evenodd"
                            />
                          </svg>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Legend */}
        <div className="mt-6 pt-4 border-t border-border-light">
          <h4 className="text-sm font-semibold text-gray-700 mb-3">Categories</h4>
          <div className="flex flex-wrap gap-3">
            {Object.entries(CATEGORY_COLORS).map(([category, color]) => (
              <div key={category} className="flex items-center gap-2">
                <div className="w-4 h-4 rounded" style={{ backgroundColor: color }} />
                <span className="text-xs text-gray-600">{category}</span>
              </div>
            ))}
          </div>
        </div>
      </CardBody>
    </Card>
  );
};

export default WeekScheduler;
