import Link from 'next/link'

export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-24">
      <div className="text-center">
        <h1 className="text-4xl font-bold mb-4">IvyLevel Platform v1.0</h1>
        <p className="text-xl mb-2 text-gray-700">Multi-Agent College Coaching</p>
        <p className="text-sm mb-8 text-gray-500">Powered by Claude Sonnet 4</p>

        <div className="mb-8">
          <div className="grid grid-cols-2 gap-4 text-sm text-gray-600 mb-4">
            <div className="text-right">Backend:</div>
            <div className="text-left">Python + FastAPI + LangGraph</div>

            <div className="text-right">Frontend:</div>
            <div className="text-left">Next.js 15 + TypeScript</div>

            <div className="text-right">Memory:</div>
            <div className="text-left">Redis + PostgreSQL + Pinecone</div>

            <div className="text-right">Agents:</div>
            <div className="text-left">7 Specialized Coaching Agents</div>
          </div>
        </div>

        <Link
          href="/chat"
          className="inline-block px-8 py-4 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-lg font-semibold"
        >
          Start Assessment with Coach Jenny
        </Link>

        <div className="mt-8 text-xs text-gray-400">
          <p>Student: Huda NextGen (Class of 2027)</p>
        </div>
      </div>
    </main>
  )
}
