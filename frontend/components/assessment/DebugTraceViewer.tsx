"use client"

/**
 * DebugTraceViewer - Real-time debug trace viewer for Assessment Agent
 *
 * Displays categorized debug traces with filtering and auto-refresh
 */

import React, { useState, useEffect } from 'react'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { RefreshCw, Filter, Download } from 'lucide-react'

interface DebugTrace {
  category: string
  message: string
  metadata: any
  timestamp: string
}

interface DebugTraceViewerProps {
  studentId: string
  autoRefresh?: boolean
  refreshInterval?: number
}

const CATEGORY_COLORS: Record<string, string> = {
  'STATE': 'bg-blue-500',
  'INTEL': 'bg-purple-500',
  'PHASE': 'bg-green-500',
  'DB': 'bg-yellow-500',
  'LLM': 'bg-red-500',
  'QUESTION': 'bg-indigo-500',
  'FACT': 'bg-pink-500',
  'WELCOME': 'bg-teal-500',
  'MESSAGE': 'bg-orange-500',
  'API': 'bg-gray-500'
}

export function DebugTraceViewer({
  studentId,
  autoRefresh = false,
  refreshInterval = 5000
}: DebugTraceViewerProps) {
  const [traces, setTraces] = useState<DebugTrace[]>([])
  const [loading, setLoading] = useState(false)
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  const fetchTraces = async () => {
    try {
      setLoading(true)
      setError(null)

      const url = selectedCategory
        ? `/api/assessment/student/${studentId}/traces?category=${selectedCategory}&limit=100`
        : `/api/assessment/student/${studentId}/traces?limit=100`

      const response = await fetch(url)

      if (!response.ok) {
        throw new Error(`Failed to fetch traces: ${response.statusText}`)
      }

      const data = await response.json()
      setTraces(data.traces || [])
    } catch (err: any) {
      setError(err.message)
      console.error('Error fetching traces:', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchTraces()
  }, [studentId, selectedCategory])

  useEffect(() => {
    if (autoRefresh) {
      const interval = setInterval(fetchTraces, refreshInterval)
      return () => clearInterval(interval)
    }
  }, [autoRefresh, refreshInterval, selectedCategory])

  const exportTraces = () => {
    const json = JSON.stringify(traces, null, 2)
    const blob = new Blob([json], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `assessment_traces_${studentId}_${new Date().toISOString()}.json`
    a.click()
  }

  const categories = Array.from(new Set(traces.map(t => t.category)))

  return (
    <Card className="w-full">
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle className="text-lg">Debug Traces</CardTitle>
          <div className="flex gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={fetchTraces}
              disabled={loading}
            >
              <RefreshCw className={`h-4 w-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
              Refresh
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={exportTraces}
              disabled={traces.length === 0}
            >
              <Download className="h-4 w-4 mr-2" />
              Export
            </Button>
          </div>
        </div>

        {/* Category Filters */}
        <div className="flex flex-wrap gap-2 mt-4">
          <Button
            variant={selectedCategory === null ? "default" : "outline"}
            size="sm"
            onClick={() => setSelectedCategory(null)}
          >
            All ({traces.length})
          </Button>
          {categories.map(category => (
            <Button
              key={category}
              variant={selectedCategory === category ? "default" : "outline"}
              size="sm"
              onClick={() => setSelectedCategory(category)}
            >
              <span className={`w-2 h-2 rounded-full mr-2 ${CATEGORY_COLORS[category] || 'bg-gray-400'}`} />
              {category} ({traces.filter(t => t.category === category).length})
            </Button>
          ))}
        </div>
      </CardHeader>

      <CardContent>
        {error && (
          <div className="bg-red-50 border border-red-200 rounded p-4 mb-4">
            <p className="text-red-800 text-sm">{error}</p>
          </div>
        )}

        {traces.length === 0 && !loading && !error && (
          <div className="text-center py-8 text-gray-500">
            No traces available yet. Start a conversation to see debug traces.
          </div>
        )}

        {/* Trace List */}
        <div className="space-y-2 max-h-[600px] overflow-y-auto">
          {traces.map((trace, index) => (
            <div
              key={index}
              className="border rounded-lg p-3 hover:bg-gray-50 transition-colors"
            >
              <div className="flex items-start justify-between mb-2">
                <Badge className={`${CATEGORY_COLORS[trace.category] || 'bg-gray-500'} text-white`}>
                  {trace.category}
                </Badge>
                <span className="text-xs text-gray-500">
                  {new Date(trace.timestamp).toLocaleTimeString()}
                </span>
              </div>

              <p className="text-sm text-gray-900 mb-2">{trace.message}</p>

              {trace.metadata && Object.keys(trace.metadata).length > 0 && (
                <details className="text-xs">
                  <summary className="cursor-pointer text-gray-600 hover:text-gray-900">
                    Metadata ({Object.keys(trace.metadata).length} fields)
                  </summary>
                  <pre className="mt-2 p-2 bg-gray-100 rounded overflow-x-auto">
                    {JSON.stringify(trace.metadata, null, 2)}
                  </pre>
                </details>
              )}
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
