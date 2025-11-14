'use client';

/**
 * Assessment Agent Page
 *
 * Main interface for the Assessment Agent.
 * Demonstrates Phase 2 components in action.
 *
 * Features:
 * - Profile assessment via chat
 * - Gap analysis display
 * - IvyScore visualization
 * - Multi-step profile intake (if needed)
 */

import { useState, useEffect } from 'react';
import { useStudent } from '@/lib/context';
import { api } from '@/lib/api/endpoints';
import {
  Card,
  CardHeader,
  CardBody,
  Badge,
  Button,
  Loading,
  Skeleton,
} from '@/components/primitives';
import {
  AgentChat,
  IvyScoreChart,
  GapAnalysisGrid,
  ChatMessage,
  IvyScoreData,
  GapDimension,
} from '@/components/agent-ui';
import { DebugTraceViewer } from '@/components/assessment/DebugTraceViewer';
import { CitationDisplay } from '@/components/assessment/CitationDisplay';

export default function AssessmentPage() {
  const { student, loading } = useStudent();

  // ✅ Start with EMPTY messages - backend provides welcome
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isTyping, setIsTyping] = useState(false);
  const [isLoadingWelcome, setIsLoadingWelcome] = useState(true);
  const [ivyScoreData, setIvyScoreData] = useState<IvyScoreData | null>(null);
  const [gapAnalysis, setGapAnalysis] = useState<GapDimension[]>([]);
  const [dataLoading, setDataLoading] = useState(true);

  // ✅ Load conversation state (existing or trigger welcome for new)
  useEffect(() => {
    let isSubscribed = true;  // ✅ Prevent race conditions from double-render

    const sleep = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

    const verifyStateVersion = async (retryCount = 0): Promise<boolean> => {
      const expectedVersion = sessionStorage.getItem('expected_state_version');

      if (!expectedVersion) {
        console.log('[STATE] No version to verify, loading normally');
        return true; // No verification needed
      }

      if (!student?.id) return false;

      try {
        const status = await api.assessment.getStatus(student.id);

        if (status.state_version === expectedVersion) {
          console.log('[STATE] ✓ Version verified:', expectedVersion);
          sessionStorage.removeItem('expected_state_version');
          return true;
        }

        // Version mismatch - retry up to 5 times
        if (retryCount < 5) {
          console.log('[STATE] Version mismatch, retrying...', {
            expected: expectedVersion,
            actual: status.state_version,
            attempt: retryCount + 1
          });
          await sleep(100);
          return verifyStateVersion(retryCount + 1);
        }

        // Give up after 5 retries
        console.warn('[STATE] ⚠ Version verification timeout after 5 retries');
        sessionStorage.removeItem('expected_state_version');
        return true; // Proceed anyway
      } catch (error) {
        console.error('[STATE] Verification error:', error);
        return true; // Proceed on error
      }
    };

    const loadConversation = async () => {
      if (!student?.id) return;

      setIsLoadingWelcome(true);

      try {
        // NEW: Verify state version before loading
        const versionVerified = await verifyStateVersion();
        if (!versionVerified || !isSubscribed) return;

        // First, check if conversation state exists
        const stateResponse = await api.assessment.getStatus(student.id);

        // ✅ Check if still subscribed (component not unmounted)
        if (!isSubscribed) return;

        if (stateResponse.message_count > 0 && stateResponse.conversation_history?.length > 0) {
          // ✅ Existing conversation - load history
          console.log('Loading existing conversation:', stateResponse.message_count, 'messages');

          const loadedMessages: ChatMessage[] = stateResponse.conversation_history.map((msg: any, idx: number) => ({
            id: (idx + 1).toString(),
            role: msg.role === 'user' ? 'user' : 'agent',
            content: msg.content,
            timestamp: new Date(msg.timestamp || Date.now()),
            agentType: msg.role === 'assistant' ? 'assessment' : undefined,
          }));

          setMessages(loadedMessages);
        } else {
          // ✅ New conversation - trigger welcome
          console.log('New conversation - triggering welcome');

          const response = await api.assessment.sendMessage(student.id, 'Hi');

          // ✅ Check if still subscribed after async call
          if (!isSubscribed) return;

          const welcomeMessage: ChatMessage = {
            id: '1',
            role: 'agent',
            content: response.response,  // ✅ Backend's structured welcome
            timestamp: new Date(),
            agentType: 'assessment',
            citations: response.citations,  // v1.5: Include citations
          };

          setMessages([welcomeMessage]);
        }
      } catch (error) {
        console.error('Error loading conversation:', error);
        console.error('Error details:', {
          message: error?.message,
          status: error?.status,
          details: error?.details,
          studentId: student?.id,
          type: typeof error,
          keys: error ? Object.keys(error) : []
        });

        if (!isSubscribed) return;

        // Fallback message if backend fails
        const fallbackMessage: ChatMessage = {
          id: '1',
          role: 'agent',
          content: 'Welcome! I had trouble loading. Please refresh the page.',
          timestamp: new Date(),
          agentType: 'assessment',
        };

        setMessages([fallbackMessage]);
      } finally {
        if (isSubscribed) {
          setIsLoadingWelcome(false);
        }
      }
    };

    loadConversation();

    // ✅ Cleanup function - prevents double API calls in StrictMode
    return () => {
      isSubscribed = false;
    };
  }, [student?.id]);

  // Fetch IvyScore and gap analysis data from API
  useEffect(() => {
    const fetchData = async () => {
      if (!student?.id) return;

      setDataLoading(true);
      try {
        // Fetch IvyScore data
        const ivyScoreResponse = await api.student.getIvyScore(student.id);

        // Transform API response to IvyScoreData format
        const transformedIvyScore: IvyScoreData = {
          overall: ivyScoreResponse.current || 7.2,
          dimensions: [
            { name: 'Academic', score: ivyScoreResponse.dimensions?.academic || 7.5, weight: 30 },
            { name: 'Extracurricular', score: ivyScoreResponse.dimensions?.extracurricular || 6.8, weight: 25 },
            { name: 'Leadership', score: ivyScoreResponse.dimensions?.leadership || 7.0, weight: 20 },
            { name: 'Awards', score: ivyScoreResponse.dimensions?.awards || 6.0, weight: 15 },
            { name: 'Essays', score: ivyScoreResponse.dimensions?.essays || 7.5, weight: 10 },
            { name: 'Recommendations', score: ivyScoreResponse.dimensions?.recommendations || 7.0, weight: 0 },
          ],
          history: ivyScoreResponse.history || [],
        };
        setIvyScoreData(transformedIvyScore);

        // Fetch gap analysis (placeholder - would use actual endpoint when available)
        // For now, use the backend-provided data or empty array
        setGapAnalysis([]);
      } catch (error) {
        console.error('Error fetching assessment data:', error);
        // Set fallback data on error
        setIvyScoreData({
          overall: student?.ivyScore?.current || 7.2,
          dimensions: [
            { name: 'Academic', score: 7.5, weight: 30 },
            { name: 'Extracurricular', score: 6.8, weight: 25 },
            { name: 'Leadership', score: 7.0, weight: 20 },
            { name: 'Awards', score: 6.0, weight: 15 },
            { name: 'Essays', score: 7.5, weight: 10 },
          ],
          history: [],
        });
      } finally {
        setDataLoading(false);
      }
    };

    fetchData();
  }, [student?.id]);

  /**
   * Handle sending a message to the agent
   */
  const handleSendMessage = async (content: string) => {
    if (!student?.id) {
      console.error('No student ID available');
      return;
    }

    // Add user message
    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      role: 'user',
      content,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMessage]);

    // Show agent typing
    setIsTyping(true);

    try {
      // Call real backend API
      const response = await api.assessment.sendMessage(student.id, content);

      const agentMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'agent',
        content: response.response,
        timestamp: new Date(),
        agentType: 'assessment',
        citations: response.citations, // v1.5: Include intelligence citations
      };

      setMessages((prev) => [...prev, agentMessage]);
    } catch (error) {
      console.error('Error sending message to assessment agent:', error);

      // Show error message to user
      const errorMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'agent',
        content: 'Sorry, I encountered an error processing your message. Please try again.',
        timestamp: new Date(),
        agentType: 'assessment',
      };

      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsTyping(false);
    }
  };

  // ✅ Show loading while fetching welcome message OR initial data
  if (loading || dataLoading || isLoadingWelcome) {
    return (
      <div className="container mx-auto px-4 py-8">
        <Skeleton height="3rem" className="mb-6" />
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <Skeleton height="400px" className="lg:col-span-2" />
          <Skeleton height="400px" />
        </div>
        {isLoadingWelcome && (
          <div className="mt-4 text-center text-sm text-gray-500">
            Loading Assessment Agent...
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Page Header */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <h1 className="text-3xl font-bold text-gray-900">
            Assessment Agent
          </h1>
          <Badge agentType="assessment" size="lg">
            AS
          </Badge>
        </div>
        <p className="text-gray-600">
          Analyze your profile, identify gaps, and get personalized recommendations
        </p>
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        {/* Chat Interface (2/3 width) */}
        <div className="lg:col-span-2">
          <div className="h-[600px] border border-border-light rounded-lg overflow-hidden bg-white shadow-sm">
            <AgentChat
              agentType="assessment"
              agentName="Assessment Agent"
              messages={messages}
              onSendMessage={handleSendMessage}
              isTyping={isTyping}
              placeholder="Share your academic background..."
            />
          </div>
        </div>

        {/* IvyScore Chart (1/3 width) */}
        <div>
          {ivyScoreData && (
            <IvyScoreChart
              data={ivyScoreData}
              showDimensions={true}
              showHistory={true}
            />
          )}
        </div>
      </div>

      {/* Gap Analysis Section */}
      {gapAnalysis.length > 0 && (
        <div className="mb-8">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h2 className="text-2xl font-bold text-gray-900">
                Gap Analysis
              </h2>
              <p className="text-gray-600 text-sm mt-1">
                Areas where you can improve to reach your target score
              </p>
            </div>
            <Button variant="outline" size="sm">
              View Full Report
            </Button>
          </div>

          <GapAnalysisGrid dimensions={gapAnalysis} />
        </div>
      )}

      {/* Debug Trace Viewer - Development Only */}
      {process.env.NEXT_PUBLIC_ENABLE_TRACES === 'true' && student?.id && (
        <div className="mb-8">
          <div className="mb-6">
            <h2 className="text-2xl font-bold text-gray-900">
              Debug Traces
            </h2>
            <p className="text-gray-600 text-sm mt-1">
              Real-time view of Assessment Agent operations and decision-making
            </p>
          </div>
          <DebugTraceViewer
            studentId={student.id}
            autoRefresh={true}
            refreshInterval={5000}
          />
        </div>
      )}

      {/* Action Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card variant="interactive">
          <CardHeader title="Complete Profile" />
          <CardBody>
            <p className="text-sm text-gray-600 mb-4">
              Fill out your complete academic and extracurricular profile for better analysis
            </p>
            <Button variant="primary" size="sm" fullWidth>
              Start Profile
            </Button>
          </CardBody>
        </Card>

        <Card variant="interactive">
          <CardHeader title="Schedule Deep Dive" />
          <CardBody>
            <p className="text-sm text-gray-600 mb-4">
              Book a comprehensive assessment session for detailed analysis
            </p>
            <Button variant="primary" size="sm" fullWidth>
              Schedule Now
            </Button>
          </CardBody>
        </Card>

        <Card variant="interactive">
          <CardHeader title="View History" />
          <CardBody>
            <p className="text-sm text-gray-600 mb-4">
              See how your profile has evolved and track improvements over time
            </p>
            <Button variant="outline" size="sm" fullWidth>
              View Timeline
            </Button>
          </CardBody>
        </Card>
      </div>
    </div>
  );
}
