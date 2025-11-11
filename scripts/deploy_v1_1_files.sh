#!/bin/bash

# IvyLevel v1.1 - File Generation Script
# Creates all v1.1 implementation files

set -e

echo "Creating v1.1 implementation files..."

PROJECT_ROOT="/Users/snazir/new-ivylevel-multiagent-platform-v1.0"
cd "$PROJECT_ROOT"

# ============================================
# FRONTEND FILES
# ============================================

echo "Creating frontend files..."

# 1. Create auth/login page
mkdir -p frontend/app/auth/login

cat > frontend/app/auth/login/page.tsx << 'LOGINPAGE'
'use client';

import { useRouter, useSearchParams } from 'next/navigation';
import { useState, Suspense, useEffect } from 'react';
import { useAuth } from '@/lib/auth/AuthContext';

const IvylevelFullLogo = () => (
  <svg style={{width: '92px', height: '27px'}} viewBox="0 0 92 27" fill="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M9.34866 11.2647V15.0609C9.75237 11.7555 12.5671 9.19429 15.9792 9.19429V16.771C15.9792 20.4644 12.9866 23.457 9.29325 23.457V21.2997C4.42835 21.2681 0.493347 17.3173 0.493347 12.4482V2.4093C5.382 2.4093 9.34866 6.37184 9.34866 11.2647Z" fill="#FE4A22"/>
    <path d="M8.34308 3.04325C9.37714 2.4749 10.2275 1.62228 10.7924 0.586304C11.3598 1.62053 12.2135 2.47106 13.2492 3.03571C12.2143 3.60315 11.364 4.45602 10.7999 5.49266C10.232 4.45868 9.3788 3.60753 8.34308 3.04325Z" fill="#FE4A22"/>
    <path d="M51.1788 5.17236H52.6249V21.5033H51.1788V5.17236Z" fill="#641432"/>
  </svg>
);

function LoginPageContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { login, isAuthenticated } = useAuth();

  const role = searchParams.get('role') || 'student';
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (isAuthenticated) {
      const dashboardRoute = role === 'student' ? '/dashboard' :
                           role === 'coach' ? '/coach/dashboard' : '/admin/dashboard';
      router.push(dashboardRoute);
    }
  }, [isAuthenticated, role, router]);

  const getRoleConfig = () => {
    switch(role) {
      case 'student':
        return {
          title: 'Student Login',
          gradient: 'from-orange-500 to-red-500',
          bgGradient: 'from-orange-50 to-pink-50',
        };
      case 'coach':
        return {
          title: 'Coach Login',
          gradient: 'from-purple-500 to-indigo-500',
          bgGradient: 'from-purple-50 to-indigo-50',
        };
      case 'admin':
        return {
          title: 'Admin Login',
          gradient: 'from-red-500 to-rose-500',
          bgGradient: 'from-red-50 to-pink-50',
        };
      default:
        return {
          title: 'Login',
          gradient: 'from-orange-500 to-red-500',
          bgGradient: 'from-orange-50 to-pink-50',
        };
    }
  };

  const config = getRoleConfig();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      await login(email, password);
    } catch (err: any) {
      setError(err.message || 'Login failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={\`min-h-screen bg-gradient-to-br \${config.bgGradient} flex items-center justify-center p-4\`}>
      <div className="max-w-md w-full bg-white rounded-2xl shadow-2xl p-8">
        <button
          onClick={() => router.push('/')}
          className="text-gray-600 hover:text-gray-900 text-sm mb-6"
        >
          ← Change role
        </button>

        <div className="text-center mb-8">
          <div className="flex justify-center mb-6">
            <IvylevelFullLogo />
          </div>
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            {config.title}
          </h1>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6 text-sm">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Email Address
            </label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent outline-none"
              placeholder="you@example.com"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Password
            </label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent outline-none"
              placeholder="••••••••"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className={\`w-full py-4 text-white rounded-lg font-bold text-lg shadow-lg bg-gradient-to-r \${config.gradient} hover:opacity-90 transition disabled:opacity-50\`}
          >
            {loading ? 'Signing in...' : 'Sign In'}
          </button>
        </form>

        {process.env.NODE_ENV === 'development' && (
          <div className="mt-6 p-4 bg-yellow-50 border border-yellow-200 rounded-lg text-sm">
            <p className="font-semibold text-yellow-800 mb-2">🔧 Test Credentials:</p>
            <p className="text-yellow-700 font-mono text-xs">new-huda@ivylevel.com / huda2025!</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default function LoginPage() {
  return (
    <Suspense fallback={<div className="min-h-screen flex items-center justify-center">Loading...</div>}>
      <LoginPageContent />
    </Suspense>
  );
}
LOGINPAGE

echo "✓ Created auth/login page"

# 2. Create role routing utility
mkdir -p frontend/lib/utils

cat > frontend/lib/utils/routeMapping.ts << 'ROUTEMAP'
/**
 * Role-Based Route Mapping
 */

export type UserRole = 'student' | 'coach' | 'admin';

export const ROLE_DASHBOARDS: Record<UserRole, string> = {
  student: '/dashboard',
  coach: '/coach/dashboard',
  admin: '/admin/dashboard',
};

export function getDashboardRoute(role: UserRole): string {
  return ROLE_DASHBOARDS[role] || '/dashboard';
}

export function canAccessRoute(userRole: UserRole, route: string): boolean {
  if (userRole === 'admin') return true;
  if (userRole === 'coach') return route.startsWith('/coach') || route.startsWith('/dashboard');
  if (userRole === 'student') return !route.startsWith('/coach') && !route.startsWith('/admin');
  return false;
}
ROUTEMAP

echo "✓ Created role routing utility"

echo ""
echo "Frontend files created successfully!"
echo ""

# ============================================
# BACKEND FILES
# ============================================

echo "Creating backend files..."

# 3. Create intelligence tracer
mkdir -p backend/utils

cat > backend/utils/intelligence_tracer.py << 'TRACER'
"""
Intelligence Type Usage Tracer v1.0

Tracks Jenny's 47 intelligence types usage with coaching DNA capture
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import json
from pathlib import Path
from dataclasses import dataclass, asdict

@dataclass
class IntelligenceTrace:
    timestamp: str
    student_id: str
    agent: str
    intelligence_id: str
    intelligence_name: str
    category: str
    coaching_attributes: Dict[str, Any]
    confidence: float
    evidence: List[str]
    source_quote: Optional[str]
    reasoning: str
    output_summary: str
    recommendations: List[str]
    next_actions: List[str]

class IntelligenceTracer:
    def __init__(self):
        self.trace_log: List[IntelligenceTrace] = []
        self.session_intelligences: Dict[str, List[IntelligenceTrace]] = {}
        self.enabled = True

    def log_intelligence_usage(
        self,
        student_id: str,
        agent: str,
        intelligence_id: str,
        confidence: float,
        evidence: List[str],
        reasoning: str,
        output_summary: str,
        recommendations: List[str] = None,
        next_actions: List[str] = None,
        source_quote: Optional[str] = None,
        coaching_attributes: Optional[Dict] = None
    ):
        if not self.enabled:
            return

        trace = IntelligenceTrace(
            timestamp=datetime.utcnow().isoformat(),
            student_id=student_id,
            agent=agent,
            intelligence_id=intelligence_id,
            intelligence_name=f"Intelligence {intelligence_id}",
            category=agent,
            coaching_attributes=coaching_attributes or {},
            confidence=confidence,
            evidence=evidence,
            source_quote=source_quote,
            reasoning=reasoning,
            output_summary=output_summary,
            recommendations=recommendations or [],
            next_actions=next_actions or []
        )

        self.trace_log.append(trace)

        if student_id not in self.session_intelligences:
            self.session_intelligences[student_id] = []
        self.session_intelligences[student_id].append(trace)

        self._print_trace(trace)

    def _print_trace(self, trace: IntelligenceTrace):
        print(f"""
╔══════════════════════════════════════════════════════════════════════
║ 🧠 JENNY'S INTELLIGENCE INVOKED
║
║ Type: {trace.intelligence_id} - {trace.intelligence_name}
║ Agent: {trace.agent}
║ Confidence: {trace.confidence:.2f}
║
║ 💡 Coaching DNA:
║   KB: {trace.coaching_attributes.get('kb', 'N/A')}
║   EQ: {trace.coaching_attributes.get('eq', 'N/A')}
║
║ 📊 Evidence: {len(trace.evidence)} items
║ 🎯 Output: {trace.output_summary[:80]}...
╚══════════════════════════════════════════════════════════════════════
        """)

    def get_session_summary(self, student_id: str) -> Dict:
        if student_id not in self.session_intelligences:
            return {'error': 'No data'}

        traces = self.session_intelligences[student_id]

        return {
            'total_intelligences_invoked': len(traces),
            'avg_confidence': sum(t.confidence for t in traces) / len(traces),
            'full_trace': [asdict(t) for t in traces]
        }

# Global tracer instance
tracer = IntelligenceTracer()
TRACER

echo "✓ Created intelligence tracer"

# 4. Create intelligence trace API router
mkdir -p backend/api/routers

cat > backend/api/routers/intelligence_trace.py << 'TRACEROUTER'
"""
Intelligence Trace API Router
"""

from fastapi import APIRouter, HTTPException
from typing import Dict
from utils.intelligence_tracer import tracer

router = APIRouter(prefix="/api/intelligence", tags=["intelligence-trace"])

@router.get("/trace/{student_id}")
async def get_student_intelligence_trace(student_id: str):
    summary = tracer.get_session_summary(student_id)

    if 'error' in summary:
        raise HTTPException(status_code=404, detail=summary['error'])

    return {
        "student_id": student_id,
        "summary": summary
    }

@router.get("/stats")
async def get_intelligence_stats():
    all_traces = tracer.trace_log

    if not all_traces:
        return {"message": "No traces yet"}

    return {
        'total_invocations': len(all_traces),
        'avg_confidence': sum(t.confidence for t in all_traces) / len(all_traces)
    }

@router.get("/validation")
async def validate_intelligence_usage():
    all_traces = tracer.trace_log

    if not all_traces:
        return {"validation_status": "NO_DATA"}

    traces_with_evidence = sum(1 for t in all_traces if t.evidence)
    validation_status = "PASS" if (traces_with_evidence / len(all_traces) > 0.8) else "FAIL"

    return {
        "validation_status": validation_status,
        "total_traces": len(all_traces),
        "evidence_rate": f"{(traces_with_evidence / len(all_traces)) * 100:.1f}%"
    }
TRACEROUTER

echo "✓ Created intelligence trace router"

# 5. Create database fix script
cat > scripts/fix_database.sh << 'DBFIX'
#!/bin/bash
set -e

echo "Fixing database..."

cd "$(dirname "$0")/../backend"

if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

echo "Testing database connection..."
if psql "$DATABASE_URL" -c "SELECT version();" > /dev/null 2>&1; then
    echo "✓ Database connected"
else
    echo "✗ Database connection failed"
    exit 1
fi

echo "Creating users table if not exists..."
psql "$DATABASE_URL" <<EOF
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    role VARCHAR(50) NOT NULL DEFAULT 'student',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
EOF

echo "✓ Users table ready"

echo "Creating test accounts..."
psql "$DATABASE_URL" <<EOF
INSERT INTO users (email, password_hash, first_name, last_name, role, is_active)
VALUES
  ('new-huda@ivylevel.com', '\$2b\$12\$8rKJ9XGVqMxKjN5LqPQmH.ZEJLKz9Y6Z5YmH4QxQwKqXzLqE5qH5K', 'Huda', 'New', 'student', TRUE),
  ('coach@ivylevel.com', '\$2b\$12\$8rKJ9XGVqMxKjN5LqPQmH.ZEJLKz9Y6Z5YmH4QxQwKqXzLqE5qH5K', 'Test', 'Coach', 'coach', TRUE),
  ('admin@ivylevel.com', '\$2b\$12\$8rKJ9XGVqMxKjN5LqPQmH.ZEJLKz9Y6Z5YmH4QxQwKqXzLqE5qH5K', 'Admin', 'User', 'admin', TRUE)
ON CONFLICT (email) DO NOTHING;
EOF

echo "✓ Test accounts created (password: huda2025!)"
echo ""
echo "Database setup complete!"
DBFIX

chmod +x scripts/fix_database.sh

echo "✓ Created database fix script"

echo ""
echo "============================================"
echo "✅ All v1.1 files created successfully!"
echo "============================================"
echo ""
echo "Files created:"
echo "  1. frontend/app/auth/login/page.tsx"
echo "  2. frontend/lib/utils/routeMapping.ts"
echo "  3. backend/utils/intelligence_tracer.py"
echo "  4. backend/api/routers/intelligence_trace.py"
echo "  5. scripts/fix_database.sh"
echo ""
echo "Next steps:"
echo "  1. Run: ./scripts/fix_database.sh"
echo "  2. Start backend: cd backend && uvicorn api.main:app --reload"
echo "  3. Start frontend: cd frontend && npm run dev"
echo "  4. Visit: http://localhost:3000"
echo ""
