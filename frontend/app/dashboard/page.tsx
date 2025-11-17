'use client';

/**
 * Homepage
 *
 * Simple homepage to test infrastructure:
 * - Design system
 * - Primitive components
 * - StudentContext
 * - API integration
 * - Trace logging
 * - v3.2.0: Test account reset for clean testing
 */

import { useEffect } from 'react';
import { useStudent } from '@/lib/context';
import { useAuth } from '@/lib/auth/AuthContext';
import {
  Button,
  Card,
  CardHeader,
  CardBody,
  Badge,
  Avatar,
  Loading,
  Skeleton,
} from '@/components/primitives';
import Link from 'next/link';
import { api } from '@/lib/api/endpoints';

export default function HomePage() {
  const { student, loading, error } = useStudent();
  const { logout, user } = useAuth();

  // ✅ v3.2.0: Reset test account on dashboard load
  useEffect(() => {
    const resetTestAccount = async () => {
      const studentId = student?.id || (user?.email === 'new-huda@test.ivylevel.com' ? 'new-huda' : null);

      if (studentId === 'new-huda') {
        console.log('[Dashboard] Resetting test account new-huda');
        try {
          await api.agentV2.reset(studentId);
          console.log('[Dashboard] Test account reset successful');
        } catch (error) {
          console.error('[Dashboard] Test account reset failed:', error);
        }
      }
    };

    resetTestAccount();
  }, [student, user]);

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-12">
        <div className="max-w-4xl mx-auto space-y-6">
          <Skeleton height="3rem" />
          <Skeleton height="6rem" count={3} />
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="container mx-auto px-4 py-12">
        <Card variant="elevated" className="max-w-2xl mx-auto">
          <CardBody>
            <div className="text-center py-8">
              <div className="text-error text-5xl mb-4">⚠️</div>
              <h2 className="text-2xl font-bold text-gray-900 mb-2">
                Failed to Load Student Profile
              </h2>
              <p className="text-gray-600 mb-6">{error}</p>
              <p className="text-sm text-gray-500">
                Make sure the backend is running at{' '}
                <code className="bg-gray-100 px-2 py-1 rounded">
                  http://localhost:8000
                </code>
              </p>
            </div>
          </CardBody>
        </Card>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-12">
      <div className="max-w-6xl mx-auto space-y-8">
        {/* Header */}
        <div className="text-center">
          <div className="flex justify-end mb-4">
            <div className="flex items-center gap-3">
              <span className="text-sm text-gray-600">
                Logged in as: <span className="font-semibold">{user?.email}</span>
              </span>
              <Button
                variant="outline"
                size="sm"
                onClick={() => logout()}
              >
                Logout
              </Button>
            </div>
          </div>
          <h1 className="text-5xl font-bold text-ivy-green mb-4">
            Welcome to IvyLevel
          </h1>
          <p className="text-xl text-gray-600">
            Multi-Agent College Admissions Coaching Platform
          </p>
          <div className="mt-6 flex items-center justify-center gap-4">
            <Badge variant="ivy" size="lg">
              v{process.env.NEXT_PUBLIC_VERSION}
            </Badge>
            <Badge variant="success" dot>
              Backend Connected
            </Badge>
          </div>
        </div>

        {/* Student Profile Card */}
        {student && (
          <Card variant="elevated">
            <CardHeader
              title={`Hello, ${student.firstName || student.name}!`}
              subtitle={`${student.school} • Class of ${student.graduationYear}`}
              action={
                <Avatar
                  initials={student.firstName?.[0] + student.lastName?.[0]}
                  size="lg"
                  status="online"
                />
              }
            />
            <CardBody>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                {/* IvyScore */}
                <div className="text-center">
                  <div className="text-4xl font-bold text-ivy-green mb-2">
                    {student.ivyScore?.current?.toFixed(1) || 'N/A'}
                  </div>
                  <div className="text-sm text-gray-600">IvyScore</div>
                  <Badge variant="info" size="sm" className="mt-2">
                    Updated Today
                  </Badge>
                </div>

                {/* GPA */}
                <div className="text-center">
                  <div className="text-4xl font-bold text-academic-gold mb-2">
                    {student.profile?.gpa?.toFixed(2) || 'N/A'}
                  </div>
                  <div className="text-sm text-gray-600">GPA</div>
                </div>

                {/* Grade */}
                <div className="text-center">
                  <div className="text-4xl font-bold text-gray-900 mb-2">
                    {student.grade ? `${student.grade}th` : 'N/A'}
                  </div>
                  <div className="text-sm text-gray-600">Grade</div>
                </div>
              </div>
            </CardBody>
          </Card>
        )}

        {/* Agent Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {/* Assessment Agent */}
          <Link href="/assessment">
            <Card variant="interactive">
              <CardBody>
                <div className="flex items-start gap-4">
                  <Badge agentType="assessment" size="lg">AS</Badge>
                  <div className="flex-1">
                    <h3 className="font-semibold text-lg mb-2">
                      Assessment Agent
                    </h3>
                    <p className="text-sm text-gray-600 mb-4">
                      Analyze your profile and identify gaps
                    </p>
                    <Button size="sm" variant="primary" fullWidth>
                      Start Assessment →
                    </Button>
                  </div>
                </div>
              </CardBody>
            </Card>
          </Link>

          {/* GamePlan Agent */}
          <Link href="/gameplan">
            <Card variant="interactive">
              <CardBody>
                <div className="flex items-start gap-4">
                  <Badge agentType="gameplan" size="lg">GP</Badge>
                  <div className="flex-1">
                    <h3 className="font-semibold text-lg mb-2">
                      GamePlan Agent
                    </h3>
                    <p className="text-sm text-gray-600 mb-4">
                      Build your strategic roadmap
                    </p>
                    <Button size="sm" variant="primary" fullWidth>
                      View Roadmap →
                    </Button>
                  </div>
                </div>
              </CardBody>
            </Card>
          </Link>

          {/* Execution Agent */}
          <Link href="/execution">
            <Card variant="interactive">
              <CardBody>
                <div className="flex items-start gap-4">
                  <Badge agentType="execution" size="lg">EX</Badge>
                  <div className="flex-1">
                    <h3 className="font-semibold text-lg mb-2">
                      Execution Agent
                    </h3>
                    <p className="text-sm text-gray-600 mb-4">
                      Manage your 168-hour weekly schedule
                    </p>
                    <Button size="sm" variant="primary" fullWidth>
                      Open Schedule →
                    </Button>
                  </div>
                </div>
              </CardBody>
            </Card>
          </Link>

          {/* Awards Specialist */}
          <Card variant="interactive">
            <CardBody>
              <div className="flex items-start gap-4">
                <Badge agentType="awards" size="lg">AW</Badge>
                <div className="flex-1">
                  <h3 className="font-semibold text-lg mb-2">
                    Awards Specialist
                  </h3>
                  <p className="text-sm text-gray-600 mb-4">
                    Find award opportunities
                  </p>
                  <Button size="sm" variant="outline" fullWidth disabled>
                    Coming Soon
                  </Button>
                </div>
              </div>
            </CardBody>
          </Card>

          {/* ECs Specialist */}
          <Card variant="interactive">
            <CardBody>
              <div className="flex items-start gap-4">
                <Badge agentType="ecs" size="lg">EC</Badge>
                <div className="flex-1">
                  <h3 className="font-semibold text-lg mb-2">
                    ECs Specialist
                  </h3>
                  <p className="text-sm text-gray-600 mb-4">
                    Optimize extracurricular activities
                  </p>
                  <Button size="sm" variant="outline" fullWidth disabled>
                    Coming Soon
                  </Button>
                </div>
              </div>
            </CardBody>
          </Card>

          {/* Programs Specialist */}
          <Card variant="interactive">
            <CardBody>
              <div className="flex items-start gap-4">
                <Badge agentType="programs" size="lg">PR</Badge>
                <div className="flex-1">
                  <h3 className="font-semibold text-lg mb-2">
                    Programs Specialist
                  </h3>
                  <p className="text-sm text-gray-600 mb-4">
                    Discover summer programs
                  </p>
                  <Button size="sm" variant="outline" fullWidth disabled>
                    Coming Soon
                  </Button>
                </div>
              </div>
            </CardBody>
          </Card>
        </div>

        {/* Advanced Features */}
        <Card variant="elevated" className="border-2 border-ivy-green">
          <CardHeader
            title="Advanced Features"
            subtitle="Multi-agent orchestration and collaboration"
            action={<Badge variant="ivy">BETA</Badge>}
          />
          <CardBody>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Link href="/orchestration">
                <div className="p-4 border border-border-light rounded-lg hover:shadow-md transition-shadow cursor-pointer">
                  <div className="flex items-start gap-3 mb-3">
                    <div className="w-10 h-10 rounded-full bg-gradient-to-r from-ivy-green to-blue-600 flex items-center justify-center text-white font-bold">
                      🤝
                    </div>
                    <div>
                      <h4 className="font-semibold text-gray-900">Multi-Agent Orchestration</h4>
                      <p className="text-xs text-gray-600">See AI agents collaborate in real-time</p>
                    </div>
                  </div>
                  <ul className="text-xs text-gray-600 space-y-1 mb-3">
                    <li>• Multi-agent conversations</li>
                    <li>• Agent handoff system</li>
                    <li>• Specialist team integration</li>
                    <li>• Intelligence execution viewer</li>
                  </ul>
                  <Button variant="primary" size="sm" fullWidth>
                    Explore Orchestration →
                  </Button>
                </div>
              </Link>

              <div className="p-4 border border-border-light rounded-lg bg-gray-50">
                <div className="flex items-start gap-3 mb-3">
                  <div className="w-10 h-10 rounded-full bg-gray-300 flex items-center justify-center text-white font-bold">
                    📊
                  </div>
                  <div>
                    <h4 className="font-semibold text-gray-900">Analytics Dashboard</h4>
                    <p className="text-xs text-gray-600">Track progress with detailed insights</p>
                  </div>
                </div>
                <ul className="text-xs text-gray-600 space-y-1 mb-3">
                  <li>• IvyScore trends</li>
                  <li>• Activity heatmaps</li>
                  <li>• Goal completion rates</li>
                  <li>• Competitive benchmarking</li>
                </ul>
                <Button variant="outline" size="sm" fullWidth disabled>
                  Coming in Phase 6
                </Button>
              </div>
            </div>
          </CardBody>
        </Card>

        {/* Design System Demo */}
        <Card>
          <CardHeader title="Design System Demo" subtitle="Testing primitive components" />
          <CardBody>
            <div className="space-y-6">
              {/* Buttons */}
              <div>
                <h4 className="font-semibold mb-3">Buttons</h4>
                <div className="flex flex-wrap gap-3">
                  <Button variant="primary">Primary</Button>
                  <Button variant="secondary">Secondary</Button>
                  <Button variant="outline">Outline</Button>
                  <Button variant="ghost">Ghost</Button>
                  <Button variant="danger">Danger</Button>
                  <Button variant="primary" loading>
                    Loading
                  </Button>
                </div>
              </div>

              {/* Badges */}
              <div>
                <h4 className="font-semibold mb-3">Badges</h4>
                <div className="flex flex-wrap gap-2">
                  <Badge variant="default">Default</Badge>
                  <Badge variant="success" dot>Success</Badge>
                  <Badge variant="warning" dot>Warning</Badge>
                  <Badge variant="error" dot>Error</Badge>
                  <Badge variant="info">Info</Badge>
                  <Badge variant="ivy">IvyLevel</Badge>
                </div>
              </div>

              {/* Loading States */}
              <div>
                <h4 className="font-semibold mb-3">Loading States</h4>
                <div className="flex flex-wrap gap-8 items-center">
                  <Loading variant="spinner" size="sm" />
                  <Loading variant="dots" size="md" />
                  <Loading variant="pulse" size="lg" />
                </div>
              </div>
            </div>
          </CardBody>
        </Card>

        {/* System Status */}
        <Card variant="flat">
          <CardBody>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-center">
              <div>
                <Badge variant="success" dot className="mb-2">
                  Backend API
                </Badge>
                <p className="text-xs text-gray-500">
                  {process.env.NEXT_PUBLIC_API_URL}
                </p>
              </div>
              <div>
                <Badge variant="success" dot className="mb-2">
                  Trace Logging
                </Badge>
                <p className="text-xs text-gray-500">Enabled</p>
              </div>
              <div>
                <Badge variant="success" dot className="mb-2">
                  Student Context
                </Badge>
                <p className="text-xs text-gray-500">Loaded</p>
              </div>
              <div>
                <Badge variant="success" dot className="mb-2">
                  Design System
                </Badge>
                <p className="text-xs text-gray-500">Active</p>
              </div>
            </div>
          </CardBody>
        </Card>
      </div>
    </div>
  );
}
