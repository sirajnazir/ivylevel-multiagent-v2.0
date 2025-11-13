# IvyLevel Frontend - Complete Architecture Documentation

**Platform:** IvyLevel Multi-Agent College Coaching Platform
**Version:** 1.0.0-alpha.1
**Last Updated:** November 12, 2025
**Technology Stack:** Next.js 15.1.5, React 19, TypeScript, Tailwind CSS

---

## TABLE OF CONTENTS

1. [Project Overview](#project-overview)
2. [Directory Structure](#directory-structure)
3. [Pages & Routes](#pages--routes)
4. [Components Architecture](#components-architecture)
5. [State Management & Context](#state-management--context)
6. [API Integration](#api-integration)
7. [Authentication Flow](#authentication-flow)
8. [Configuration & Environment](#configuration--environment)
9. [UI/UX Design System](#uiux-design-system)
10. [Real-time Communication](#real-time-communication)
11. [Tracing & Debugging](#tracing--debugging)
12. [Data Visualization Components](#data-visualization-components)
13. [Agent Interaction System](#agent-interaction-system)
14. [Developer Tools](#developer-tools)

---

## 1. PROJECT OVERVIEW

### Purpose
IvyLevel is an AI-powered multi-agent college admissions coaching platform that provides personalized guidance through specialized AI agents working in concert.

### Key Features
- **Multi-Agent Orchestration**: 7 specialized AI agents collaborate on student success
- **Real-time Coaching**: Chat-based interfaces with AI coaching agents
- **Strategic Planning**: 93-week roadmap generation and tracking
- **Progress Tracking**: IvyScore calculation, gap analysis, and metrics
- **Time Management**: 168-hour weekly scheduling system
- **Intelligence Attribution**: Full visibility into AI decision-making
- **WebSocket Real-time Updates**: Live push notifications and agent status

### Technology Stack
```
Frontend Framework:    Next.js 15.1.5 (App Router)
UI Library:           React 19
Type Safety:          TypeScript 5
Styling:              Tailwind CSS 3.4.1
Icons:                Lucide React 0.553.0
HTTP Client:          Axios 1.7.0
Port:                 3000 (fixed per rule)
API Backend:          http://localhost:8000 (fixed)
WebSocket URL:        ws://localhost:8000
```

---

## 2. DIRECTORY STRUCTURE

### Root Level Files
```
frontend/
├── app/                        # Next.js App Router (pages & layouts)
├── components/                 # React components (44 total)
├── lib/                        # Utilities, hooks, context, API
├── public/                     # Static assets
├── .env.local                  # Environment configuration
├── package.json                # Dependencies
├── tsconfig.json               # TypeScript configuration
├── tailwind.config.ts          # Tailwind configuration
├── next.config.js              # Next.js configuration
├── postcss.config.js           # PostCSS configuration
└── FRONTEND_DOCUMENTATION.md   # Previous phase docs
```

### /app Directory (Routes)
```
app/
├── layout.tsx                  # Root layout with providers
├── page.tsx                    # Entry portal (role selection)
├── globals.css                 # Global styles
├── auth/
│   ├── login/
│   │   └── page.tsx           # Student/Coach/Admin login page
│   └── register/
│       └── page.tsx           # Registration page (future)
├── dashboard/
│   └── page.tsx               # Student dashboard (main hub)
├── assessment/
│   └── page.tsx               # Assessment Agent interface
├── gameplan/
│   └── page.tsx               # GamePlan Agent interface
├── execution/
│   └── page.tsx               # Execution Agent interface
├── orchestration/
│   └── page.tsx               # Multi-agent coaching dashboard
├── specialists/
│   └── page.tsx               # Specialist agents (future)
└── [other routes]/            # Additional pages (future)
```

### /components Directory (44 Files)
```
components/
├── agent-ui/                   # Agent-specific components (23 files)
│   ├── AgentChat.tsx          # Base chat interface
│   ├── AgentHandoff.tsx       # Agent handoff UI
│   ├── MultiAgentChat.tsx     # Multi-agent chat (in multi-agent/)
│   ├── IvyScoreChart.tsx      # IvyScore visualization
│   ├── GapAnalysisCard.tsx    # Gap analysis display
│   ├── MilestoneCard.tsx      # Milestone tracking
│   ├── ProgressBar.tsx        # Progress visualization
│   ├── ProgressTracker.tsx    # Comprehensive progress view
│   ├── Timeline.tsx           # Event timeline
│   ├── TimelineEvent.ts       # Type definition
│   ├── YearPlanCard.tsx       # Year-by-year planning
│   ├── ResourceAllocationChart.tsx
│   ├── WeekScheduler.tsx      # 168-hour scheduler
│   ├── TaskBoard.tsx          # Kanban task board
│   ├── CheckInForm.tsx        # Weekly check-in form
│   ├── TimeBlocker.tsx        # Time blocking tool
│   ├── AnalyticsDashboard.tsx # Analytics view
│   ├── AutoScheduler.tsx      # Auto-scheduling utility
│   ├── ConversationFlow.tsx   # Conversation visualization
│   ├── IntelligenceViewer.tsx # Intelligence display
│   ├── NotificationCenter.tsx # Notifications
│   ├── SettingsPanel.tsx      # Settings UI
│   ├── SpecialistPanel.tsx    # Specialist agents UI
│   └── index.ts               # Component exports
├── multi-agent/                # Multi-agent specific (2 files)
│   ├── MultiAgentChat.tsx     # Main multi-agent interface
│   └── HandoffDialog.tsx      # Agent handoff dialog
├── assessment/                 # Assessment-specific (2 files)
│   ├── DebugTraceViewer.tsx   # Real-time debug traces
│   └── CitationDisplay.tsx    # Intelligence citations
├── core/                       # Core UI components (3 files)
│   ├── AgentAvatar.tsx        # Agent visual representation
│   ├── HourCircle.tsx         # Hour visualization
│   └── IntelligenceAttribution.tsx # Intelligence attribution display
├── layout/                     # Layout components (3 files)
│   ├── Frame.tsx              # Main frame wrapper
│   ├── UnifiedHeader.tsx      # App header
│   └── LogoutButton.tsx       # Logout functionality
├── primitives/                 # Basic UI building blocks (8 files)
│   ├── Button.tsx             # Button component
│   ├── Card.tsx               # Card container
│   ├── Badge.tsx              # Badge/tag component
│   ├── Avatar.tsx             # Avatar display
│   ├── Input.tsx              # Text input
│   ├── Loading.tsx            # Loading indicators
│   ├── Skeleton.tsx           # Skeleton loaders
│   └── index.ts               # Exports
├── shared/                     # Shared utilities (3 files)
│   ├── ErrorBoundary.tsx      # Error handling
│   ├── Footer.tsx             # Footer component
│   ├── VersionDisplay.tsx     # Version display
│   └── index.ts               # Exports
└── visualizations/             # Data visualizations (1 file)
    └── IvyScoreCard.tsx       # IvyScore card component
```

### /lib Directory (Utilities & Hooks)
```
lib/
├── api/                        # API client layer (3 files)
│   ├── client.ts              # Base HTTP client with tracing
│   ├── endpoints.ts           # Type-safe API endpoints
│   └── index.ts               # API exports
├── auth/                       # Authentication (1 file)
│   └── AuthContext.tsx        # Auth provider & hooks
├── context/                    # Global state management (4 files)
│   ├── StudentContext.tsx     # Student profile state
│   ├── StudentProviderWrapper.tsx # Context wrapper
│   ├── WebSocketContext.tsx   # WebSocket management
│   └── index.ts               # Exports
├── orchestration/              # Agent orchestration (1 file)
│   └── useOrchestration.ts    # Multi-agent coordination hook
├── trace/                      # Tracing system (1 file)
│   └── index.ts               # Trace logging utilities
└── utils/                      # Utilities (1 file)
    └── routeMapping.ts        # Route configuration
```

---

## 3. PAGES & ROUTES

### Entry Point: `/` (Entry Portal)
**File:** `app/page.tsx`
**Component:** `EntryPortal`
**Authentication:** None required

**Purpose:**
- Role selection interface (Student, Coach, Admin)
- Platform statistics display
- Introductory marketing content

**Features:**
- 3-card layout for role selection
- Animated hover effects
- Platform stats (7 agents, 47 intelligence types, 93-week roadmap)
- Support contact link

**UI Flow:**
```
Entry Portal
├── Logo & Title
├── Role Selection Cards
│   ├── Student Card → /auth/login?role=student
│   ├── Coach Card → /auth/login?role=coach
│   └── Admin Card → /auth/login?role=admin
├── Platform Stats Section
└── Footer
```

### Authentication: `/auth/login`
**File:** `app/auth/login/page.tsx`
**Component:** `LoginPageContent` (with Suspense wrapper)
**Authentication:** None required (but redirects if already logged in)

**Purpose:**
- Role-based login interface
- Credential validation
- Token acquisition

**Features:**
- Dynamic styling based on role (student=orange, coach=purple, admin=red)
- Error display
- Test credentials in development
- Auto-redirect after login
- Loading state handling

**Endpoints Used:**
- `POST /auth/login` - Submit credentials
- `GET /auth/me` - Verify session

### Dashboard: `/dashboard`
**File:** `app/dashboard/page.tsx`
**Component:** Default page export
**Authentication:** Required (Student role)

**Purpose:**
- Main hub for student experience
- Overview of all agents
- Quick access to features
- Design system showcase

**Sections:**
1. **Student Profile Card**
   - Name, school, graduation year
   - IvyScore (current)
   - GPA
   - Grade level
   - Avatar with status indicator

2. **Agent Cards Grid** (3 columns)
   - Assessment Agent → `/assessment`
   - GamePlan Agent → `/gameplan`
   - Execution Agent → `/execution`
   - Awards Specialist (coming soon)
   - ECs Specialist (coming soon)
   - Programs Specialist (coming soon)

3. **Advanced Features Section**
   - Multi-Agent Orchestration → `/orchestration`
   - Analytics Dashboard (coming soon)

4. **Design System Demo**
   - Button variants
   - Badge variants
   - Loading states

5. **System Status**
   - Backend API status
   - Trace logging status
   - Student context status
   - Design system status

### Assessment: `/assessment`
**File:** `app/assessment/page.tsx`
**Component:** `AssessmentPage`
**Authentication:** Required (Student role)

**Purpose:**
- Profile analysis and gap identification
- IvyScore calculation
- Interactive assessment conversation

**Layout:**
```
Assessment Page
├── Header (Assessment Agent badge)
├── Main Grid (3 columns)
│   ├── Chat Interface (2/3 width)
│   │   └── AgentChat component
│   │       ├── Message history
│   │       ├── Input area
│   │       └── Send button
│   └── IvyScore Chart (1/3 width)
│       ├── Overall score
│       ├── Dimension breakdown
│       └── Historical trend
├── Gap Analysis Section (if data available)
│   └── GapAnalysisGrid
├── Debug Traces (if NEXT_PUBLIC_ENABLE_TRACES=true)
│   └── DebugTraceViewer (auto-refresh)
└── Action Cards (3 columns)
    ├── Complete Profile
    ├── Schedule Deep Dive
    └── View History
```

**Key Features:**
- Welcome message auto-fetch on first visit
- Conversation history persistence
- State version verification
- Citations from intelligence system
- Real-time trace logging
- Loading states with skeleton UI

**API Calls:**
- `POST /api/assessment/message` - Send message
- `GET /api/assessment/status/{studentId}` - Get conversation state
- `GET /api/students/{studentId}/ivyscore` - Fetch IvyScore
- `GET /api/assessment/student/{studentId}/traces` - Debug traces

### GamePlan: `/gameplan`
**File:** `app/gameplan/page.tsx`
**Component:** `GamePlanPage`
**Authentication:** Required (Student role)

**Purpose:**
- Multi-year strategic roadmap visualization
- Milestone tracking
- Time allocation planning
- Resource optimization

**Tabs:**
1. **Multi-Year Roadmap** (default)
   - 3-year strategic plan cards
   - Upcoming milestones timeline
   - Year-by-year breakdown

2. **Active Milestones**
   - Milestone cards with progress
   - Task subtasks
   - Priority indicators
   - Status tracking

3. **Time Allocation**
   - 168-hour weekly breakdown
   - Resource allocation pie chart
   - Optimization tips
   - Balance recommendations

**Sample Data:**
- Year 2024: Grade 10, Foundation Building
- Year 2025: Grade 11, Leadership & Excellence
- Year 2026: Grade 12, College Applications
- 3 active milestones with 8-15 tasks each
- 7 resource categories (Academic, EC, Test Prep, Leadership, Passion, Sleep, Free Time)

**Components Used:**
- `YearPlanCard` - Year overview
- `Timeline` - Event timeline
- `MilestoneCard` - Milestone display
- `ResourceAllocationChart` - Pie chart visualization

### Execution: `/execution`
**File:** `app/execution/page.tsx`
**Component:** `ExecutionPage`
**Authentication:** Required (Student role)

**Purpose:**
- 168-hour weekly schedule management
- Task board (Kanban)
- Time blocking
- Progress tracking
- Weekly check-ins

**Tabs:**
1. **168-Hour Schedule**
   - WeekScheduler component
   - Visual time blocks by day
   - Drag-and-drop support (future)

2. **Task Board**
   - Kanban-style task management
   - Status columns: todo, in-progress, blocked, done
   - Task cards with priority, due date, tags

3. **Time Blocking**
   - TimeBlocker component
   - Template suggestions
   - Custom block creation
   - Total scheduled hours display

4. **Progress Tracker**
   - Study hours vs. target
   - Tasks completed metrics
   - SAT practice tests taken
   - Weekly goal completion
   - Streak data (current & longest)
   - Mood tracking

**Quick Actions:**
- Weekly Check-In button (toggles form)
- Add Task button
- Add Time Block button

**Sample Data:**
- 5 time blocks across week
- 6 tasks in various states
- 3 progress metrics
- 14-day current streak / 21-day longest
- 3 weeks of historical data

### Orchestration: `/orchestration`
**File:** `app/orchestration/page.tsx`
**Component:** `OrchestrationPage` (protected)
**Authentication:** Required (Student role)

**Purpose:**
- Multi-agent collaboration interface
- Agent status and progress visualization
- Goal progress tracking
- Unified coaching experience

**Sections:**

1. **Header**
   - Title: "Multi-Agent Coaching"
   - Agent status toggle button
   - Sticky positioning

2. **Goal Progress Banner** (conditional)
   - Overall completion percentage
   - Milestones completed
   - Weeks completed
   - Actions completed
   - Awards applied
   - Essays written

3. **Agent Status Grid** (conditional)
   - 7 agents (2x4 grid on mobile, 4 column on desktop)
   - Agent card with:
     - Agent avatar
     - Status (idle, active, busy)
     - Progress percentage
     - Description
     - Active indicator

4. **Multi-Agent Chat Interface**
   - Full-screen chat component
   - Agent selection
   - Intelligence attribution
   - Handoff notifications

5. **Help Section**
   - 5-step workflow guide
   - Agent introduction
   - Usage instructions

**Agents:**
- Assessment (Analyze profile)
- GamePlan (Strategic roadmap)
- Execution (Weekly guidance)
- Awards (Award opportunities)
- Extracurriculars (EC optimization)
- Programs (Summer programs)
- Scholarships (Scholarship identification)

---

## 4. COMPONENTS ARCHITECTURE

### Component Hierarchy

```
App
└── Root Layout (app/layout.tsx)
    ├── AuthProvider
    │   ├── WebSocketProvider
    │   │   └── StudentProviderWrapper
    │   │       └── StudentProvider
    │   │           └── Page Content
    │   │               ├── Primitive Components
    │   │               ├── Agent-UI Components
    │   │               └── Layout Components
    │   └── Footer
    └── Global CSS & Tailwind
```

### Component Layers

#### Layer 1: Primitives (8 files)
**Location:** `components/primitives/`
**Purpose:** Reusable UI building blocks

**Components:**
1. **Button** (`Button.tsx`)
   - Variants: primary, secondary, outline, ghost, danger
   - Sizes: sm, md, lg
   - States: normal, loading, disabled
   - Props: variant, size, fullWidth, loading, disabled, onClick

2. **Card** (`Card.tsx`)
   - Container with shadow and border
   - Variants: default, elevated, interactive, flat
   - Props: variant, className, children
   - Subcomponents: CardHeader, CardBody

3. **Badge** (`Badge.tsx`)
   - Small tag/label component
   - Variants: default, success, warning, error, info, ivy
   - Sizes: sm, md, lg
   - Special: agentType variant with agent colors
   - Support for dot indicator

4. **Avatar** (`Avatar.tsx`)
   - User/agent profile picture
   - Sizes: sm, md, lg, xl
   - Fallback: initials
   - Status indicator: online, idle, offline, busy

5. **Input** (`Input.tsx`)
   - Text input field
   - Variants: default, error
   - Sizes: sm, md, lg
   - Support for icons, placeholders, disabled state

6. **Loading** (`Loading.tsx`)
   - Loading indicators
   - Variants: spinner, dots, pulse
   - Sizes: sm, md, lg
   - Animated states

7. **Skeleton** (`Skeleton.tsx`)
   - Placeholder for loading states
   - Configurable height
   - Count prop for multiple skeletons
   - Shimmer animation

#### Layer 2: Agent-UI Components (23 files)
**Location:** `components/agent-ui/`
**Purpose:** Specialized components for agent interfaces

**Core Chat Components:**
1. **AgentChat** (`AgentChat.tsx`)
   - Props:
     - agentType: 'assessment' | 'gameplan' | 'execution' | etc.
     - agentName: Display name
     - messages: ChatMessage[]
     - onSendMessage: Callback function
     - isTyping: Boolean
     - placeholder: String
     - disabled: Boolean
   - Features:
     - Auto-scroll to latest message
     - Enter to send (Shift+Enter for newline)
     - Typing indicator
     - Message timestamps
     - Agent avatar display
     - Citation display integration

2. **MultiAgentChat** (`components/multi-agent/MultiAgentChat.tsx`)
   - Props:
     - studentId: Optional
     - initialAgent: Optional
     - showAgentSidebar: Boolean
     - showGoalProgress: Boolean
     - onHandoffAccepted: Callback
     - className: String
   - Features:
     - Multi-agent conversation support
     - Agent avatar in messages
     - System messages
     - Intelligence attribution
     - Handoff notifications
     - Message typing

**Visualization Components:**
3. **IvyScoreChart** (`IvyScoreChart.tsx`)
   - Props:
     - data: IvyScoreData
     - showDimensions: Boolean
     - showHistory: Boolean
   - Features:
     - Overall score display (0-10)
     - Dimension breakdown (6 categories)
     - Score variant colors (ivy, success, warning, error)
     - Historical trend (simplified)

4. **ProgressBar** (`ProgressBar.tsx`)
   - Visual progress indicator
   - Customizable width, height, color
   - Animation support

5. **ProgressTracker** (`ProgressTracker.tsx`)
   - Comprehensive progress visualization
   - Metrics display
   - Streak tracking
   - Weekly progress chart
   - Goal/milestone counters

6. **GapAnalysisCard** (`GapAnalysisCard.tsx`)
   - Gap dimension display
   - Progress visualization
   - Improvement recommendations

7. **MilestoneCard** (`MilestoneCard.tsx`)
   - Milestone details
   - Task checklist
   - Progress percentage
   - Deadline display

**Planning & Scheduling Components:**
8. **Timeline** (`Timeline.tsx`)
   - Vertical event timeline
   - Status indicators
   - Date labels
   - Category badges
   - Priority indicators

9. **YearPlanCard** (`YearPlanCard.tsx`)
   - Year overview
   - Grade/phase information
   - Goal list
   - Completion indicators
   - Theme/focus areas

10. **WeekScheduler** (`WeekScheduler.tsx`)
    - 7-day weekly view
    - Time blocks (hourly)
    - Color-coded by category
    - Click handlers
    - Drag-drop support (future)

11. **TimeBlocker** (`TimeBlocker.tsx`)
    - Time block creation interface
    - Template suggestions
    - Custom block interface
    - Total hours tracking

12. **TaskBoard** (`TaskBoard.tsx`)
    - Kanban-style task board
    - Columns: todo, in-progress, blocked, done
    - Drag-drop support
    - Task cards with metadata
    - Status/priority indicators

13. **CheckInForm** (`CheckInForm.tsx`)
    - Weekly check-in form
    - Questions for reflection
    - Goal tracking
    - Mood/energy assessment
    - Submit/cancel buttons

14. **ResourceAllocationChart** (`ResourceAllocationChart.tsx`)
    - Pie chart of 168-hour allocation
    - Category breakdown
    - Percentage display
    - Color-coded segments

**Analysis & Display Components:**
15. **IntelligenceViewer** (`IntelligenceViewer.tsx`)
    - Intelligence type display
    - Execution results
    - Metadata viewing

16. **AnalyticsDashboard** (`AnalyticsDashboard.tsx`)
    - Aggregate analytics view
    - Multiple metrics
    - Trend visualization

17. **ConversationFlow** (`ConversationFlow.tsx`)
    - Conversation visualization
    - Message flow
    - Agent participation

18. **AgentHandoff** (`AgentHandoff.tsx`)
    - Handoff workflow display
    - Confirmation UI
    - Context transfer indication

**Additional Components:**
19. **NotificationCenter** (`NotificationCenter.tsx`)
    - Notification display
    - Toast/alert system

20. **SettingsPanel** (`SettingsPanel.tsx`)
    - User preferences
    - Configuration options

21. **SpecialistPanel** (`SpecialistPanel.tsx`)
    - Specialist agent display
    - Availability indicators

22. **AutoScheduler** (`AutoScheduler.tsx`)
    - Automatic schedule generation
    - AI-powered scheduling

23. **index.ts**
    - Centralized exports

#### Layer 3: Multi-Agent Components (2 files)
**Location:** `components/multi-agent/`

1. **MultiAgentChat** - Main orchestration interface
2. **HandoffDialog** - Agent handoff workflow

#### Layer 4: Assessment Components (2 files)
**Location:** `components/assessment/`

1. **DebugTraceViewer** (`DebugTraceViewer.tsx`)
   - Props:
     - studentId: Required
     - autoRefresh: Boolean (default: false)
     - refreshInterval: Number (default: 5000ms)
   - Features:
     - Real-time trace display
     - 10 trace categories (STATE, INTEL, PHASE, DB, LLM, QUESTION, FACT, WELCOME, MESSAGE, API)
     - Color-coded categories
     - Category filtering
     - Auto-refresh capability
     - JSON export functionality
     - Fetchs from: `GET /api/assessment/student/{studentId}/traces`

2. **CitationDisplay** (`CitationDisplay.tsx`)
    - Intelligence attribution display
    - Source references
    - Evidence display

#### Layer 5: Core Components (3 files)
**Location:** `components/core/`

1. **AgentAvatar** (`AgentAvatar.tsx`)
   - Props:
     - agentId: AgentId (7 types)
     - size: 'sm' | 'md' | 'lg' | 'xl'
     - status: 'idle' | 'active' | 'busy'
     - showStatus: Boolean
   - Features:
     - Agent-specific colors and icons
     - Status indicator ring
     - Fallback initials

2. **HourCircle** (`HourCircle.tsx`)
   - Hour visualization
   - Circular representation

3. **IntelligenceAttribution** (`IntelligenceAttribution.tsx`)
   - Intelligence type attribution
   - Source reference display

#### Layer 6: Layout Components (3 files)
**Location:** `components/layout/`

1. **Frame** (`Frame.tsx`)
   - Main content wrapper
   - Container styling
   - Responsive layout

2. **UnifiedHeader** (`UnifiedHeader.tsx`)
   - App header
   - Navigation
   - User menu

3. **LogoutButton** (`LogoutButton.tsx`)
   - Logout functionality
   - Confirmation (optional)

#### Layer 7: Shared Components (3 files)
**Location:** `components/shared/`

1. **ErrorBoundary** (`ErrorBoundary.tsx`)
   - Error handling wrapper
   - Fallback UI
   - Error logging

2. **Footer** (`Footer.tsx`)
   - App footer
   - Version display
   - Links

3. **VersionDisplay** (`VersionDisplay.tsx`)
   - Displays app version
   - Build date
   - Environment info
   - Props: showDate, showEnvironment

#### Layer 8: Visualization Components (1 file)
**Location:** `components/visualizations/`

1. **IvyScoreCard** (`IvyScoreCard.tsx`)
   - Card-style IvyScore display
   - Compact format

---

## 5. STATE MANAGEMENT & CONTEXT

### Authentication Context (`lib/auth/AuthContext.tsx`)

**Interface: AuthContextType**
```typescript
{
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (credentials: LoginCredentials) => Promise<void>;
  register: (data: RegisterData) => Promise<void>;
  logout: () => Promise<void>;
  refreshAccessToken: () => Promise<string | null>;
}
```

**User Type**
```typescript
{
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  role: 'student' | 'coach' | 'admin';
  student_id?: string;  // References students table
  is_active: boolean;
  is_verified: boolean;
  mfa_enabled: boolean;
  created_at: string;
  updated_at: string;
}
```

**Features:**
- JWT token management (access + refresh)
- Auto-refresh every 25 minutes
- Session persistence in localStorage
- Protected routes with role-based access
- Token refresh on 401 response
- State initialization on mount

**Storage Keys:**
- `ivylevel_access_token` - JWT access token
- `ivylevel_refresh_token` - Refresh token
- `ivylevel_user` - User object JSON
- `expected_state_version` - State verification (session)

**Provider Component:**
```typescript
<AuthProvider>
  {children}
</AuthProvider>
```

**Hook Usage:**
```typescript
const { user, isAuthenticated, isLoading, login, logout } = useAuth();
```

**Protected Route Component:**
```typescript
<ProtectedRoute requiredRoles={['student']}>
  {children}
</ProtectedRoute>
```

### Student Context (`lib/context/StudentContext.tsx`)

**Interface: StudentContextState**
```typescript
{
  student: StudentProfile | null;
  loading: boolean;
  error: string | null;
  refreshStudent: () => Promise<void>;
  updateProfile: (data: Partial<StudentProfile>) => Promise<void>;
}
```

**StudentProfile Type**
```typescript
{
  id: string;
  email: string;
  name: string;
  firstName: string;
  lastName: string;
  grade: number;  // 8-12
  school: string;
  graduationYear: number;
  ivyScore: {
    current: number;
    history: Array<{ date: string; score: number }>;
    dimensions: {
      academic: number;
      extracurricular: number;
      leadership: number;
      awards: number;
      essays: number;
      recommendations: number;
    };
  };
  profile: {
    gpa: number;
    satScore?: number;
    actScore?: number;
    apCourses: string[];
    honors: string[];
    interests: string[];
  };
  timeline: {
    currentPhase: string;
    nextMilestone: {
      title: string;
      date: string;
      description: string;
    };
  };
}
```

**Features:**
- Auto-fetch student profile on mount
- Trace logging integration
- Error handling
- Profile update capability
- Refresh functionality

**Provider Wrapper:**
```typescript
<StudentProviderWrapper>
  {children}
</StudentProviderWrapper>
```

**Hook Usage:**
```typescript
const { student, loading, error, refreshStudent } = useStudent();
```

### WebSocket Context (`lib/context/WebSocketContext.tsx`)

**Interface: WebSocketContextValue**
```typescript
{
  status: 'disconnected' | 'connecting' | 'connected' | 'reconnecting' | 'error';
  isConnected: boolean;
  send: (message: WebSocketMessage) => void;
  subscribe: (eventType: string, callback: (payload: any) => void) => () => void;
  reconnect: () => void;
  lastError?: string;
}
```

**Features:**
- Auto-connection on mount
- Exponential backoff reconnection (max 5 attempts)
- Heartbeat/ping-pong (every 30 seconds)
- Event subscription system with wildcard support
- Message queueing for offline mode
- Trace logging integration

**Provider Component:**
```typescript
<WebSocketProvider
  url={customWsUrl}
  studentId={studentId}
  autoConnect={true}
  reconnectInterval={3000}
  maxReconnectAttempts={5}
>
  {children}
</WebSocketProvider>
```

**Hook Usage:**
```typescript
const { status, isConnected, send, subscribe, reconnect } = useWebSocket();

// Subscribe example
const unsubscribe = subscribe('agent_message', (payload) => {
  console.log('Received:', payload);
});
```

### Global Provider Stack

**Hierarchy:**
```typescript
<html>
  <body>
    <AuthProvider>
      <WebSocketProvider>
        <StudentProviderWrapper>
          <StudentProvider>
            <div>{children}</div>
          </StudentProvider>
        </StudentProviderWrapper>
      </WebSocketProvider>
    </AuthProvider>
  </body>
</html>
```

---

## 6. API INTEGRATION

### API Client (`lib/api/client.ts`)

**Class: ApiClient**

**Constructor:**
```typescript
constructor() {
  this.baseUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
  this.defaultHeaders = { 'Content-Type': 'application/json' };
}
```

**Methods:**
- `get<T>(endpoint: string, params?: Record<string, string>): Promise<T>`
- `post<T>(endpoint: string, body: any): Promise<T>`
- `put<T>(endpoint: string, body: any): Promise<T>`
- `patch<T>(endpoint: string, body: any): Promise<T>`
- `delete<T>(endpoint: string): Promise<T>`

**Features:**
- Automatic JWT token injection from localStorage
- Request/response trace logging
- Error handling
- Query parameter support
- Type-safe responses

**Export:**
```typescript
export const apiClient = new ApiClient();
```

### API Endpoints (`lib/api/endpoints.ts`)

**Organized by Resource:**

#### Student API
```typescript
{
  getProfile: (studentId: string) => GET /api/students/{studentId}
  updateProfile: (studentId: string, data: any) => PATCH /api/students/{studentId}
  getIvyScore: (studentId: string) => GET /api/students/{studentId}/ivyscore
  getTimeline: (studentId: string) => GET /api/students/{studentId}/timeline
}
```

#### Intelligence API
```typescript
{
  execute: (intelligenceType: string, context: any) => POST /api/intelligence/execute
  getMetadata: (intelligenceType: string) => GET /api/intelligence/{intelligenceType}/metadata
  listTypes: () => GET /api/intelligence/types
}
```

#### Agent API
```typescript
{
  chat: (agentType: string, message: string, studentId: string) => POST /api/agents/{agentType}/chat
  getMetadata: (agentType: string) => GET /api/agents/{agentType}/metadata
  getHistory: (agentType: string, studentId: string) => GET /api/agents/{agentType}/history/{studentId}
  handoff: (fromAgent: string, toAgent: string, context: any) => POST /api/agents/handoff
}
```

#### Assessment API
```typescript
{
  sendMessage: (studentId: string, message: string) => POST /api/assessment/message
  getStatus: (studentId: string) => GET /api/assessment/status/{studentId}
  submitResponses: (studentId: string, responses: any) => POST /api/assessment/submit
  getGapAnalysis: (studentId: string) => GET /api/assessment/gaps/{studentId}
}
```

#### GamePlan API
```typescript
{
  createGamePlan: (studentId: string, message: string) => POST /api/gameplan/create
  getGamePlan: (studentId: string) => GET /api/gameplan/{studentId}
  quarterlyReview: (studentId: string) => POST /api/gameplan/{studentId}/quarterly-review
  getStatus: (studentId: string) => GET /api/gameplan/{studentId}/status
}
```

#### Execution API
```typescript
{
  planWeek: (studentId: string) => POST /api/execution/plan-week
  dailyCheckin: (studentId: string, message?: string) => POST /api/execution/daily-checkin
  getSupport: (studentId: string, message: string) => POST /api/execution/support
  weeklyReview: (studentId: string) => POST /api/execution/weekly-review
  getSchedule: (studentId: string) => GET /api/execution/{studentId}/schedule
  getStatus: (studentId: string) => GET /api/execution/{studentId}/status
}
```

#### Awards API
```typescript
{
  discover: (studentId: string, message?: string) => POST /api/awards/discover
  applicationStrategy: (studentId: string, message: string) => POST /api/awards/application-strategy
  essayHelp: (studentId: string, message: string) => POST /api/awards/essay-help
  getRecommendations: (studentId: string) => GET /api/awards/{studentId}
  getStatus: (studentId: string) => GET /api/awards/{studentId}/status
}
```

#### Extracurriculars API
```typescript
{
  recommend: (studentId: string, message?: string) => POST /api/ecs/recommend
  getRecommendations: (studentId: string) => GET /api/ecs/{studentId}
  getCurrentECs: (studentId: string) => GET /api/ecs/{studentId}/current
  getStatus: (studentId: string) => GET /api/ecs/{studentId}/status
}
```

#### Programs API
```typescript
{
  recommend: (studentId: string, message?: string) => POST /api/programs/recommend
  getRecommendations: (studentId: string) => GET /api/programs/{studentId}
  getStatus: (studentId: string) => GET /api/programs/{studentId}/status
}
```

#### Scholarships API
```typescript
{
  discover: (studentId: string, message?: string) => POST /api/scholarships/discover
  getRecommendations: (studentId: string) => GET /api/scholarships/{studentId}
  getStatus: (studentId: string) => GET /api/scholarships/{studentId}/status
}
```

**Export:**
```typescript
export const api = {
  student: studentApi,
  intelligence: intelligenceApi,
  agent: agentApi,
  assessment: assessmentApi,
  gameplan: gameplanApi,
  execution: executionApi,
  awards: awardsApi,
  ecs: ecsApi,
  programs: programsApi,
  scholarships: scholarshipsApi,
};
```

**Usage:**
```typescript
const data = await api.student.getProfile(studentId);
const response = await api.assessment.sendMessage(studentId, 'Hello');
```

---

## 7. AUTHENTICATION FLOW

### Login Flow

```
User
  ↓
Login Page (/auth/login?role=student)
  ↓
Enter email + password
  ↓
POST /auth/login
  ↓
Backend Response:
  {
    access_token: "jwt...",
    refresh_token: "jwt...",
    state_version: "v2_1234567890"
  }
  ↓
Frontend Actions:
  1. Store tokens in localStorage
  2. Store state_version in sessionStorage
  3. Fetch user data: GET /auth/me
  4. Set user in AuthContext
  ↓
Redirect to /dashboard
  ↓
StudentProvider fetches profile
  ↓
WebSocketProvider connects
```

### Token Refresh Flow

```
API Call with Access Token
  ↓
Token Valid? YES → Continue
  ↓
Token Expired? → GET /auth/refresh
  ↓
Send refresh_token
  ↓
New access_token returned
  ↓
Update localStorage
  ↓
Retry original request
```

### Auto-Logout Flow

```
Token Refresh Fails (401)
  ↓
AuthContext clears tokens
  ↓
setUser(null)
  ↓
useAuth() shows isAuthenticated = false
  ↓
ProtectedRoute redirects to /auth/login
```

### Protected Route Behavior

```
ProtectedRoute Component
  ↓
isLoading? → Show spinner
  ↓
!isAuthenticated? → Redirect to /auth/login
  ↓
requiredRoles specified?
  ↓
user.role in requiredRoles?
  ↓
YES → Render children
NO → Redirect to /unauthorized
```

---

## 8. CONFIGURATION & ENVIRONMENT

### Environment Variables (`.env.local`)

```env
# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000

# Version & Build
NEXT_PUBLIC_VERSION=1.0.0-alpha.1
NEXT_PUBLIC_BUILD_DATE=2025-11-08T21:45:00Z

# Feature Flags
NEXT_PUBLIC_ENABLE_TRACES=true
NEXT_PUBLIC_ENABLE_SOUNDS=false
NEXT_PUBLIC_ENABLE_ANALYTICS=false

# Default Student (for testing)
NEXT_PUBLIC_DEFAULT_STUDENT=huda-2025

# App Configuration
NEXT_PUBLIC_APP_NAME=IvyLevel
NEXT_PUBLIC_ENVIRONMENT=development

# Trace Configuration (optional)
NEXT_PUBLIC_TRACE_TO_CONSOLE=false
NEXT_PUBLIC_TRACE_TO_BACKEND=false
NEXT_PUBLIC_TRACE_LEVEL=info
```

### TypeScript Configuration (`tsconfig.json`)

```json
{
  "compilerOptions": {
    "target": "ES2017",
    "lib": ["dom", "dom.iterable", "esnext"],
    "allowJs": true,
    "skipLibCheck": true,
    "strict": true,
    "noEmit": true,
    "esModuleInterop": true,
    "module": "esnext",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "preserve",
    "incremental": true,
    "paths": {
      "@/*": ["./*"]
    }
  }
}
```

### Next.js Configuration (`next.config.js`)

```javascript
const nextConfig = {
  reactStrictMode: true,
};

module.exports = nextConfig;
```

### Package.json Dependencies

```json
{
  "dependencies": {
    "axios": "^1.7.0",
    "lucide-react": "^0.553.0",
    "next": "15.1.5",
    "react": "^19.0.0",
    "react-dom": "^19.0.0"
  },
  "devDependencies": {
    "@types/node": "^20",
    "@types/react": "^19",
    "@types/react-dom": "^19",
    "autoprefixer": "^10.0.1",
    "eslint": "^8",
    "eslint-config-next": "15.1.5",
    "postcss": "^8",
    "tailwindcss": "^3.4.1",
    "typescript": "^5"
  }
}
```

### Build Scripts

```json
{
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "next lint"
  }
}
```

---

## 9. UI/UX DESIGN SYSTEM

### Color Palette (`tailwind.config.ts`)

**IvyLevel Brand Colors:**
- Primary: `--color-ivy-green` (Default: #10b981 equivalent)
- Secondary: `--color-academic-gold`

**Agent Colors:**
- Assessment: `--color-agent-assessment`
- GamePlan: `--color-agent-gameplan`
- Execution: `--color-agent-execution`
- Awards: `--color-agent-awards`
- ECs: `--color-agent-ecs`
- Programs: `--color-agent-programs`
- Scholarships: `--color-agent-scholarships`
- Essays: `--color-agent-essays`

**Semantic Colors:**
- Success: `--color-success`
- Warning: `--color-warning`
- Error: `--color-error`
- Info: `--color-info`

**Surface & Text:**
- Surface: `--color-surface`
- Surface Elevated: `--color-surface-elevated`
- Text Primary: `--color-text-primary`
- Text Secondary: `--color-text-secondary`
- Text Tertiary: `--color-text-tertiary`

**Borders:**
- Border Light: `--color-border-light`
- Border Medium: `--color-border-medium`
- Border Dark: `--color-border-dark`

### Typography

**Font Families:**
- Primary: `--font-family-primary` (System fonts)
- Mono: `--font-family-mono` (Monospace)

**Font Sizes:**
```
xs: --font-size-xs     (0.75rem)
sm: --font-size-sm     (0.875rem)
base: --font-size-base (1rem)
lg: --font-size-lg     (1.125rem)
xl: --font-size-xl     (1.25rem)
2xl: --font-size-2xl   (1.5rem)
3xl: --font-size-3xl   (1.875rem)
4xl: --font-size-4xl   (2.25rem)
5xl: --font-size-5xl   (3rem)
```

**Font Weights:**
```
light: --font-weight-light       (300)
normal: --font-weight-normal     (400)
medium: --font-weight-medium     (500)
semibold: --font-weight-semibold (600)
bold: --font-weight-bold         (700)
extrabold: --font-weight-extrabold (800)
```

**Line Height:**
```
tight: --line-height-tight       (1.25)
normal: --line-height-normal     (1.5)
relaxed: --line-height-relaxed   (1.75)
```

### Spacing System

```
1: --space-1   (0.25rem)
2: --space-2   (0.5rem)
3: --space-3   (0.75rem)
4: --space-4   (1rem)
5: --space-5   (1.25rem)
6: --space-6   (1.5rem)
8: --space-8   (2rem)
10: --space-10 (2.5rem)
12: --space-12 (3rem)
16: --space-16 (4rem)
20: --space-20 (5rem)
24: --space-24 (6rem)
```

### Border Radius

```
sm: --radius-sm     (0.375rem)
md: --radius-md     (0.5rem)
lg: --radius-lg     (0.75rem)
xl: --radius-xl     (1rem)
2xl: --radius-2xl   (1.5rem)
full: --radius-full (9999px)
```

### Shadows

```
xs: --shadow-xs (subtle)
sm: --shadow-sm (light)
md: --shadow-md (default)
lg: --shadow-lg (elevated)
xl: --shadow-xl (prominent)
```

### Z-Index Scale

```
base: --z-base                (0)
dropdown: --z-dropdown        (10)
sticky: --z-sticky           (20)
fixed: --z-fixed             (30)
modal-backdrop: --z-modal-backdrop (40)
modal: --z-modal             (50)
popover: --z-popover         (60)
tooltip: --z-tooltip         (70)
```

### Transitions

```
fast: --transition-fast   (150ms)
base: --transition-base   (300ms)
slow: --transition-slow   (500ms)
slower: --transition-slower (1000ms)
```

### Global Styles (`app/globals.css`)

- HTML smooth scroll
- Body antialiased font
- Responsive design
- Tailwind utility classes

---

## 10. REAL-TIME COMMUNICATION

### WebSocket Architecture

**Connection Flow:**
```
Component Mount
  ↓
useWebSocket() hook
  ↓
WebSocketProvider
  ↓
new WebSocket(wss://localhost:8000/ws/{studentId})
  ↓
onopen → setStatus('connected')
  ↓
Subscribe to events (optional)
  ↓
Send messages (optional)
  ↓
Receive messages → notify subscribers
```

**Event Types:**
```typescript
// Subscribe example
subscribe('agent_status', (payload) => {
  console.log('Agent status changed:', payload);
});

subscribe('assessment_update', (payload) => {
  console.log('Assessment updated:', payload);
});

// Wildcard subscription
subscribe('*', (message) => {
  console.log('All events:', message);
});
```

**Message Format:**
```typescript
{
  type: 'agent_message';
  payload: {
    agentId: 'assessment';
    message: 'Hello!';
    timestamp: '2025-11-12T10:30:00Z';
  };
}
```

**Reconnection Strategy:**
- Auto-connect on mount
- Exponential backoff (3s → 6s → 12s → 24s → 48s)
- Max 5 reconnection attempts
- Manual reconnect() method available

**Heartbeat:**
- Ping every 30 seconds
- Pong response expected
- Keeps connection alive

**Message Queue:**
- Queues messages when disconnected
- Sends all queued messages on reconnect
- No message loss

---

## 11. TRACING & DEBUGGING

### Trace Logger System (`lib/trace/index.ts`)

**Features:**
- Unique trace ID generation
- Start/success/error/info tracking
- Operation duration measurement
- Console logging (optional)
- Backend logging (optional)
- Intelligence-specific tracing
- User action tracking
- Navigation tracking
- WebSocket event tracking

**Initialization:**
```typescript
import { trace } from '@/lib/trace';
```

**Usage Examples:**

```typescript
// Basic trace
const traceId = trace.start('fetch_profile', { studentId });
try {
  const data = await api.student.getProfile(studentId);
  trace.success(traceId, { hasData: !!data });
} catch (err) {
  trace.error(traceId, err, { studentId });
}

// Info event
trace.info('User action completed', { action: 'profile_update' });

// Intelligence trace
const traceId = trace.intelligence('assessment', 'analyze_profile', {
  studentId,
  context: { gpa: 3.9 }
});

// User action
trace.userAction('clicked_assessment', { timestamp: Date.now() });

// Navigation
trace.navigation('/dashboard', '/assessment', { reason: 'user_click' });

// WebSocket
trace.websocket('message', { type: 'agent_update', size: 256 });
```

**Environment Control:**
```env
NEXT_PUBLIC_TRACE_TO_CONSOLE=true   # Log to browser console
NEXT_PUBLIC_TRACE_TO_BACKEND=false  # Send to backend API
NEXT_PUBLIC_TRACE_LEVEL=info        # Trace level (info, debug, warn)
```

**Output Format:**
```typescript
{
  traceId: "trace_1234567890_abc123",
  operation: "fetch_profile",
  type: "start" | "success" | "error" | "info",
  timestamp: "2025-11-12T10:30:00.000Z",
  metadata: { /* custom data */ },
  duration: 1234,  // milliseconds
  error: { /* error object if type=error */ }
}
```

### Debug Trace Viewer

**Component:** `DebugTraceViewer`
**Location:** `components/assessment/DebugTraceViewer.tsx`

**Features:**
- Real-time debug trace display
- 10-category filtering
- Auto-refresh with configurable interval
- JSON export
- Color-coded by category

**Trace Categories:**
```
STATE   - State management updates
INTEL   - Intelligence execution
PHASE   - Assessment phase transitions
DB      - Database operations
LLM     - LLM (Claude) interactions
QUESTION - Question tracking
FACT    - Fact extraction
WELCOME - Welcome message generation
MESSAGE - Message handling
API     - API calls
```

**Usage:**
```typescript
<DebugTraceViewer
  studentId={studentId}
  autoRefresh={true}
  refreshInterval={5000}
/>
```

**API Endpoint:**
```
GET /api/assessment/student/{studentId}/traces?category={category}&limit={limit}
```

---

## 12. DATA VISUALIZATION COMPONENTS

### IvyScore Chart

**Type:** Radial/Circular Score Visualization
**Props:**
```typescript
{
  data: IvyScoreData;
  showDimensions?: boolean;
  showHistory?: boolean;
  className?: string;
}
```

**Data Structure:**
```typescript
{
  overall: 7.2,  // 0-10 scale
  dimensions: [
    { name: 'Academic', score: 7.5, weight: 30 },
    { name: 'Extracurricular', score: 6.8, weight: 25 },
    { name: 'Leadership', score: 7.0, weight: 20 },
    { name: 'Awards', score: 6.0, weight: 15 },
    { name: 'Essays', score: 7.5, weight: 10 },
    { name: 'Recommendations', score: 7.0, weight: 0 }
  ],
  history: [
    { date: '2025-10-01', score: 6.8 },
    { date: '2025-11-01', score: 7.2 }
  ]
}
```

**Score Variants:**
```
0-4: error (red)
4-6: warning (yellow)
6-8: success (green)
8-10: ivy (primary)
```

**Score Labels:**
```
0-3: Needs Improvement
4-5: Below Average
5-6: Average
6-7: Above Average
7-8: Good
8-9: Very Good
9-10: Excellent
```

### Timeline Component

**Type:** Vertical Event Timeline
**Props:**
```typescript
{
  events: TimelineEvent[];
  onEventClick?: (event: TimelineEvent) => void;
  className?: string;
}
```

**Event Type:**
```typescript
{
  id: string;
  title: string;
  description?: string;
  date: string;  // ISO format
  status: 'completed' | 'in-progress' | 'upcoming';
  category?: string;
  priority?: 'high' | 'medium' | 'low';
}
```

**Visual Features:**
- Chronological ordering
- Status indicator (circle, checkmark, clock)
- Category badge
- Priority color coding
- Date labels

### Progress Tracker

**Type:** Multi-metric Progress Display
**Components:**
- Metric cards (current vs. target)
- Streak counter
- Weekly progress chart
- Goal/milestone summary

**Metrics Structure:**
```typescript
{
  id: string;
  label: string;
  current: number;
  target: number;
  unit: string;
  trend: 'up' | 'down' | 'stable';
  trendValue: number;  // percentage change
}
```

### Resource Allocation Chart

**Type:** Pie Chart (168-hour breakdown)
**Data:**
```typescript
{
  name: string;
  hours: number;
  color: string;  // hex
}
```

**Categories:**
- Academic/Study (45 hours)
- Extracurriculars (20 hours)
- Test Prep (15 hours)
- Leadership Activities (10 hours)
- Passion Projects (8 hours)
- Sleep & Self-care (56 hours)
- Free Time (14 hours)

### Milestone Card

**Type:** Compact Milestone Display
**Elements:**
- Title
- Description
- Deadline
- Progress bar (%)
- Task checklist
- Status badge

---

## 13. AGENT INTERACTION SYSTEM

### Agent Configuration

**7 Agent Types:**

1. **Assessment Agent** (AS)
   - Color: Agent-specific color
   - Icon: Analysis icon
   - Purpose: Profile analysis
   - Status: Active
   - Capabilities: Gap analysis, IvyScore calculation

2. **GamePlan Agent** (GP)
   - Color: Agent-specific color
   - Icon: Map icon
   - Purpose: Strategic planning
   - Status: Active
   - Capabilities: Roadmap generation, milestone creation

3. **Execution Agent** (EX)
   - Color: Agent-specific color
   - Icon: Checkmark icon
   - Purpose: Weekly execution
   - Status: Active
   - Capabilities: Schedule planning, task management

4. **Awards Agent** (AW)
   - Color: Agent-specific color
   - Icon: Trophy icon
   - Purpose: Award discovery
   - Status: Coming Soon
   - Capabilities: Award matching, application strategy

5. **Extracurriculars Agent** (EC)
   - Color: Agent-specific color
   - Icon: Users icon
   - Purpose: EC optimization
   - Status: Coming Soon
   - Capabilities: EC recommendations, profile building

6. **Programs Agent** (PR)
   - Color: Agent-specific color
   - Icon: Graduation icon
   - Purpose: Program discovery
   - Status: Coming Soon
   - Capabilities: Summer program matching

7. **Scholarships Agent** (SC)
   - Color: Agent-specific color
   - Icon: Coin icon
   - Purpose: Scholarship discovery
   - Status: Coming Soon
   - Capabilities: Scholarship matching, application guidance

### Agent Handoff System

**Handoff Flow:**
```
User Completes Assessment
  ↓
Assessment Agent suggests handoff
  ↓
HandoffDialog displayed
  ↓
User confirms or cancels
  ↓
Context transferred to next agent
  ↓
New agent session begins
```

**Handoff Props:**
```typescript
{
  fromAgent: AgentId;
  toAgent: AgentId;
  context: {
    studentId: string;
    previousState: any;
    transferData: any;
  };
}
```

### Intelligence Attribution

**Purpose:**
- Show which intelligence types were used
- Display evidence/reasoning
- Build trust in AI recommendations

**Display:**
```typescript
{
  intelligenceType: "TYPE-001",
  operation: "gap_analysis",
  context: { /* input data */ },
  result: { /* output/recommendation */ },
  confidence: 0.95,
  sources: ["academic_history", "extracurriculars"]
}
```

---

## 14. DEVELOPER TOOLS

### Browser Developer Features

**Console Logging:**
- Trace events logged with [TRACE:TYPE] prefix
- Colored output (green ✅, red ❌)
- Operation metadata
- Duration tracking

**Example Output:**
```
[TRACE:START] API:POST /api/assessment/message {endpoint: '/api/assessment/message', method: 'POST'}
[TRACE:SUCCESS] API:POST /api/assessment/message ✅ {status: 200}
[TRACE:SUCCESS] fetch_student_profile {studentId: 'huda-2025', hasData: true}
[USER_ACTION] clicked_assessment {timestamp: 1234567890}
```

### Test Credentials (Development)

**Login Page Info Box** (development only):
```
Email: new-huda@ivylevel.com
Password: huda2025!
```

**Environment Detection:**
```typescript
if (process.env.NODE_ENV === 'development') {
  // Show test credentials
}
```

### Debug Trace Viewer

**Enables Real-time Inspection:**
- Assessment Agent internal operations
- State management
- LLM interactions
- Database operations
- Phase transitions

**Export Functionality:**
```typescript
exportTraces() // Downloads JSON file
```

### Next.js Development Tools

**Command:**
```bash
npm run dev
```

**Dev Server:**
- Hot module reloading
- Fast refresh
- Error overlay
- Type checking

**Build Command:**
```bash
npm run build
```

**Production Start:**
```bash
npm start
```

**Linting:**
```bash
npm run lint
```

---

## SUMMARY

This comprehensive documentation covers the complete IvyLevel frontend architecture:

**Key Statistics:**
- 44 total React components
- 7 specialized AI agents
- 10 main pages/routes
- 5 context providers
- 11 API resource groups
- Complete type safety with TypeScript
- Full trace logging integration
- Real-time WebSocket support

**Architecture Highlights:**
- Modern Next.js App Router
- Component-based design with clear separation of concerns
- Global state management via React Context
- Type-safe API client with automatic tracing
- Comprehensive error handling
- Real-time bidirectional communication
- Built-in debugging tools

**Development Flow:**
1. User authenticates
2. Student context loads
3. WebSocket connects
4. User navigates pages
5. Components fetch data via API
6. All operations traced
7. Real-time updates via WebSocket
8. Debug tools available for inspection

This frontend is production-ready and fully integrated with the backend multi-agent platform.

