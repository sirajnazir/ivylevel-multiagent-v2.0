'use client';

/**
 * Assessment Agent Page - V3.2.0
 *
 * Features:
 * - Hybrid architecture (Database + Python + LLM + EQ)
 * - Dynamic version display from backend
 * - Full citation transparency with TYPE-080 metadata
 * - EQ enhancement v2.3.0
 * - Question loop prevention v2.1.3
 * - Comprehensive debug traces
 * - MVA Optimization v3.2.0 (Intake form + Progress visualization)
 *
 * Version: v3.2.0 (MVA Optimization - 10-Minute Assessment)
 */

import { useState, useEffect } from 'react';
import { useStudent } from '@/lib/context';
import { api } from '@/lib/api/endpoints';
import {
  Card,
  CardHeader,
  CardBody,
  Badge,
  Loading,
} from '@/components/primitives';
import { AgentChat, ChatMessage } from '@/components/agent-ui/AgentChat';
import { IntakeForm, IntakeFormData } from '@/components/assessment/IntakeForm';
import { MVAProgressVisualization } from '@/components/assessment/MVAProgressVisualization';

export default function AssessmentPage() {
  const { student, loading } = useStudent();
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isTyping, setIsTyping] = useState(false);
  const [agentStatus, setAgentStatus] = useState<any>(null);
  const [metadata, setMetadata] = useState<any>(null);
  const [welcomeSent, setWelcomeSent] = useState(false);
  const [debugTraces, setDebugTraces] = useState<any[]>([]); // ✅ Accumulate debug traces
  const [agentVersion, setAgentVersion] = useState<string>('loading...'); // ✅ v2.4.0: Dynamic version

  // ✅ v3.2.0: Intake form state
  const [showIntakeForm, setShowIntakeForm] = useState(false);
  const [intakeCompleted, setIntakeCompleted] = useState(false);
  const [mvaProgress, setMvaProgress] = useState<any>(null);

  // ✅ v2.4.0: Load version info on mount
  useEffect(() => {
    const loadVersion = async () => {
      try {
        const response = await fetch('http://localhost:8000/api/version');
        const versionInfo = await response.json();
        setAgentVersion(`v${versionInfo.agent}`);
        console.log('[Assessment] Version loaded:', versionInfo);
      } catch (error) {
        console.error('[Assessment] Failed to load version:', error);
        setAgentVersion('v3.2.0'); // Fallback
      }
    };
    loadVersion();
  }, []);

  // ✅ v3.2.0: Check intake form status on mount
  useEffect(() => {
    const studentId = student?.id || 'new-huda';

    const checkIntakeStatus = async () => {
      try {
        const status = await api.intake.getStatus(studentId);
        console.log('[Assessment] Intake status:', status);

        setMvaProgress(status.mva_status);

        // Show intake form if MVA is not complete (< 4 facts)
        if (!status.mva_status.can_skip_to_strategy) {
          setShowIntakeForm(true);
          setIntakeCompleted(false);
        } else {
          setShowIntakeForm(false);
          setIntakeCompleted(true);
        }
      } catch (error) {
        console.error('[Assessment] Failed to check intake status:', error);
        // On error, show intake form to be safe
        setShowIntakeForm(true);
      }
    };

    checkIntakeStatus();
  }, [student]);

  // ✅ v3.2.0: Handle intake form completion
  const handleIntakeComplete = async (data: IntakeFormData) => {
    console.log('[Assessment] Intake form completed:', data);
    setShowIntakeForm(false);
    setIntakeCompleted(true);

    // Refresh MVA progress
    try {
      const status = await api.intake.getStatus(data.student_id);
      setMvaProgress(status.mva_status);
      console.log('[Assessment] MVA progress updated:', status.mva_status);
    } catch (error) {
      console.error('[Assessment] Failed to refresh MVA progress:', error);
    }
  };

  // ✅ v3.2.0: Handle intake form skip
  const handleIntakeSkip = () => {
    console.log('[Assessment] Intake form skipped');
    setShowIntakeForm(false);
    setIntakeCompleted(true);
  };

  // Load agent metadata, status, and welcome message
  useEffect(() => {
    // ✅ v3.1: Use effective student ID (defaults to 'new-huda')
    const studentId = student?.id || 'new-huda';
    const studentName = student?.firstName || 'Huda';

    // ✅ v3.2.0: Only load welcome if intake is complete
    if (welcomeSent || !intakeCompleted) return;

    const loadAgent = async () => {
      try {
        console.log('[Assessment] Loading agent for student:', studentId);

        // ✅ v3.2.0: Reset moved to landing page to preserve intake form facts
        // Test account reset now happens on app load, not here

        // Get metadata
        const metadataResponse = await api.agentV2.getMetadata('assessment');
        setMetadata(metadataResponse);
        console.log('[Assessment] Metadata loaded');

        // Get status
        const statusResponse = await api.agentV2.getStatus('assessment', studentId);
        setAgentStatus(statusResponse);
        console.log('[Assessment] Status loaded');

        // ✅ FIX #1: Proactively fetch welcome message
        console.log('[Assessment] Fetching welcome message...');
        setIsTyping(true);

        const response = await api.agentV2.chat(
          'assessment',
          '', // Empty message triggers welcome
          studentId,
          studentName
        );

        console.log('[Assessment] Welcome response received:', response);
        console.log('[Assessment] Citations:', response.metadata?.citations);
        console.log('[Assessment] Suggestions:', response.metadata?.suggested_responses); // v3.3.0

        // ✅ FIX #3: Use correct interface matching AgentChat
        const welcomeMessage: ChatMessage = {
          id: `msg-${Date.now()}`,      // ✅ Add unique ID
          role: 'agent',                  // ✅ Use 'agent' not 'assistant'
          content: response.response,
          timestamp: new Date(),          // ✅ Use Date object not string
          agentType: 'assessment',
          citations: response.metadata?.citations, // ✅ Include citations
          suggestions: response.metadata?.suggested_responses, // v3.3.0: Smart suggestions
        };

        console.log('[Assessment] Setting welcome message:', welcomeMessage);
        setMessages([welcomeMessage]);
        setWelcomeSent(true); // ✅ Prevent duplicate welcome
        console.log('[Assessment] ✅ Welcome message set');

        // ✅ Initialize debug traces from welcome
        if (response.metadata?.debug_traces && response.metadata.debug_traces.length > 0) {
          setDebugTraces(response.metadata.debug_traces);
          console.log('[Assessment] Initial debug traces loaded:', response.metadata.debug_traces.length);
        }
      } catch (error) {
        console.error('[Assessment] Failed to load agent:', error);
      } finally {
        setIsTyping(false);
      }
    };

    loadAgent();
  }, [welcomeSent, intakeCompleted]); // ✅ v3.2.0: Trigger welcome after intake complete

  /**
   * Handle sending a message
   */
  const handleSendMessage = async (content: string) => {
    // ✅ v3.1: Use effective student ID (defaults to 'new-huda')
    const studentId = student?.id || 'new-huda';
    const studentName = student?.firstName || 'Huda';

    if (!content.trim()) return;

    console.log('[Assessment] Sending message:', content);

    // ✅ FIX: Add user message FIRST (before API call)
    const userMessage: ChatMessage = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: content.trim(),
      timestamp: new Date(),
      agentType: 'assessment',
    };

    setMessages(prev => [...prev, userMessage]);
    setIsTyping(true);

    try {
      const response = await api.agentV2.chat(
        'assessment',
        content,
        studentId,
        studentName
      );

      console.log('[Assessment] Response received:', response);
      console.log('[Assessment] Citations:', response.metadata?.citations);
      console.log('[Assessment] Debug Traces:', response.metadata?.debug_traces);
      console.log('[Assessment] Suggestions:', response.metadata?.suggested_responses); // v3.3.0

      // ✅ FIX #3: Proper interface with citations and debug_traces
      const assistantMessage: ChatMessage = {
        id: `agent-${Date.now()}`,
        role: 'agent',
        content: response.response,
        timestamp: new Date(),
        agentType: 'assessment',
        citations: response.metadata?.citations, // ✅ Include citations
        suggestions: response.metadata?.suggested_responses, // v3.3.0: Smart suggestions
      };

      setMessages(prev => [...prev, assistantMessage]);

      // ✅ Accumulate debug traces (longitudinally)
      if (response.metadata?.debug_traces && response.metadata.debug_traces.length > 0) {
        setDebugTraces(prev => [...prev, ...response.metadata.debug_traces]);
        console.log('[Assessment] Debug traces accumulated:', response.metadata.debug_traces.length);
      }

      // Update status
      if (response.phase) {
        setAgentStatus((prev: any) => ({
          ...prev,
          current_phase: response.phase,
        }));
      }

      // ✅ v3.2.0: Update MVA progress after each message
      try {
        const status = await api.intake.getStatus(studentId);
        setMvaProgress(status.mva_status);
        console.log('[Assessment] MVA progress updated:', status.mva_status);
      } catch (error) {
        console.error('[Assessment] Failed to update MVA progress:', error);
      }
    } catch (error) {
      console.error('[Assessment] Chat error:', error);

      // Error message
      const errorMessage: ChatMessage = {
        id: `msg-${Date.now()}`,
        role: 'agent',
        content: 'I apologize, but I encountered an error. Please try again.',
        timestamp: new Date(),
        agentType: 'assessment',
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsTyping(false);
    }
  };

  // ✅ v3.1: Don't block on student loading - use default student ID
  const effectiveStudentId = student?.id || 'new-huda';
  const effectiveStudentName = student?.firstName || 'Huda';

  // Only show loading if we're explicitly waiting for something
  if (loading && !student && effectiveStudentId !== 'new-huda') {
    return (
      <div className="flex items-center justify-center h-screen">
        <Loading size="lg" />
      </div>
    );
  }

  return (
    <div className="container mx-auto p-6 max-w-6xl">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center gap-3">
            <h1 className="text-3xl font-bold">Assessment Agent</h1>
            <Badge variant="success" size="sm">
              {agentVersion}
            </Badge>
          </div>
          {agentStatus && (
            <Badge variant="primary">
              Phase: {agentStatus.current_phase || 'foundation'}
            </Badge>
          )}
        </div>
        <p className="text-gray-600">
          {metadata?.description || 'Comprehensive student assessment across 27 intelligence layers'}
        </p>
        <div className="flex items-center gap-2 mt-2">
          <p className="text-xs text-gray-400">
            backend/agents/v2/assessment_agent_v2.py
          </p>
          {messages.length > 0 && (
            <Badge variant="secondary" size="sm">
              {messages.length} messages
            </Badge>
          )}
        </div>
      </div>

      {/* ✅ v3.2.0: Conditional rendering - Intake form OR Chat */}
      {showIntakeForm ? (
        <IntakeForm
          studentId={effectiveStudentId}
          studentName={effectiveStudentName}
          onComplete={handleIntakeComplete}
          onSkip={handleIntakeSkip}
        />
      ) : (
        <>
          {/* MVA Progress Visualization */}
          {mvaProgress && (
            <div className="mb-4">
              <MVAProgressVisualization
                count={mvaProgress.count}
                total={mvaProgress.total}
                percentage={mvaProgress.percentage}
                canSkipToStrategy={mvaProgress.can_skip_to_strategy}
                collected={mvaProgress.collected}
                missing={mvaProgress.missing}
              />
            </div>
          )}

          {/* Chat Interface */}
          <Card className="h-[700px]">
            <AgentChat
              agentType="assessment"
              agentName="Assessment Agent"
              messages={messages}
              onSendMessage={handleSendMessage}
              isTyping={isTyping}
              placeholder="Share your academic background, interests, and goals..."
            />
          </Card>
        </>
      )}

      {/* Metadata Card */}
      {metadata && (
        <Card className="mt-6">
          <CardHeader>
            <h3 className="text-lg font-semibold">Agent Information</h3>
          </CardHeader>
          <CardBody>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-sm text-gray-600">Intelligence Types</p>
                <p className="font-semibold">{metadata.intelligence_types?.length || 0} types</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Phases</p>
                <div className="flex gap-2 mt-1">
                  {metadata.phases?.map((phase: string) => (
                    <Badge key={phase} variant="secondary" size="sm">
                      {phase}
                    </Badge>
                  ))}
                </div>
              </div>
            </div>
            {agentStatus && (
              <div className="mt-4 pt-4 border-t">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <p className="text-sm text-gray-600">Facts Extracted</p>
                    <p className="font-semibold">{agentStatus.facts_extracted || 0}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Conversation Turns</p>
                    <p className="font-semibold">{agentStatus.conversation_turns || 0}</p>
                  </div>
                </div>
              </div>
            )}
          </CardBody>
        </Card>
      )}

      {/* Debug Info (only for new-huda) */}
      {effectiveStudentId === 'new-huda' && (
        <Card className="mt-6 bg-yellow-50 border-yellow-200">
          <CardHeader>
            <h3 className="text-lg font-semibold text-yellow-900">Debug Info</h3>
          </CardHeader>
          <CardBody>
            <div className="space-y-2 text-sm font-mono">
              <div>Student ID: {effectiveStudentId}</div>
              <div>Welcome Sent: {welcomeSent ? '✅ Yes' : '❌ No'}</div>
              <div>Messages: {messages.length}</div>
              <div>Is Typing: {isTyping ? 'Yes' : 'No'}</div>
              <div>Phase: {agentStatus?.current_phase || 'N/A'}</div>
              <div>
                Citations in last message: {
                  messages.length > 0 && messages[messages.length - 1].citations
                    ? '✅ Yes'
                    : '❌ No'
                }
              </div>
              <div>Debug Traces: {debugTraces.length} events</div>
            </div>

            {/* Debug Traces Viewer - v2.4.0: Hybrid Architecture Flow */}
            {debugTraces.length > 0 && (
              <div className="mt-4 pt-4 border-t border-yellow-300">
                <h4 className="text-sm font-semibold text-yellow-900 mb-2">
                  Hybrid Architecture Execution Log ({debugTraces.length} events)
                </h4>
                <div className="max-h-96 overflow-y-auto space-y-1">
                  {debugTraces.map((trace, idx) => {
                    // Extract step number and component from HYBRID traces
                    const isHybridStep = trace.category === 'HYBRID' && trace.metadata?.step;
                    const stepLabel = isHybridStep ? `Step ${trace.metadata.step}/6` : trace.category;
                    const componentLabel = isHybridStep && trace.metadata?.component ? trace.metadata.component : '';

                    return (
                      <div key={idx} className="bg-white/50 p-2 rounded">
                        <div className="flex gap-2 text-xs">
                          <span className="text-gray-500 font-mono whitespace-nowrap">
                            {trace.elapsed_ms}ms
                          </span>
                          <span className={`px-2 py-0.5 rounded font-semibold whitespace-nowrap ${
                            trace.category === 'API' ? 'bg-gray-200 text-gray-800' :
                            trace.category === 'MESSAGE' ? 'bg-cyan-200 text-cyan-800' :
                            trace.category === 'INTEL' ? 'bg-purple-200 text-purple-800' :
                            trace.category === 'VALIDATION' ? 'bg-amber-200 text-amber-800' :
                            trace.category === 'HYBRID' ? 'bg-green-200 text-green-900' :
                            trace.category === 'EQ' ? 'bg-pink-200 text-pink-800' :
                            'bg-blue-200 text-blue-800'
                          }`}>
                            {stepLabel}
                          </span>
                          {componentLabel && (
                            <span className="px-2 py-0.5 rounded bg-blue-100 text-blue-700 text-xs font-semibold">
                              {componentLabel}
                            </span>
                          )}
                          <span className="text-gray-700 flex-1">{trace.message}</span>
                        </div>
                        {/* Show file/table info for HYBRID traces */}
                        {trace.metadata?.file && (
                          <div className="mt-1 ml-16 text-xs text-gray-600">
                            <code className="bg-gray-100 px-1 py-0.5 rounded">{trace.metadata.file}</code>
                            {trace.metadata.table && (
                              <span className="ml-2">→ <code className="bg-gray-100 px-1 py-0.5 rounded">{trace.metadata.table}</code></span>
                            )}
                            {trace.metadata.database_table && (
                              <span className="ml-2">→ <code className="bg-gray-100 px-1 py-0.5 rounded">{trace.metadata.database_table}</code></span>
                            )}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
          </CardBody>
        </Card>
      )}
    </div>
  );
}
