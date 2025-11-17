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
    current_state?: string  // v2.4.0: Current execution state
    progress?: string  // v2.4.0: Progress summary
    phase_name?: string  // v2.4.0: Phase name
    phase_goal?: string  // v2.4.0: Phase goal
    state_version?: string  // v2.4.0: State version
    consistency?: string  // v2.4.0: Consistency level
    current_layer?: string  // v2.4.0: Current layer
    layer_focus?: string  // v2.4.0: Layer focus
    completion?: string  // v2.4.0: Completion percentage
    enhancement_stats?: {  // v2.4.0: EQ stats
      warmth: string
      celebration: string
      specificity: string
      confidence: string
    }
    processing_time?: string  // v2.4.0: Processing time
    examples_used?: number  // v2.4.0: Examples count
    // v2.4.0: Source code provenance
    source_code?: string  // File path
    source_line?: string  // Line numbers
    source_logic?: string  // Logic description
    database_table?: string  // DB table
    runtime_values?: Record<string, any>  // Runtime execution values
  }>
  eq_profile_applied: boolean
  eq_stats?: {
    warmth_freq?: number
    celebration_freq?: number
    specificity_freq?: number
    warmth_score?: number
    celebration_rate?: number
    specificity_score?: number
    confidence?: number
  }
  eq_enhancement?: {
    cues_applied: string[]
    move_type: string | null
    enhancement_time_ms: number
    examples_used_count: number
    original_length: number
    enhanced_length: number
  }
  provenance: Array<{
    type: string
    reference: string
    summary: string
  }>
  intel_types: Array<{
    type: string
    type_id?: string  // v2.4.0: TYPE-080, TYPE-081, etc.
    name?: string  // v2.4.0: Full intelligence type name
    description: string
    result: string
    fidelity?: number  // v2.4.0: Coaching fidelity score (0-1)
    sources?: number  // v2.4.0: Number of source sessions
    framework?: string  // v2.4.0: Framework reference
    category?: string  // v2.4.0: universal, assessment, etc.
    version?: string  // v2.4.0: Intelligence type version
    details?: {  // v2.4.0: Execution details
      total_facts?: number
      extraction_method?: string
      fact_categories?: string
      confidence_threshold?: string
      current_phase?: number
      phase_name?: string
      current_layer?: number
      total_layers?: number
      phase_goal?: string
      min_facts_for_progression?: number
      framework_name?: string
      framework_purpose?: string
      source_sessions?: number
      source_references?: string[]
      coaching_fidelity?: string
      usage_count?: number
      success_rate?: string
      active?: boolean
    }
    // v2.4.0: Source code provenance
    source_code?: string  // File path
    source_line?: string  // Line numbers
    source_logic?: string  // Logic description
    database_table?: string  // DB table
    runtime_values?: Record<string, any>  // Runtime execution values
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
              <ul className="space-y-3 ml-6">
                {citations.frameworks_applied.map((framework, idx) => (
                  <li key={idx} className="text-gray-700 bg-blue-50 p-3 rounded">
                    <span className="font-medium text-blue-700">{framework.name}</span>
                    <p className="text-xs text-gray-600 mt-1">{framework.description}</p>

                    {/* v2.4.0: Show dynamic execution details */}
                    {framework.current_state && (
                      <div className="mt-2 flex items-center gap-2">
                        <Badge className="bg-blue-100 text-blue-700 text-xs">{framework.current_state}</Badge>
                        {framework.completion && (
                          <Badge className="bg-green-100 text-green-700 text-xs">{framework.completion} complete</Badge>
                        )}
                      </div>
                    )}
                    {framework.progress && (
                      <p className="text-xs text-gray-500 mt-1 italic">→ {framework.progress}</p>
                    )}
                    {framework.phase_goal && (
                      <p className="text-xs text-gray-500 mt-1">Goal: {framework.phase_goal}</p>
                    )}
                    {framework.layer_focus && (
                      <p className="text-xs text-gray-500 mt-1">Focus: {framework.layer_focus}</p>
                    )}
                    {framework.enhancement_stats && (
                      <div className="mt-2 grid grid-cols-4 gap-2">
                        <div className="text-xs">
                          <span className="text-gray-500">Warmth:</span>
                          <span className="ml-1 font-mono font-semibold">{framework.enhancement_stats.warmth}</span>
                        </div>
                        <div className="text-xs">
                          <span className="text-gray-500">Celebration:</span>
                          <span className="ml-1 font-mono font-semibold">{framework.enhancement_stats.celebration}</span>
                        </div>
                        <div className="text-xs">
                          <span className="text-gray-500">Specificity:</span>
                          <span className="ml-1 font-mono font-semibold">{framework.enhancement_stats.specificity}</span>
                        </div>
                        <div className="text-xs">
                          <span className="text-gray-500">Time:</span>
                          <span className="ml-1 font-mono font-semibold">{framework.processing_time}</span>
                        </div>
                      </div>
                    )}

                    {/* v2.4.0: Source Code Provenance */}
                    {framework.source_code && (
                      <div className="mt-3 p-2 bg-gray-50 border border-gray-200 rounded text-xs">
                        <div className="font-semibold text-gray-700 mb-1">📍 Source Provenance</div>
                        <div className="space-y-1">
                          <div><span className="text-gray-500">File:</span> <code className="ml-1 font-mono text-xs bg-white px-1 py-0.5 rounded">{framework.source_code}:{framework.source_line}</code></div>
                          {framework.source_logic && (
                            <div><span className="text-gray-500">Logic:</span> <span className="ml-1">{framework.source_logic}</span></div>
                          )}
                          {framework.database_table && (
                            <div><span className="text-gray-500">Database:</span> <code className="ml-1 font-mono text-xs bg-white px-1 py-0.5 rounded">{framework.database_table}</code></div>
                          )}
                          {framework.runtime_values && Object.keys(framework.runtime_values).length > 0 && (
                            <div className="mt-2">
                              <div className="text-gray-500 mb-1">Runtime Values:</div>
                              <div className="grid grid-cols-2 gap-1 text-xs">
                                {Object.entries(framework.runtime_values).map(([key, value]) => (
                                  <div key={key} className="flex gap-1">
                                    <span className="text-gray-600">{key}:</span>
                                    <span className="font-mono">{typeof value === 'object' ? JSON.stringify(value) : String(value)}</span>
                                  </div>
                                ))}
                              </div>
                            </div>
                          )}
                        </div>
                      </div>
                    )}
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
                    {citations.eq_stats.warmth_score !== undefined
                      ? `${(citations.eq_stats.warmth_score * 100).toFixed(0)}%`
                      : citations.eq_stats.warmth_freq !== undefined
                      ? `${(citations.eq_stats.warmth_freq * 100).toFixed(1)}%`
                      : 'N/A'}
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-xs text-gray-600">Celebration:</span>
                  <span className="font-mono text-xs">
                    {citations.eq_stats.celebration_rate !== undefined
                      ? `${(citations.eq_stats.celebration_rate * 100).toFixed(1)}%`
                      : citations.eq_stats.celebration_freq !== undefined
                      ? `${(citations.eq_stats.celebration_freq * 100).toFixed(1)}%`
                      : 'N/A'}
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-xs text-gray-600">Specificity:</span>
                  <span className="font-mono text-xs">
                    {citations.eq_stats.specificity_score !== undefined
                      ? `${(citations.eq_stats.specificity_score * 100).toFixed(0)}%`
                      : citations.eq_stats.specificity_freq !== undefined
                      ? `${(citations.eq_stats.specificity_freq * 100).toFixed(1)}%`
                      : 'N/A'}
                  </span>
                </div>
                {citations.eq_stats.confidence !== undefined && (
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-gray-600">Confidence:</span>
                    <span className="font-mono text-xs">
                      {(citations.eq_stats.confidence * 100).toFixed(0)}%
                    </span>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* EQ Enhancement Details (v2.3.0) */}
          {citations.eq_enhancement && (
            <div className="bg-gradient-to-r from-pink-50 to-purple-50 p-3 rounded-lg border border-pink-200">
              <div className="flex items-center gap-2 mb-2">
                <Zap className="w-4 h-4 text-pink-600" />
                <h4 className="font-medium text-gray-900">EQ Enhancement Applied</h4>
                <Badge className="bg-pink-100 text-pink-700 text-xs">v2.3.0</Badge>
              </div>
              <div className="ml-6 space-y-2 text-gray-700">
                {/* Quality Metrics */}
                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div className="flex items-center gap-1">
                    <span className="text-gray-600">Original:</span>
                    <span className="font-mono font-semibold">{citations.eq_enhancement.original_length} chars</span>
                  </div>
                  <div className="flex items-center gap-1">
                    <span className="text-gray-600">Enhanced:</span>
                    <span className="font-mono font-semibold text-green-600">{citations.eq_enhancement.enhanced_length} chars</span>
                  </div>
                  <div className="flex items-center gap-1">
                    <span className="text-gray-600">Expansion:</span>
                    <span className="font-mono font-semibold">
                      {((citations.eq_enhancement.enhanced_length / citations.eq_enhancement.original_length) * 100).toFixed(0)}%
                    </span>
                  </div>
                  <div className="flex items-center gap-1">
                    <span className="text-gray-600">Time:</span>
                    <span className="font-mono font-semibold">{(citations.eq_enhancement.enhancement_time_ms / 1000).toFixed(1)}s</span>
                  </div>
                </div>

                {/* EQ Cues Applied */}
                {citations.eq_enhancement.cues_applied.length > 0 && (
                  <div>
                    <span className="text-xs text-gray-600">Cues Applied:</span>
                    <div className="flex flex-wrap gap-1 mt-1">
                      {citations.eq_enhancement.cues_applied.map((cue, idx) => (
                        <Badge key={idx} className="bg-pink-100 text-pink-700 text-xs capitalize">
                          {cue.replace('_', ' ')}
                        </Badge>
                      ))}
                    </div>
                  </div>
                )}

                {/* Coaching Move Type */}
                {citations.eq_enhancement.move_type && (
                  <div className="text-xs">
                    <span className="text-gray-600">Coaching Move:</span>
                    <Badge className="ml-1 bg-purple-100 text-purple-700 text-xs capitalize">
                      {citations.eq_enhancement.move_type.replace(/_/g, ' ')}
                    </Badge>
                  </div>
                )}

                {/* Examples Used */}
                <div className="text-xs">
                  <span className="text-gray-600">Real coaching examples used:</span>
                  <span className="ml-1 font-semibold">{citations.eq_enhancement.examples_used_count}</span>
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
              <ul className="space-y-3 ml-6">
                {citations.intel_types.map((intel, idx) => (
                  <li key={idx} className="text-gray-700 bg-purple-50 p-3 rounded">
                    <div className="flex items-start gap-2">
                      <Badge className="bg-purple-100 text-purple-700 text-xs font-mono">
                        {intel.type_id || intel.type}
                      </Badge>
                      <div className="flex-1">
                        <div className="flex items-center gap-2 flex-wrap">
                          <span className="text-xs font-medium">{intel.name || intel.description}</span>
                          {intel.fidelity && (
                            <Badge className="bg-green-100 text-green-700 text-xs">
                              {(intel.fidelity * 100).toFixed(0)}% fidelity
                            </Badge>
                          )}
                          {intel.sources && (
                            <Badge className="bg-blue-100 text-blue-700 text-xs">
                              {intel.sources} sources
                            </Badge>
                          )}
                        </div>
                        {!intel.name && <p className="text-xs text-gray-600 mt-1">{intel.description}</p>}
                        {intel.result && (
                          <p className="text-xs text-gray-600 mt-1 font-semibold">→ {intel.result}</p>
                        )}
                        {intel.framework && (
                          <p className="text-xs text-gray-500 mt-1 italic">Framework: {intel.framework}</p>
                        )}

                        {/* v2.4.0: Show detailed execution metrics */}
                        {intel.details && (
                          <div className="mt-2 bg-white p-2 rounded border border-purple-200">
                            <p className="text-xs font-semibold text-purple-900 mb-1">Execution Details:</p>
                            <div className="grid grid-cols-2 gap-x-4 gap-y-1 text-xs">
                              {intel.details.extraction_method && (
                                <div><span className="text-gray-500">Method:</span> <span className="font-mono">{intel.details.extraction_method}</span></div>
                              )}
                              {intel.details.confidence_threshold && (
                                <div><span className="text-gray-500">Threshold:</span> <span className="font-mono">{intel.details.confidence_threshold}</span></div>
                              )}
                              {intel.details.phase_name && (
                                <div><span className="text-gray-500">Phase:</span> <span className="font-semibold">{intel.details.phase_name}</span></div>
                              )}
                              {intel.details.current_layer !== undefined && (
                                <div><span className="text-gray-500">Layer:</span> <span className="font-mono">{intel.details.current_layer}/{intel.details.total_layers}</span></div>
                              )}
                              {intel.details.framework_name && (
                                <div className="col-span-2"><span className="text-gray-500">Framework:</span> <span className="font-semibold">{intel.details.framework_name}</span></div>
                              )}
                              {intel.details.framework_purpose && (
                                <div className="col-span-2 text-gray-600 italic">{intel.details.framework_purpose}</div>
                              )}
                              {intel.details.coaching_fidelity && (
                                <div><span className="text-gray-500">Fidelity:</span> <span className="font-mono text-green-700">{intel.details.coaching_fidelity}</span></div>
                              )}
                              {intel.details.success_rate && (
                                <div><span className="text-gray-500">Success Rate:</span> <span className="font-mono text-green-700">{intel.details.success_rate}</span></div>
                              )}
                              {intel.details.usage_count !== undefined && (
                                <div><span className="text-gray-500">Usage:</span> <span className="font-mono">{intel.details.usage_count} times</span></div>
                              )}
                              {intel.details.source_sessions && (
                                <div><span className="text-gray-500">Sources:</span> <span className="font-mono">{intel.details.source_sessions} sessions</span></div>
                              )}
                            </div>
                            {intel.details.source_references && intel.details.source_references.length > 0 && (
                              <div className="mt-2">
                                <p className="text-xs text-gray-500 mb-1">Source Sessions:</p>
                                <div className="flex flex-wrap gap-1">
                                  {intel.details.source_references.map((ref, refIdx) => (
                                    <Badge key={refIdx} className="bg-gray-100 text-gray-600 text-xs">{ref}</Badge>
                                  ))}
                                </div>
                              </div>
                            )}
                          </div>
                        )}

                        {/* v2.4.0: Source Code Provenance */}
                        {intel.source_code && (
                          <div className="mt-3 p-2 bg-gray-50 border border-gray-200 rounded text-xs">
                            <div className="font-semibold text-gray-700 mb-1">📍 Source Provenance</div>
                            <div className="space-y-1">
                              <div><span className="text-gray-500">File:</span> <code className="ml-1 font-mono text-xs bg-white px-1 py-0.5 rounded">{intel.source_code}:{intel.source_line}</code></div>
                              {intel.source_logic && (
                                <div><span className="text-gray-500">Logic:</span> <span className="ml-1">{intel.source_logic}</span></div>
                              )}
                              {intel.database_table && (
                                <div><span className="text-gray-500">Database:</span> <code className="ml-1 font-mono text-xs bg-white px-1 py-0.5 rounded">{intel.database_table}</code></div>
                              )}
                              {intel.runtime_values && Object.keys(intel.runtime_values).length > 0 && (
                                <div className="mt-2">
                                  <div className="text-gray-500 mb-1">Runtime Values:</div>
                                  <div className="grid grid-cols-2 gap-1 text-xs">
                                    {Object.entries(intel.runtime_values).map(([key, value]) => (
                                      <div key={key} className="flex gap-1">
                                        <span className="text-gray-600">{key}:</span>
                                        <span className="font-mono">{typeof value === 'object' ? JSON.stringify(value) : String(value)}</span>
                                      </div>
                                    ))}
                                  </div>
                                </div>
                              )}
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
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
