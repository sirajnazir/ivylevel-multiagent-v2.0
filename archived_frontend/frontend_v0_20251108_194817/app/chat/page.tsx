'use client'

import { useState } from 'react'
import { sendMessage } from '@/lib/api'

interface Message {
  role: 'user' | 'assistant'
  content: string
}

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [studentId] = useState('e86fbc5e-c3f4-4eae-89c7-2b577e99a994') // Huda NextGen from database

  const handleSend = async () => {
    if (!input.trim()) return

    // Add user message
    const userMessage: Message = { role: 'user', content: input }
    setMessages([...messages, userMessage])
    setInput('')
    setLoading(true)

    try {
      // Call API
      const response = await sendMessage(studentId, input)

      // Add assistant response
      const assistantMessage: Message = {
        role: 'assistant',
        content: response.response,
      }
      setMessages((prev) => [...prev, assistantMessage])
    } catch (error) {
      console.error('Error:', error)
      // Add error message
      const errorMessage: Message = {
        role: 'assistant',
        content: 'Sorry, there was an error processing your message. Please try again.',
      }
      setMessages((prev) => [...prev, errorMessage])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex flex-col h-screen max-w-4xl mx-auto p-4 bg-white">
      <h1 className="text-2xl font-bold mb-4 text-gray-900">IvyLevel Assessment - Coach Jenny</h1>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto space-y-4 mb-4 bg-gray-50 p-4 rounded-lg">
        {messages.length === 0 && (
          <div className="text-center text-gray-600 mt-10">
            <p className="text-lg mb-2 font-semibold">Welcome to IvyLevel!</p>
            <p>Start your conversation with Coach Jenny</p>
          </div>
        )}

        {messages.map((msg, i) => (
          <div
            key={i}
            className={`p-4 rounded-lg shadow-sm ${
              msg.role === 'user'
                ? 'bg-blue-600 ml-auto max-w-[80%] text-white'
                : 'bg-white mr-auto max-w-[80%] text-gray-900 border border-gray-200'
            }`}
          >
            <div className={`font-semibold mb-1 text-sm ${
              msg.role === 'user' ? 'text-blue-100' : 'text-gray-600'
            }`}>
              {msg.role === 'user' ? 'You' : 'Coach Jenny'}
            </div>
            <div className="whitespace-pre-wrap">{msg.content}</div>
          </div>
        ))}

        {loading && (
          <div className="bg-white p-4 rounded-lg mr-auto max-w-[80%] border border-gray-200 shadow-sm">
            <div className="font-semibold mb-1 text-sm text-gray-600">Coach Jenny</div>
            <div className="flex items-center space-x-2">
              <div className="animate-pulse text-gray-700">Typing...</div>
            </div>
          </div>
        )}
      </div>

      {/* Input */}
      <div className="flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && !loading && handleSend()}
          placeholder="Type your message..."
          className="flex-1 p-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white text-gray-900 placeholder-gray-500"
          disabled={loading}
        />
        <button
          onClick={handleSend}
          disabled={loading || !input.trim()}
          className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors font-semibold"
        >
          Send
        </button>
      </div>
    </div>
  )
}
