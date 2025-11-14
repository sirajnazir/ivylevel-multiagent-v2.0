'use client';

/**
 * Assessment Agent Page - V2.0
 *
 * Comprehensive student assessment using v2.0 agent architecture.
 * Uses V2 Agent API for real-time coaching.
 *
 * Features:
 * - 4-phase assessment (Foundation → Academics → Activities → Synthesis)
 * - Fact extraction and intelligence gathering
 * - Phase progression tracking
 * - Natural conversation flow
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
} from '@/components/primitives';
import { ChatMessage } from '@/components/agent-ui';

export default function AssessmentPage() {
  const { student, loading } = useStudent();
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [agentStatus, setAgentStatus] = useState<any>(null);
  const [metadata, setMetadata] = useState<any>(null);

  // Load agent welcome message and metadata
  useEffect(() => {
    if (!student?.id) return;

    const loadAgent = async () => {
      try {
        // Get metadata
        const metadataResponse = await api.agentV2.getMetadata('assessment');
        setMetadata(metadataResponse);

        // Get status
        const statusResponse = await api.agentV2.getStatus('assessment', student.id);
        setAgentStatus(statusResponse);

        // Send empty message to trigger welcome
        const response = await api.agentV2.chat('assessment', '', student.id, student.first_name);

        setMessages([
          {
            role: 'assistant',
            content: response.response,
            timestamp: new Date().toISOString(),
          }
        ]);
      } catch (error) {
        console.error('[Assessment] Failed to load agent:', error);
      }
    };

    loadAgent();
  }, [student?.id, student?.first_name]);

  const handleSendMessage = async () => {
    if (!inputMessage.trim() || !student?.id) return;

    const userMessage: ChatMessage = {
      role: 'user',
      content: inputMessage.trim(),
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsTyping(true);

    try {
      const response = await api.agentV2.chat(
        'assessment',
        userMessage.content,
        student.id,
        student.first_name
      );

      const assistantMessage: ChatMessage = {
        role: 'assistant',
        content: response.response,
        timestamp: new Date().toISOString(),
      };

      setMessages(prev => [...prev, assistantMessage]);

      // Update status
      if (response.phase) {
        setAgentStatus((prev: any) => ({
          ...prev,
          current_phase: response.phase,
        }));
      }
    } catch (error) {
      console.error('[Assessment] Chat error:', error);
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'I apologize, but I encountered an error. Please try again.',
        timestamp: new Date().toISOString(),
      }]);
    } finally {
      setIsTyping(false);
    }
  };

  if (loading || !student) {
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
              v2.0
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
        <p className="text-xs text-gray-400 mt-1">
          backend/agents/v2/assessment_agent_v2.py (Universal v2.0 API)
        </p>
      </div>

      {/* Main Chat Interface */}
      <Card>
        <CardHeader>
          <h2 className="text-xl font-semibold">Chat with Assessment Agent</h2>
          {agentStatus && (
            <div className="flex gap-4 mt-2 text-sm text-gray-600">
              <span>Facts Extracted: {agentStatus.facts_extracted || 0}</span>
              <span>Conversation Turns: {agentStatus.conversation_turns || 0}</span>
            </div>
          )}
        </CardHeader>
        <CardBody>
          {/* Messages */}
          <div className="space-y-4 mb-4 h-96 overflow-y-auto">
            {messages.map((msg, idx) => (
              <div
                key={idx}
                className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-[80%] rounded-lg p-4 ${
                    msg.role === 'user'
                      ? 'bg-indigo-600 text-white'
                      : 'bg-gray-100 text-gray-900'
                  }`}
                >
                  <p className="whitespace-pre-wrap">{msg.content}</p>
                </div>
              </div>
            ))}
            {isTyping && (
              <div className="flex justify-start">
                <div className="bg-gray-100 rounded-lg p-4">
                  <div className="flex gap-1">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" />
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-100" />
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-200" />
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Input */}
          <div className="flex gap-2">
            <input
              type="text"
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
              placeholder="Share your academic background, interests, and goals..."
              className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
              disabled={isTyping}
            />
            <Button
              onClick={handleSendMessage}
              disabled={!inputMessage.trim() || isTyping}
            >
              Send
            </Button>
          </div>
        </CardBody>
      </Card>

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
          </CardBody>
        </Card>
      )}
    </div>
  );
}
