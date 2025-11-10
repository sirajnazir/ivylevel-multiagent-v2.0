'use client';

/**
 * ResourceAllocationChart Component
 *
 * Visual representation of time/resource allocation across categories.
 * Part of Layer 2: Agent UI Components (GamePlan)
 *
 * Features:
 * - Pie chart visualization
 * - Category breakdown
 * - Hour allocation
 * - Color-coded categories
 */

import React from 'react';
import { Card, CardHeader, CardBody, Badge } from '../primitives';

export interface ResourceCategory {
  name: string;
  hours: number;
  color: string;
  percentage?: number;
}

export interface ResourceAllocationChartProps {
  categories: ResourceCategory[];
  totalHours?: number;
  title?: string;
  showLegend?: boolean;
  className?: string;
}

export const ResourceAllocationChart: React.FC<ResourceAllocationChartProps> = ({
  categories,
  totalHours = 168, // Default to 168 hours per week
  title = 'Time Allocation',
  showLegend = true,
  className = '',
}) => {
  // Calculate percentages
  const totalAllocated = categories.reduce((sum, cat) => sum + cat.hours, 0);
  const categoriesWithPercentage = categories.map((cat) => ({
    ...cat,
    percentage: (cat.hours / totalAllocated) * 100,
  }));

  // Calculate pie chart segments
  let cumulativePercentage = 0;
  const segments = categoriesWithPercentage.map((cat) => {
    const startPercentage = cumulativePercentage;
    cumulativePercentage += cat.percentage || 0;
    return {
      ...cat,
      startPercentage,
      endPercentage: cumulativePercentage,
    };
  });

  /**
   * Convert percentage to SVG path
   */
  const getArcPath = (startPct: number, endPct: number) => {
    const radius = 80;
    const centerX = 100;
    const centerY = 100;

    const startAngle = (startPct / 100) * 2 * Math.PI - Math.PI / 2;
    const endAngle = (endPct / 100) * 2 * Math.PI - Math.PI / 2;

    const x1 = centerX + radius * Math.cos(startAngle);
    const y1 = centerY + radius * Math.sin(startAngle);
    const x2 = centerX + radius * Math.cos(endAngle);
    const y2 = centerY + radius * Math.sin(endAngle);

    const largeArcFlag = endPct - startPct > 50 ? 1 : 0;

    return `M ${centerX} ${centerY} L ${x1} ${y1} A ${radius} ${radius} 0 ${largeArcFlag} 1 ${x2} ${y2} Z`;
  };

  return (
    <Card variant="default" className={className}>
      <CardHeader title={title} subtitle={`${totalAllocated} / ${totalHours} hours allocated`} />
      <CardBody>
        <div className="flex flex-col md:flex-row gap-6">
          {/* Pie chart */}
          <div className="flex-shrink-0">
            <svg width="200" height="200" viewBox="0 0 200 200">
              {/* Background circle */}
              <circle cx="100" cy="100" r="80" fill="#F3F4F6" />

              {/* Segments */}
              {segments.map((segment, index) => (
                <g key={index}>
                  <path
                    d={getArcPath(segment.startPercentage, segment.endPercentage)}
                    fill={segment.color}
                    className="hover:opacity-80 transition-opacity cursor-pointer"
                  />
                </g>
              ))}

              {/* Center circle (donut effect) */}
              <circle cx="100" cy="100" r="50" fill="white" />

              {/* Center text */}
              <text
                x="100"
                y="95"
                textAnchor="middle"
                className="text-2xl font-bold fill-gray-900"
              >
                {totalAllocated}h
              </text>
              <text
                x="100"
                y="110"
                textAnchor="middle"
                className="text-xs fill-gray-500"
              >
                allocated
              </text>
            </svg>
          </div>

          {/* Legend */}
          {showLegend && (
            <div className="flex-1 space-y-3">
              {categoriesWithPercentage.map((cat, index) => (
                <div key={index} className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div
                      className="w-4 h-4 rounded"
                      style={{ backgroundColor: cat.color }}
                    />
                    <span className="text-sm font-medium text-gray-700">
                      {cat.name}
                    </span>
                  </div>
                  <div className="flex items-center gap-3">
                    <Badge variant="default" size="sm">
                      {cat.hours}h
                    </Badge>
                    <span className="text-sm text-gray-500 w-12 text-right">
                      {cat.percentage?.toFixed(0)}%
                    </span>
                  </div>
                </div>
              ))}

              {/* Unallocated time */}
              {totalAllocated < totalHours && (
                <div className="flex items-center justify-between pt-3 border-t border-border-light">
                  <div className="flex items-center gap-3">
                    <div className="w-4 h-4 rounded bg-gray-200" />
                    <span className="text-sm font-medium text-gray-500">
                      Unallocated
                    </span>
                  </div>
                  <div className="flex items-center gap-3">
                    <Badge variant="default" size="sm">
                      {totalHours - totalAllocated}h
                    </Badge>
                    <span className="text-sm text-gray-500 w-12 text-right">
                      {(((totalHours - totalAllocated) / totalHours) * 100).toFixed(0)}%
                    </span>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Utilization indicator */}
        <div className="mt-6 pt-4 border-t border-border-light">
          <div className="flex items-center justify-between text-sm mb-2">
            <span className="text-gray-600">Utilization</span>
            <span className="font-medium text-gray-900">
              {((totalAllocated / totalHours) * 100).toFixed(1)}%
            </span>
          </div>
          <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
            <div
              className={`h-full rounded-full transition-all ${
                totalAllocated / totalHours > 0.9
                  ? 'bg-warning'
                  : totalAllocated / totalHours > 0.7
                  ? 'bg-ivy-green'
                  : 'bg-success'
              }`}
              style={{ width: `${(totalAllocated / totalHours) * 100}%` }}
            />
          </div>
        </div>
      </CardBody>
    </Card>
  );
};

export default ResourceAllocationChart;
