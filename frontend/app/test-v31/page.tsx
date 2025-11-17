'use client';

/**
 * V3.1 Context Testing Page - Minimal Implementation
 *
 * Purpose: Test Universal Context Utilization without complex UI dependencies
 * Usage: http://localhost:3000/test-v31
 */

import { useState } from 'react';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  metadata?: any;
}

export default function TestV31Page() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [contextStats, setContextStats] = useState<any>(null);

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const userMessage: Message = {
      role: 'user',
      content: input.trim()
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await fetch('http://localhost:8000/api/agents/v2/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          agent_type: 'assessment',
          student_id: 'new-huda',
          student_name: 'Huda',
          message: input.trim()
        })
      });

      const data = await response.json();
      console.log('[V3.1 Test] Response:', data);

      const assistantMessage: Message = {
        role: 'assistant',
        content: data.response,
        metadata: data.metadata
      };

      setMessages(prev => [...prev, assistantMessage]);

      // Extract context usage stats
      if (data.metadata?.context_usage) {
        setContextStats(data.metadata.context_usage);
        console.log('[V3.1 Test] Context Usage:', data.metadata.context_usage);
      }

      // Log conversation stats
      if (data.metadata?.conversation_stats) {
        console.log('[V3.1 Test] Conversation Stats:', data.metadata.conversation_stats);
      }

    } catch (error) {
      console.error('[V3.1 Test] Error:', error);
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Error: ' + (error as Error).message
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const resetConversation = async () => {
    setLoading(true);
    try {
      await fetch('http://localhost:8000/api/agents/v2/reset', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ student_id: 'new-huda' })
      });
      setMessages([]);
      setContextStats(null);
      console.log('[V3.1 Test] Conversation reset');
    } catch (error) {
      console.error('[V3.1 Test] Reset error:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">V3.1 Context Testing</h1>
              <p className="text-sm text-gray-600 mt-1">
                Test Universal Context Utilization - Student: new-huda
              </p>
            </div>
            <button
              onClick={resetConversation}
              disabled={loading}
              className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 disabled:opacity-50"
            >
              Reset Conversation
            </button>
          </div>

          {/* Context Stats */}
          {contextStats && (
            <div className="mt-4 p-4 bg-green-50 border border-green-200 rounded-lg">
              <h3 className="font-semibold text-green-900 mb-2">✅ Context Usage (v3.1)</h3>
              <div className="grid grid-cols-4 gap-4 text-sm">
                <div>
                  <span className="text-gray-600">Available:</span>
                  <span className="ml-2 font-mono font-bold text-green-700">
                    {contextStats.available}
                  </span>
                </div>
                <div>
                  <span className="text-gray-600">Used:</span>
                  <span className="ml-2 font-mono font-bold text-green-700">
                    {contextStats.used}
                  </span>
                </div>
                <div>
                  <span className="text-gray-600">Method:</span>
                  <span className="ml-2 font-mono text-xs text-gray-700">
                    {contextStats.method || 'none'}
                  </span>
                </div>
                <div>
                  <span className="text-gray-600">Warning:</span>
                  <span className={`ml-2 font-mono font-bold ${contextStats.warning ? 'text-red-600' : 'text-green-600'}`}>
                    {contextStats.warning ? 'YES ❌' : 'NO ✅'}
                  </span>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Test Instructions */}
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
          <h3 className="font-semibold text-blue-900 mb-2">📝 Test Scenario</h3>
          <p className="text-sm text-blue-800 mb-2">Send these messages in order:</p>
          <ol className="text-sm text-blue-900 space-y-1 ml-4">
            <li>1. I'm in 10th grade</li>
            <li>2. I really love computer science and math</li>
            <li>3. Especially game development</li>
            <li>4. I'm in the robotics club at school</li>
            <li>5. And I volunteer at a local coding bootcamp for kids</li>
            <li>6. <strong>What should I focus on to strengthen my profile?</strong> ← Critical test</li>
          </ol>
          <p className="text-sm text-blue-800 mt-2">
            <strong>Expected:</strong> Agent references ALL prior messages (CS, math, game dev, robotics, 10th grade)
          </p>
        </div>

        {/* Messages */}
        <div className="bg-white rounded-lg shadow-sm mb-6 h-[500px] overflow-y-auto">
          {messages.length === 0 ? (
            <div className="flex items-center justify-center h-full text-gray-400">
              No messages yet. Start the conversation above.
            </div>
          ) : (
            <div className="p-6 space-y-4">
              {messages.map((msg, idx) => (
                <div
                  key={idx}
                  className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                >
                  <div
                    className={`max-w-2xl rounded-lg p-4 ${
                      msg.role === 'user'
                        ? 'bg-blue-600 text-white'
                        : 'bg-gray-100 text-gray-900'
                    }`}
                  >
                    <div className="text-xs font-semibold mb-1 opacity-75">
                      {msg.role === 'user' ? 'You' : 'Assessment Agent'}
                    </div>
                    <div className="whitespace-pre-wrap">{msg.content}</div>

                    {/* Show metadata for assistant messages */}
                    {msg.role === 'assistant' && msg.metadata && (
                      <details className="mt-2 text-xs opacity-75">
                        <summary className="cursor-pointer">Metadata</summary>
                        <pre className="mt-2 p-2 bg-gray-200 rounded text-[10px] overflow-x-auto max-h-40">
                          {JSON.stringify(msg.metadata, null, 2)}
                        </pre>
                      </details>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Input */}
        <div className="bg-white rounded-lg shadow-sm p-4">
          <div className="flex gap-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              disabled={loading}
              placeholder="Type your message..."
              className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
            />
            <button
              onClick={sendMessage}
              disabled={loading || !input.trim()}
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 font-semibold"
            >
              {loading ? 'Sending...' : 'Send'}
            </button>
          </div>
          <p className="text-xs text-gray-500 mt-2">
            Press Enter to send • Message #{messages.filter(m => m.role === 'user').length + 1}
          </p>
        </div>
      </div>
    </div>
  );
}
