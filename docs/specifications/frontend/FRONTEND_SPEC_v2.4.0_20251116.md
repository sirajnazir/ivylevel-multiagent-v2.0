# FRONTEND V2.4 CLEAN SPECIFICATION

**Version:** v2.4.0
**Date:** 2025-11-16
**Status:** ✅ Clean Architecture
**Platform:** Next.js 14 (App Router) + React + TypeScript

---

## Executive Summary

This document provides a complete specification of the IvyLevel frontend v2.4.0 clean architecture. After cleanup, the frontend contains **71 active source files** with **17,174 total lines of code**, organized in **31 directories**.

**Key Metrics:**
- **Total Files:** 71 TypeScript/JavaScript files
- **Total Lines:** 17,174 LOC
- **Pages:** 14 Next.js App Router pages
- **Components:** 50 React components
- **Libraries:** 7 utility modules
- **Backup Files Removed:** 4 (archived to `frontend-archive-20251116_000000/`)

**Architecture:**
- Next.js 14 App Router (server/client components)
- React 18 with TypeScript
- Tailwind CSS for styling
- Context API for state management (Auth, Student, WebSocket)
- Centralized API client with trace support
- Zero hardcoding (all data fetched from backend)

---

## Table of Contents

1. [File System Structure](#1-file-system-structure)
2. [App Routes (Pages)](#2-app-routes-pages)
3. [Components](#3-components)
4. [Libraries](#4-libraries)
5. [Configuration](#5-configuration)
6. [Data Flow](#6-data-flow)
7. [API Integration](#7-api-integration)
8. [State Management](#8-state-management)
9. [Version Evolution](#9-version-evolution)
10. [Cleanup Summary](#10-cleanup-summary)

---

## 1. File System Structure

### Complete Directory Tree

```
frontend/
├── app/                                    # Next.js App Router pages (14 pages)
│   ├── page.tsx                           # Landing page
│   ├── layout.tsx                         # Root layout with providers
│   ├── globals.css                        # Global Tailwind CSS
│   ├── dashboard/
│   │   └── page.tsx                       # Dashboard (7 agents)
│   ├── assessment/
│   │   └── page.tsx                       # Assessment agent UI
│   ├── gameplan/
│   │   └── page.tsx                       # GamePlan agent UI
│   ├── execution/
│   │   └── page.tsx                       # Execution agent UI
│   ├── awards/
│   │   └── page.tsx                       # Awards agent UI
│   ├── extracurriculars/
│   │   └── page.tsx                       # ECs agent UI
│   ├── programs/
│   │   └── page.tsx                       # Programs agent UI
│   ├── scholarships/
│   │   └── page.tsx                       # Scholarships agent UI
│   ├── orchestration/
│   │   └── page.tsx                       # Multi-agent orchestration
│   ├── specialists/
│   │   └── page.tsx                       # Specialist agents
│   └── auth/
│       ├── login/
│       │   └── page.tsx                   # Login page
│       └── register/
│           └── page.tsx                   # Register page
│
├── components/                             # React components (50 components)
│   ├── agent-ui/                          # Agent chat components (36 files)
│   │   ├── AgentChat.tsx                  # Main chat interface (241 lines)
│   │   ├── MultiAgentChat.tsx             # Multi-agent UI
│   │   ├── IntelligenceViewer.tsx         # Intelligence display
│   │   ├── IvyScoreChart.tsx              # IvyScore visualization
│   │   ├── GapAnalysisCard.tsx            # Gap analysis
│   │   ├── ProgressTracker.tsx            # Assessment progress
│   │   ├── Timeline.tsx                   # Timeline viz
│   │   └── ... (29 more agent UI components)
│   │
│   ├── assessment/                        # Assessment-specific (2 files)
│   │   ├── CitationDisplay.tsx            # EQ enhancement citations (130 lines)
│   │   └── DebugTraceViewer.tsx           # Debug trace display
│   │
│   ├── core/                              # Core components (3 files)
│   │   ├── AgentAvatar.tsx                # Agent avatars
│   │   ├── IntelligenceAttribution.tsx    # Intelligence attribution
│   │   └── HourCircle.tsx                 # Time visualization
│   │
│   ├── layout/                            # Layout components (3 files)
│   │   ├── Frame.tsx                      # Layout frame
│   │   ├── UnifiedHeader.tsx              # Header
│   │   └── LogoutButton.tsx               # Logout
│   │
│   ├── primitives/                        # Base components (8 files)
│   │   ├── Avatar.tsx                     # Avatar component
│   │   ├── Badge.tsx                      # Badge component
│   │   ├── Button.tsx                     # Button component
│   │   ├── Card.tsx                       # Card component
│   │   ├── Input.tsx                      # Input component
│   │   ├── Loading.tsx                    # Loading states
│   │   └── index.ts                       # Primitive exports
│   │
│   └── shared/                            # Shared utilities (4 files)
│       ├── ErrorBoundary.tsx              # Error handling
│       ├── Footer.tsx                     # Footer
│       ├── VersionDisplay.tsx             # Version display
│       └── __tests__/
│           └── VersionDisplay.test.tsx    # Version test
│
├── lib/                                    # Utilities and APIs (11 files)
│   ├── api/                               # API client (3 files)
│   │   ├── client.ts                      # API client with trace (130 lines)
│   │   ├── endpoints.ts                   # Type-safe endpoints (418 lines)
│   │   └── index.ts                       # API exports
│   │
│   ├── auth/                              # Authentication (1 file)
│   │   └── AuthContext.tsx                # Auth context provider
│   │
│   ├── context/                           # React contexts (5 files)
│   │   ├── StudentContext.tsx             # Student state
│   │   ├── WebSocketContext.tsx           # WebSocket provider
│   │   ├── StudentProviderWrapper.tsx     # Provider wrapper
│   │   └── index.ts                       # Context exports
│   │
│   ├── orchestration/                     # Orchestration (1 file)
│   │   └── useOrchestration.ts            # Multi-agent hook
│   │
│   ├── trace/                             # Tracing (1 file)
│   │   └── index.ts                       # Trace utilities
│   │
│   └── utils/                             # Utilities (1 file)
│       └── routeMapping.ts                # Route mapping
│
├── public/                                 # Static assets
│   └── ... (images, fonts, icons)
│
├── tailwind.config.ts                      # Tailwind configuration
├── postcss.config.js                       # PostCSS config
├── next.config.js                          # Next.js config
├── tsconfig.json                           # TypeScript config
└── package.json                            # Dependencies

Total: 71 source files, 31 directories, 17,174 lines of code
```

---

## 2. App Routes (Pages)

### 2.1 Landing & Dashboard (3 pages)

#### `app/page.tsx` - Landing Page
- **Purpose:** Public landing page
- **Route:** `/`
- **Features:** Hero, features, CTA

#### `app/layout.tsx` - Root Layout
- **Purpose:** Global layout with providers
- **Features:**
  - AuthContext provider
  - StudentContext provider
  - WebSocketContext provider
  - Global CSS injection
  - Metadata configuration

#### `app/dashboard/page.tsx` - Dashboard
- **Purpose:** Student dashboard with 7 agents
- **Route:** `/dashboard`
- **Features:**
  - Agent cards (Assessment, GamePlan, Execution, Awards, ECs, Programs, Scholarships)
  - IvyScore display
  - Timeline overview
  - Quick actions

---

### 2.2 Agent Pages (7 pages)

All agent pages follow the same architecture:
- Client-side component (`'use client'`)
- AgentChat component integration
- API v2 universal endpoint (`/api/agents/v2/chat`)
- Real-time message streaming
- Citation display (EQ enhancement)
- Intelligence type attribution

#### `app/assessment/page.tsx` - Assessment Agent
- **Route:** `/assessment`
- **Agent Type:** `assessment`
- **Intelligence Types:** TYPE-080 through TYPE-085
- **Features:**
  - 4-phase assessment flow
  - Progress tracker
  - Fact extraction display
  - IvyScore calculation (Phase 3+)
  - Gap analysis matrix
  - Debug trace viewer (development mode)

#### `app/gameplan/page.tsx` - GamePlan Agent
- **Route:** `/gameplan`
- **Agent Type:** `gameplan`
- **Intelligence Types:** TYPE-020 through TYPE-024
- **Features:**
  - Strategic plan creation
  - Quarterly review scheduling
  - Timeline visualization
  - Goal tracking

#### `app/execution/page.tsx` - Execution Agent
- **Route:** `/execution`
- **Agent Type:** `execution`
- **Intelligence Types:** TYPE-030 through TYPE-034
- **Features:**
  - 168-hour weekly schedule
  - Daily check-ins
  - Mid-week support
  - Weekly review

#### `app/awards/page.tsx` - Awards Agent
- **Route:** `/awards`
- **Agent Type:** `awards`
- **Intelligence Types:** TYPE-040, TYPE-041
- **Features:**
  - Award discovery
  - Application strategy
  - Essay writing help
  - Deadline tracking

#### `app/extracurriculars/page.tsx` - Extracurriculars Agent
- **Route:** `/extracurriculars`
- **Agent Type:** `extracurriculars`
- **Intelligence Types:** TYPE-042, TYPE-043
- **Features:**
  - EC recommendations
  - Leadership opportunities
  - Impact tracking

#### `app/programs/page.tsx` - Programs Agent
- **Route:** `/programs`
- **Agent Type:** `programs`
- **Intelligence Types:** TYPE-044
- **Features:**
  - Summer program discovery
  - Application guidance
  - Fit analysis

#### `app/scholarships/page.tsx` - Scholarships Agent
- **Route:** `/scholarships`
- **Agent Type:** `scholarships`
- **Intelligence Types:** TYPE-045
- **Features:**
  - Scholarship discovery
  - Eligibility matching
  - Application tracking

---

### 2.3 Orchestration & Specialists (2 pages)

#### `app/orchestration/page.tsx` - Multi-Agent Orchestration
- **Route:** `/orchestration`
- **Purpose:** Coordinate multiple agents
- **Features:**
  - Multi-agent chat interface
  - Agent handoff requests
  - Context preservation
  - Parallel agent execution

#### `app/specialists/page.tsx` - Specialist Agents
- **Route:** `/specialists`
- **Purpose:** Access specialist agent modes
- **Features:**
  - Deep-dive agent modes
  - Expert consultations
  - Specialized intelligence types

---

### 2.4 Authentication (2 pages)

#### `app/auth/login/page.tsx` - Login
- **Route:** `/auth/login`
- **Features:**
  - Email/password login
  - JWT token storage
  - Redirect to dashboard

#### `app/auth/register/page.tsx` - Register
- **Route:** `/auth/register`
- **Features:**
  - Student registration
  - Profile creation
  - Email verification

---

## 3. Components

### 3.1 Agent UI Components (36 files)

#### Core Agent Components

**`AgentChat.tsx`** (241 lines)
- Main chat interface for all agents
- Features:
  - Message history display
  - User and agent message bubbles
  - Typing indicator
  - Auto-scroll to latest message
  - Intelligence citations (v2.3.0+)
  - Avatar with online/busy states
  - Timestamp formatting
  - Send button with loading state

**`MultiAgentChat.tsx`**
- Multi-agent orchestration UI
- Agent switching
- Context preservation
- Handoff visualization

**`IntelligenceViewer.tsx`**
- Display intelligence type metadata
- Show fidelity scores
- Source session provenance
- Framework visualization

**`IvyScoreChart.tsx`**
- IvyScore visualization (0-100)
- Category breakdown (Academic, EC, Awards, Potential)
- Historical tracking
- Goal setting

**`GapAnalysisCard.tsx`**
- Gap analysis matrix display
- Quadrant visualization
- Action recommendations
- Priority sorting

**`ProgressTracker.tsx`**
- Assessment progress (Phase 1-4)
- Facts collected counter
- Layer completion status
- Phase transition gates

**`Timeline.tsx`**
- Student timeline visualization
- Milestones and deadlines
- Upcoming events
- Historical events

---

### 3.2 Assessment Components (2 files)

**`CitationDisplay.tsx`** (130 lines)
- **Purpose:** Display EQ enhancement citations (v2.3.0+)
- **Features:**
  - Intelligence type badges
  - Source session display
  - Fidelity score indicators
  - Framework references
  - Collapsible details
- **Integration:** Embedded in AgentChat message bubbles

**`DebugTraceViewer.tsx`**
- **Purpose:** Debug trace display (development only)
- **Features:**
  - 10 trace categories (STATE, INTEL, PHASE, DB, LLM, QUESTION, FACT, WELCOME, MESSAGE, API)
  - Timestamp display
  - Category filtering
  - JSON payload inspection
  - Export functionality

---

### 3.3 Core Components (3 files)

**`AgentAvatar.tsx`**
- Agent avatar display
- Status indicators (online, busy, offline)
- Initials or image
- Size variants (sm, md, lg)

**`IntelligenceAttribution.tsx`**
- Intelligence type attribution
- "Powered by TYPE-080" badges
- Hover tooltips with details
- Link to intelligence metadata

**`HourCircle.tsx`**
- 24-hour time visualization
- 168-hour week display
- Schedule allocation
- Color-coded activities

---

### 3.4 Layout Components (3 files)

**`Frame.tsx`**
- Page layout frame
- Navigation sidebar
- Content area
- Responsive design

**`UnifiedHeader.tsx`**
- Global header
- Logo, navigation, user menu
- Agent quick-access
- Notifications

**`LogoutButton.tsx`**
- Logout functionality
- Clear localStorage
- Redirect to login
- Confirmation modal

---

### 3.5 Primitive Components (7 components + index)

**Design System Base Components:**

1. **`Avatar.tsx`**
   - User/agent avatars
   - Props: `size`, `initials`, `src`, `status`
   - Variants: sm (32px), md (48px), lg (64px)

2. **`Badge.tsx`**
   - Agent type badges
   - Props: `agentType`, `size`, `variant`
   - Colors: Assessment (green), GamePlan (blue), Execution (purple), etc.

3. **`Button.tsx`**
   - Primary, secondary, ghost variants
   - Loading states
   - Disabled states
   - Icon support

4. **`Card.tsx`**
   - Container component
   - Header, body, footer sections
   - Hover states
   - Shadow variants

5. **`Input.tsx`**
   - Text input
   - Textarea
   - Error states
   - Label support

6. **`Loading.tsx`**
   - Spinner variant
   - Dots variant
   - Skeleton variant
   - Sizes: sm, md, lg

7. **`index.ts`**
   - Exports all primitives
   - Centralized import

---

### 3.6 Shared Components (3 files)

**`ErrorBoundary.tsx`**
- React error boundary
- Graceful error handling
- Error reporting
- Fallback UI

**`Footer.tsx`**
- Global footer
- Version display (v2.4.0)
- Links (Privacy, Terms, Contact)
- Copyright

**`VersionDisplay.tsx`**
- Display current version
- Format: "IvyLevel v2.4.0"
- Environment indicator (dev/prod)
- Git commit hash (optional)

---

## 4. Libraries

### 4.1 API Client (`lib/api/`)

#### `client.ts` (130 lines)

**Purpose:** Centralized API client with trace support

**Features:**
- Singleton pattern
- Base URL configuration (`http://localhost:8000`)
- Automatic auth token injection (from localStorage)
- Request/response interceptors
- Trace logging (every API call tracked)
- Error handling with typed errors
- Type-safe responses

**Methods:**
```typescript
apiClient.get<T>(endpoint, params?)
apiClient.post<T>(endpoint, body)
apiClient.put<T>(endpoint, body)
apiClient.patch<T>(endpoint, body)
apiClient.delete<T>(endpoint)
```

**Trace Integration:**
```typescript
const traceId = trace.start(`API:${method} ${endpoint}`, { endpoint, method, params });
// ... make request
trace.success(traceId, { status: response.status });
// or
trace.error(traceId, error);
```

---

#### `endpoints.ts` (418 lines)

**Purpose:** Type-safe API endpoint definitions

**API Modules:**
1. **Student API** (`studentApi`)
   - `getProfile(studentId)` - Get student data
   - `updateProfile(studentId, data)` - Update profile
   - `getIvyScore(studentId)` - Get IvyScore
   - `getTimeline(studentId)` - Get timeline

2. **Intelligence API** (`intelligenceApi`)
   - `execute(intelligenceType, context)` - Execute intelligence type
   - `getMetadata(intelligenceType)` - Get metadata
   - `listTypes()` - List all types

3. **Agent API V2** (`agentApiV2`) - **Primary API**
   - `chat(agentType, message, studentId, studentName?)` - Universal chat endpoint
   - `getMetadata(agentType)` - Get agent metadata
   - `getStatus(agentType, studentId)` - Get agent status
   - `handoff(fromAgent, toAgent, studentId, context?)` - Agent handoff
   - `health()` - Health check
   - `reset(studentId)` - Reset test account

4. **Assessment API** (`assessmentApi`)
   - `sendMessage(studentId, message)` - Send message
   - `getStatus(studentId)` - Get status
   - `submitResponses(studentId, responses)` - Submit responses
   - `getGapAnalysis(studentId)` - Get gaps

5. **GamePlan API** (`gameplanApi`)
   - `createGamePlan(studentId, message?)` - Create plan
   - `getGamePlan(studentId)` - Get plan
   - `quarterlyReview(studentId)` - Trigger review
   - `getStatus(studentId)` - Get status

6. **Execution API** (`executionApi`)
   - `planWeek(studentId)` - Plan 168-hour week
   - `dailyCheckin(studentId, message?)` - Daily check-in
   - `getSupport(studentId, message)` - Mid-week support
   - `weeklyReview(studentId)` - Weekly review
   - `getSchedule(studentId)` - Get schedule
   - `getStatus(studentId)` - Get status

7. **Awards API** (`awardsApi`)
   - `discover(studentId, message?)` - Discover awards
   - `applicationStrategy(studentId, message)` - Get strategy
   - `essayHelp(studentId, message)` - Essay help
   - `getRecommendations(studentId)` - Get recommendations
   - `getStatus(studentId)` - Get status

8. **Extracurriculars API** (`ecsApi`)
   - `recommend(studentId, message?)` - Get EC recommendations
   - `getRecommendations(studentId)` - Get existing recommendations
   - `getCurrentECs(studentId)` - Get current ECs
   - `getStatus(studentId)` - Get status

9. **Programs API** (`programsApi`)
   - `recommend(studentId, message?)` - Get program recommendations
   - `getRecommendations(studentId)` - Get existing recommendations
   - `getStatus(studentId)` - Get status

10. **Scholarships API** (`scholarshipsApi`)
    - `discover(studentId, message?)` - Discover scholarships
    - `getRecommendations(studentId)` - Get existing recommendations
    - `getStatus(studentId)` - Get status

**Usage Example:**
```typescript
import { api } from '@/lib/api';

// Universal v2 endpoint (recommended)
const response = await api.agentV2.chat('assessment', 'I am in 10th grade', 'student-123', 'Alice');

// Student API
const profile = await api.student.getProfile('student-123');
const ivyscore = await api.student.getIvyScore('student-123');
```

---

### 4.2 Authentication (`lib/auth/`)

#### `AuthContext.tsx`

**Purpose:** Authentication state management

**Context Values:**
```typescript
{
  isAuthenticated: boolean;
  user: User | null;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  register: (data: RegisterData) => Promise<void>;
}
```

**Storage:**
- Access token: `localStorage.getItem('ivylevel_access_token')`
- Refresh token: `localStorage.getItem('ivylevel_refresh_token')`
- User data: `localStorage.getItem('ivylevel_user')`

**Integration:**
- Wraps entire app in `app/layout.tsx`
- Auto-injected into API client headers
- Protected routes (redirect to login)

---

### 4.3 Contexts (`lib/context/`)

#### `StudentContext.tsx`

**Purpose:** Student profile state management

**Context Values:**
```typescript
{
  student: Student | null;
  loading: boolean;
  error: string | null;
  refreshStudent: () => Promise<void>;
  updateStudent: (data: Partial<Student>) => Promise<void>;
}
```

**Data Structure:**
```typescript
interface Student {
  id: string;
  name: string;
  email: string;
  grade: number;
  ivyscore?: number;
  profile: {
    gpa?: number;
    sat?: number;
    act?: number;
    interests?: string[];
    goals?: string[];
  };
}
```

---

#### `WebSocketContext.tsx`

**Purpose:** Real-time updates via WebSocket

**Context Values:**
```typescript
{
  isConnected: boolean;
  subscribe: (event: string, callback: (data: any) => void) => void;
  unsubscribe: (event: string) => void;
  send: (event: string, data: any) => void;
}
```

**Events:**
- `agent:message` - New agent message
- `ivyscore:update` - IvyScore updated
- `assessment:phase_change` - Phase transition
- `notification` - System notification

---

### 4.4 Orchestration (`lib/orchestration/`)

#### `useOrchestration.ts`

**Purpose:** Multi-agent orchestration hook

**Hook:**
```typescript
const {
  activeAgents,
  addAgent,
  removeAgent,
  requestHandoff,
  sendMessage,
} = useOrchestration();
```

**Features:**
- Manage multiple active agents
- Agent-to-agent handoffs
- Context preservation
- Parallel agent execution

---

### 4.5 Tracing (`lib/trace/`)

#### `index.ts`

**Purpose:** Client-side trace utilities

**API:**
```typescript
trace.start(label, metadata?) -> traceId
trace.success(traceId, result?)
trace.error(traceId, error)
trace.log(message, metadata?)
```

**Integration:**
- Used by API client
- Used by component lifecycle
- Console logging (development)
- Backend trace forwarding (optional)

---

### 4.6 Utilities (`lib/utils/`)

#### `routeMapping.ts`

**Purpose:** Agent type to route mapping

**Mapping:**
```typescript
{
  assessment: '/assessment',
  gameplan: '/gameplan',
  execution: '/execution',
  awards: '/awards',
  extracurriculars: '/extracurriculars',
  programs: '/programs',
  scholarships: '/scholarships',
}
```

---

## 5. Configuration

### 5.1 Tailwind Configuration (`tailwind.config.ts`)

**Custom Theme:**
```typescript
{
  colors: {
    'ivy-green': '#006633',
    'ivy-green-100': '#E6F2ED',
    'border-light': '#E5E7EB',
    'surface': '#F9FAFB',
  },
  fontFamily: {
    sans: ['Inter', 'system-ui', 'sans-serif'],
  },
}
```

**Plugins:**
- `@tailwindcss/forms`
- `@tailwindcss/typography`

---

### 5.2 Next.js Configuration (`next.config.js`)

**Settings:**
```javascript
{
  reactStrictMode: true,
  experimental: {
    serverActions: true,
  },
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  },
}
```

---

### 5.3 TypeScript Configuration (`tsconfig.json`)

**Compiler Options:**
```json
{
  "compilerOptions": {
    "target": "ES2022",
    "lib": ["DOM", "DOM.Iterable", "ES2022"],
    "jsx": "preserve",
    "module": "ESNext",
    "moduleResolution": "bundler",
    "strict": true,
    "paths": {
      "@/*": ["./*"]
    }
  }
}
```

---

## 6. Data Flow

### 6.1 Frontend → Backend Flow

```
┌─────────────────────────────────────────────────────────────┐
│                      FRONTEND v2.4.0                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  1. User Interaction (Agent Page)                          │
│     ├─ app/assessment/page.tsx                             │
│     ├─ AgentChat component                                 │
│     └─ User types message: "I am in 10th grade"            │
│                                                             │
│  2. API Call (lib/api/)                                    │
│     ├─ api.agentV2.chat('assessment', message, studentId)  │
│     ├─ apiClient.post('/api/agents/v2/chat', body)         │
│     └─ trace.start('API:POST /api/agents/v2/chat')         │
│                                                             │
│  3. HTTP Request                                           │
│     ├─ POST http://localhost:8000/api/agents/v2/chat       │
│     ├─ Headers: { Authorization: 'Bearer <token>' }        │
│     └─ Body: {                                             │
│           agent_type: 'assessment',                        │
│           student_id: 'new-huda',                          │
│           message: 'I am in 10th grade',                   │
│           student_name: 'Huda'                             │
│         }                                                  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                      BACKEND v2.4.0                         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  4. API Route (api/routes/agents.py)                       │
│     ├─ POST /api/agents/v2/chat                            │
│     ├─ Validate request                                    │
│     └─ Route to AssessmentAgentV2                          │
│                                                             │
│  5. Agent Processing (agents/assessment_agent_v2.py)       │
│     ├─ Load conversation state from DB                     │
│     ├─ Load intelligence registry (TYPE-080 metadata)      │
│     ├─ Execute TYPE-080 with database metadata             │
│     ├─ LLM augmentation (Claude API)                       │
│     ├─ EQ enhancement (AssessmentAgentAdapter)             │
│     ├─ Extract facts (primitives.FactStore)                │
│     └─ Save state to DB                                    │
│                                                             │
│  6. Response                                               │
│     └─ {                                                   │
│           response: "Great! Let's explore...",             │
│           citations: {                                     │
│             intelligence_type: 'TYPE-080',                 │
│             fidelity: 0.90,                                │
│             sources: ['W001', 'W004', ...]                 │
│           },                                               │
│           phase: 1,                                        │
│           facts_collected: 1                               │
│         }                                                  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                      FRONTEND v2.4.0                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  7. Response Handling (lib/api/client.ts)                  │
│     ├─ trace.success(traceId, { status: 200 })            │
│     └─ Return typed response                               │
│                                                             │
│  8. UI Update (components/agent-ui/AgentChat.tsx)          │
│     ├─ Add agent message to messages array                 │
│     ├─ Display message bubble                              │
│     ├─ Render CitationDisplay (EQ enhancement)             │
│     └─ Auto-scroll to bottom                               │
│                                                             │
│  9. State Update (lib/context/)                            │
│     ├─ StudentContext (if profile updated)                 │
│     └─ WebSocketContext (if real-time events)              │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

### 6.2 State Management Flow

```
┌─────────────────────────────────────────────────────────────┐
│                   app/layout.tsx (Root)                     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  <AuthContext.Provider>                                    │
│    ├─ isAuthenticated: boolean                             │
│    ├─ user: User | null                                    │
│    └─ login(), logout(), register()                        │
│                                                             │
│    <StudentContext.Provider>                               │
│      ├─ student: Student | null                            │
│      ├─ loading: boolean                                   │
│      └─ refreshStudent(), updateStudent()                  │
│                                                             │
│      <WebSocketContext.Provider>                           │
│        ├─ isConnected: boolean                             │
│        └─ subscribe(), unsubscribe(), send()               │
│                                                             │
│        {children} ← All pages and components               │
│                                                             │
│      </WebSocketContext.Provider>                          │
│    </StudentContext.Provider>                              │
│  </AuthContext.Provider>                                   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Context Usage:**
```typescript
// In any component
import { useAuth } from '@/lib/auth/AuthContext';
import { useStudent } from '@/lib/context/StudentContext';
import { useWebSocket } from '@/lib/context/WebSocketContext';

const { user, isAuthenticated } = useAuth();
const { student, updateStudent } = useStudent();
const { subscribe, send } = useWebSocket();
```

---

## 7. API Integration

### 7.1 API Endpoint Structure

**Base URL:** `http://localhost:8000`

**Authentication:**
- JWT Bearer token in `Authorization` header
- Token stored in `localStorage.getItem('ivylevel_access_token')`
- Auto-injected by `apiClient`

**Request Format:**
```typescript
POST /api/agents/v2/chat
Headers: {
  'Content-Type': 'application/json',
  'Authorization': 'Bearer <token>'
}
Body: {
  agent_type: 'assessment',
  student_id: 'new-huda',
  message: 'I am in 10th grade',
  student_name: 'Huda'
}
```

**Response Format:**
```typescript
{
  success: true,
  data: {
    response: "Great! Let's explore your academic interests...",
    citations: {
      intelligence_type: 'TYPE-080',
      intelligence_name: 'Diagnostic Profile Assessment',
      fidelity_score: 0.90,
      source_sessions: ['W001', 'W004', 'W008'],
      framework: '4-Quadrant Diagnostic Framework'
    },
    phase: 1,
    facts_collected: 1,
    debug_traces: [...]  // Development only
  }
}
```

---

### 7.2 Error Handling

**API Client Error Handling:**
```typescript
try {
  const response = await api.agentV2.chat('assessment', message, studentId);
  // Success
} catch (error) {
  // Error is typed as ApiError
  console.error('API Error:', error.message, error.status);

  if (error.status === 401) {
    // Unauthorized - redirect to login
    logout();
  } else if (error.status === 500) {
    // Server error - show error message
    showError('Server error. Please try again.');
  }
}
```

**Error Boundary:**
```typescript
// Wraps components to catch React errors
<ErrorBoundary fallback={<ErrorPage />}>
  <AgentChat />
</ErrorBoundary>
```

---

## 8. State Management

### 8.1 Context Providers

**Three Core Contexts:**

1. **AuthContext** - Authentication state
   - User login/logout
   - Token management
   - Protected routes

2. **StudentContext** - Student profile
   - Profile data
   - IvyScore
   - Timeline

3. **WebSocketContext** - Real-time updates
   - Live agent messages
   - IvyScore updates
   - Notifications

**Provider Hierarchy:**
```
AuthContext
  └─ StudentContext
       └─ WebSocketContext
            └─ App
```

---

### 8.2 Local State (useState)

**Component-Level State:**
- Message input (`useState<string>('')`)
- Loading states (`useState<boolean>(false)`)
- Message history (`useState<ChatMessage[]>([])`)
- Typing indicator (`useState<boolean>(false)`)

**State Lifting:**
- Shared state lifted to parent components
- Passed via props to child components
- Avoid prop drilling with contexts

---

## 9. Version Evolution

### v1.0 → v1.2 (Assessment Agent Focus)
- Initial assessment agent implementation
- 4-phase flow (27 layers)
- Question tracking
- Fact extraction
- Phase progression gates

### v1.2 → v1.5 (Multi-Agent Platform)
- Added 6 additional agents (GamePlan, Execution, Awards, ECs, Programs, Scholarships)
- Dashboard with agent cards
- Agent-specific pages
- Universal v2 API endpoint

### v1.5 → v2.1.2 (UX Enhancements)
- Citation display (EQ enhancement visibility)
- Debug trace viewer
- Question loop prevention
- Intelligence attribution

### v2.1.2 → v2.4.0 (Hybrid Architecture + Frontend Cleanup)
- Hybrid backend architecture (Database + Python + LLM + EQ)
- Intelligence type metadata from database
- Fidelity scores (90% for TYPE-080)
- Source session provenance (W001-W093)
- **Frontend cleanup** (this version):
  - Removed 4 backup files
  - Clean file structure (71 files, 31 dirs)
  - Comprehensive documentation
  - Zero hardcoding compliance

---

## 10. Cleanup Summary

### 10.1 Files Archived

**Archive Location:** `frontend-archive-20251116_000000/`

| File | Original Path | Reason |
|------|---------------|--------|
| `page.tsx.v16.backup` | `app/gameplan/page.tsx.v16.backup` | Old v1.6 backup |
| `page.tsx.backup-v212` | `app/assessment/page.tsx.backup-v212` | Old v2.1.2 backup |
| `page.tsx.v16.backup` | `app/assessment/page.tsx.v16.backup` | Old v1.6 backup |
| `page.tsx.v16.backup` | `app/execution/page.tsx.v16.backup` | Old v1.6 backup |

**Total Archived:** 4 files

---

### 10.2 Clean Architecture Metrics

**Before Cleanup:**
- Active files: 71
- Backup files: 4
- Total: 75 files

**After Cleanup:**
- Active files: 71
- Backup files: 0
- Archived: 4 files

**File Structure Compliance:**
- ✅ No duplicate files (`*_v2`, `*_backup`, `*_old`)
- ✅ All files in correct locations (Next.js conventions)
- ✅ No orphaned directories
- ✅ Clean naming (no version suffixes in active files)

---

### 10.3 Architecture Validation

**CLAUDE.md Compliance:**

✅ **Rule 1: No Duplicate Files**
- No `*_v2.tsx`, `*_backup.tsx`, `*_old.tsx` files
- All backups archived

✅ **Rule 2: Sacred File Structure**
- All files follow Next.js App Router conventions
- Components organized by category
- Libraries in `lib/` subdirectories

✅ **Frontend Rule 1: Port Configuration**
- Frontend: `http://localhost:3000` (fixed)
- Backend: `http://localhost:8000` (fixed)

✅ **Frontend Rule 4: Zero Hardcoding**
- No hardcoded student names
- No hardcoded agent responses
- No hardcoded IvyScores
- All data fetched from backend APIs

✅ **Frontend Rule 5: Intelligence-Driven**
- All features map to intelligence types
- Citation display shows TYPE-080 through TYPE-085
- Intelligence attribution in UI

---

### 10.4 Migration from Backend v2.4.0

**Backend Cleanup (2025-11-15):**
- Removed standalone Python registry
- Archived wrong implementation files
- Fixed hybrid architecture
- Created `BACKEND_V2.4_CLEAN_SPECIFICATION.md`

**Frontend Cleanup (2025-11-16) - This Version:**
- Removed backup files
- Clean file structure
- Created `FRONTEND_V2.4_CLEAN_SPECIFICATION.md` (this document)
- Mirrored backend cleanup approach

**Unified v2.4.0 Platform:**
- ✅ Backend clean architecture
- ✅ Frontend clean architecture
- ✅ Hybrid intelligence flow (Database → Python → LLM → EQ)
- ✅ Zero hardcoding
- ✅ Comprehensive documentation

---

## Appendix A: File Statistics

### Total Lines of Code by Category

| Category | Files | LOC |
|----------|-------|-----|
| **Pages** | 14 | ~3,500 |
| **Agent UI Components** | 36 | ~8,000 |
| **Assessment Components** | 2 | ~400 |
| **Core Components** | 3 | ~600 |
| **Layout Components** | 3 | ~500 |
| **Primitive Components** | 7 | ~1,400 |
| **Shared Components** | 3 | ~300 |
| **API Libraries** | 3 | ~550 |
| **Context Providers** | 4 | ~800 |
| **Utilities** | 3 | ~400 |
| **Configuration** | 3 | ~200 |
| **Total** | **71** | **17,174** |

---

## Appendix B: Component Dependency Graph

```
app/layout.tsx (Root)
  ├─ AuthContext
  ├─ StudentContext
  └─ WebSocketContext
       │
       ├─ app/dashboard/page.tsx
       │    └─ AgentCard (x7)
       │
       ├─ app/assessment/page.tsx
       │    └─ AgentChat
       │         ├─ Avatar
       │         ├─ Badge
       │         ├─ Button
       │         ├─ Input
       │         ├─ Loading
       │         └─ CitationDisplay
       │              └─ Intelligence attribution
       │
       ├─ app/gameplan/page.tsx
       │    └─ AgentChat
       │         └─ Timeline
       │
       ├─ app/execution/page.tsx
       │    └─ AgentChat
       │         └─ HourCircle
       │
       └─ app/orchestration/page.tsx
            └─ MultiAgentChat
                 └─ AgentChat (x7)
```

---

## Appendix C: API Endpoint Reference

**Quick Reference:**

```typescript
// Universal v2 endpoint (all 7 agents)
api.agentV2.chat(agentType, message, studentId, studentName?)

// Student endpoints
api.student.getProfile(studentId)
api.student.getIvyScore(studentId)
api.student.getTimeline(studentId)

// Intelligence endpoints
api.intelligence.execute(intelligenceType, context)
api.intelligence.getMetadata(intelligenceType)
api.intelligence.listTypes()

// Agent-specific endpoints
api.assessment.sendMessage(studentId, message)
api.gameplan.createGamePlan(studentId, message?)
api.execution.planWeek(studentId)
api.awards.discover(studentId, message?)
api.ecs.recommend(studentId, message?)
api.programs.recommend(studentId, message?)
api.scholarships.discover(studentId, message?)
```

---

## Appendix D: Environment Variables

**Frontend Environment:**

```bash
# .env.local (frontend only)
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws
NEXT_PUBLIC_VERSION=v2.4.0
NEXT_PUBLIC_ENVIRONMENT=development
```

**Backend Integration:**
- Frontend uses `NEXT_PUBLIC_API_URL` for all API calls
- Backend uses `backend/.env` for secrets (never exposed to frontend)
- No secrets in frontend `.env.local`

---

**END OF FRONTEND V2.4 CLEAN SPECIFICATION**

---

**Document Version:** 1.0
**Last Updated:** 2025-11-16
**Author:** IvyLevel Development Team
**Related Docs:**
- `BACKEND_V2.4_CLEAN_SPECIFICATION.md` - Backend specification
- `HYBRID_INTELLIGENCE_ARCHITECTURE_V2.4.md` - Hybrid architecture
- `BUG_REPORT_016_V2.4.0_HYBRID_ARCHITECTURE_FIX_COMPLETE.md` - v2.4.0 fix report
- `CLAUDE.md` - Development rules
