"use client"

/**
 * CitationDisplay - Intelligence citations for Assessment Agent responses (v1.5)
 *
 * Displays ChatGPT-style expandable citations showing:
 * - KB chips (silver bullets) used
 * - Coaching frameworks applied
 * - EQ profile application
 * - Source provenance (week numbers, files)
 * - Intelligence types executed
 */

import React, { useState } from 'react'
import { Card, CardHeader, CardBody } from '@/components/primitives'
import { Badge } from '@/components/primitives'
import { ChevronDown, ChevronRight, Lightbulb, BookOpen, Heart, FileText, Zap } from 'lucide-react'

// Citation data structure from backend
interface IntelligenceCitations {
  chips_used: Array<{
    chip_id: string
    title: string
    source_week: string
  }>
  frameworks_applied: Array<{
    name: string
    description: string
  }>
  eq_profile_applied: boolean
  eq_stats?: {
    warmth_freq: number
    celebration_freq: number
    specificity_freq: number
  }
  provenance: Array<{
    type: string
    reference: string
    summary: string
  }>
  intel_types: Array<{
    type: string
    description: string
    result: string
  }>
}

interface CitationDisplayProps {
  citations: IntelligenceCitations
  compact?: boolean
}

export function CitationDisplay({ citations, compact = false }: CitationDisplayProps) {
  const [expanded, setExpanded] = useState(false)

  // DEBUG: Log citations data
  console.log('[CitationDisplay] Received citations:', citations)
  console.log('[CitationDisplay] Citations type:', typeof citations)
  console.log('[CitationDisplay] Is null/undefined?:', citations === null || citations === undefined)
  console.log('[CitationDisplay] Keys:', citations ? Object.keys(citations) : 'N/A')

  // Guard against null/undefined citations
  if (!citations || typeof citations !== 'object') {
    console.log('[CitationDisplay] Citations is null/undefined/invalid, not rendering')
    return null
  }

  // Count total citations with safe access
  const totalCitations =
    (citations.chips_used?.length || 0) +
    (citations.frameworks_applied?.length || 0) +
    (citations.eq_profile_applied ? 1 : 0) +
    (citations.provenance?.length || 0) +
    (citations.intel_types?.length || 0)

  console.log('[CitationDisplay] Total citations:', totalCitations)
  console.log('[CitationDisplay] Breakdown:', {
    chips: citations.chips_used?.length || 0,
    frameworks: citations.frameworks_applied?.length || 0,
    eq: citations.eq_profile_applied ? 1 : 0,
    provenance: citations.provenance?.length || 0,
    types: citations.intel_types?.length || 0
  })

  // Don't show if no citations
  if (totalCitations === 0) {
    console.log('[CitationDisplay] Total citations is 0, not rendering')
    return null
  }

  console.log('[CitationDisplay] ✅ RENDERING with', totalCitations, 'citations, compact=', compact)

  if (compact) {
    return (
      <div
        className="inline-flex items-center gap-2 px-3 py-1 bg-purple-50 border border-purple-200 rounded-full text-xs text-purple-700 cursor-pointer hover:bg-purple-100 transition-colors"
        onClick={() => setExpanded(!expanded)}
      >
        <Zap className="w-3 h-3" />
        <span>{totalCitations} intelligence sources</span>
        {expanded ? <ChevronDown className="w-3 h-3" /> : <ChevronRight className="w-3 h-3" />}
      </div>
    )
  }

  return (
    <Card className="mt-3 border-purple-200 bg-purple-50/50">
      {/* Custom header (not using CardHeader due to API limitations) */}
      <div
        className="cursor-pointer flex items-center gap-2 p-4 hover:bg-purple-100/50 transition-colors border-b border-purple-200"
        onClick={() => setExpanded(!expanded)}
      >
        <Zap className="w-4 h-4 text-purple-600" />
        <span className="text-sm font-medium text-purple-900">
          {totalCitations} Intelligence Sources
        </span>
        <span className="ml-auto text-purple-600">
          {expanded ? <ChevronDown className="w-4 h-4" /> : <ChevronRight className="w-4 h-4" />}
        </span>
      </div>

      {expanded && (
        <CardBody className="space-y-4 text-sm">
          {/* KB Chips (Silver Bullets) */}
          {citations.chips_used.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-2">
                <Lightbulb className="w-4 h-4 text-yellow-600" />
                <h4 className="font-medium text-gray-900">
                  Silver Bullets ({citations.chips_used.length})
                </h4>
              </div>
              <ul className="space-y-2 ml-6">
                {citations.chips_used.map((chip, idx) => (
                  <li key={idx} className="text-gray-700">
                    <Badge className="mr-2 bg-yellow-100 text-yellow-700 text-xs">
                      {chip.source_week}
                    </Badge>
                    {chip.title}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Coaching Frameworks */}
          {citations.frameworks_applied.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-2">
                <BookOpen className="w-4 h-4 text-blue-600" />
                <h4 className="font-medium text-gray-900">
                  Coaching Frameworks ({citations.frameworks_applied.length})
                </h4>
              </div>
              <ul className="space-y-2 ml-6">
                {citations.frameworks_applied.map((framework, idx) => (
                  <li key={idx} className="text-gray-700">
                    <span className="font-medium text-blue-700">{framework.name}</span>
                    <p className="text-xs text-gray-600 mt-1">{framework.description}</p>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* EQ Profile */}
          {citations.eq_profile_applied && citations.eq_stats && (
            <div>
              <div className="flex items-center gap-2 mb-2">
                <Heart className="w-4 h-4 text-pink-600" />
                <h4 className="font-medium text-gray-900">Jenny's Tone Profile</h4>
              </div>
              <div className="ml-6 space-y-1 text-gray-700">
                <div className="flex items-center gap-2">
                  <span className="text-xs text-gray-600">Warmth:</span>
                  <span className="font-mono text-xs">
                    {(citations.eq_stats.warmth_freq * 100).toFixed(1)}%
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-xs text-gray-600">Celebration:</span>
                  <span className="font-mono text-xs">
                    {(citations.eq_stats.celebration_freq * 100).toFixed(1)}%
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-xs text-gray-600">Specificity:</span>
                  <span className="font-mono text-xs">
                    {(citations.eq_stats.specificity_freq * 100).toFixed(1)}%
                  </span>
                </div>
              </div>
            </div>
          )}

          {/* Provenance (Source Files) */}
          {citations.provenance.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-2">
                <FileText className="w-4 h-4 text-green-600" />
                <h4 className="font-medium text-gray-900">
                  Source Files ({citations.provenance.length})
                </h4>
              </div>
              <ul className="space-y-2 ml-6">
                {citations.provenance.map((source, idx) => (
                  <li key={idx} className="text-gray-700">
                    <Badge className="mr-2 bg-green-100 text-green-700 text-xs">
                      {source.type}
                    </Badge>
                    <span className="font-mono text-xs text-gray-600">{source.reference}</span>
                    {source.summary && (
                      <p className="text-xs text-gray-600 mt-1 ml-16">{source.summary}</p>
                    )}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Intelligence Types */}
          {citations.intel_types.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-2">
                <Zap className="w-4 h-4 text-purple-600" />
                <h4 className="font-medium text-gray-900">
                  Intelligence Operations ({citations.intel_types.length})
                </h4>
              </div>
              <ul className="space-y-2 ml-6">
                {citations.intel_types.map((intel, idx) => (
                  <li key={idx} className="text-gray-700">
                    <Badge className="mr-2 bg-purple-100 text-purple-700 text-xs">
                      {intel.type}
                    </Badge>
                    <span className="text-xs">{intel.description}</span>
                    {intel.result && (
                      <p className="text-xs text-gray-600 mt-1 ml-16">{intel.result}</p>
                    )}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Footer */}
          <div className="pt-2 border-t border-purple-200">
            <p className="text-xs text-gray-500 text-center">
              All intelligence sourced from 2+ years of Jenny's coaching sessions
            </p>
          </div>
        </CardBody>
      )}
    </Card>
  )
}

/**
 * Inline citation badge (compact version for chat messages)
 */
export function CitationBadge({ citations }: { citations: IntelligenceCitations }) {
  const totalCitations =
    citations.chips_used.length +
    citations.frameworks_applied.length +
    (citations.eq_profile_applied ? 1 : 0) +
    citations.provenance.length +
    citations.intel_types.length

  if (totalCitations === 0) {
    return null
  }

  return (
    <Badge className="ml-2 bg-purple-100 text-purple-700 text-xs">
      <Zap className="w-3 h-3 inline mr-1" />
      {totalCitations} sources
    </Badge>
  )
}
