# FRONTEND ARCHITECTURE V2.4

**Version:** v2.4.0
**Date:** 2025-11-16
**Status:** ✅ Production Ready
**Platform:** Next.js 14 + React 18 + TypeScript

---

## Executive Summary

This document provides a comprehensive architectural overview of the IvyLevel frontend v2.4.0, detailing the component hierarchy, data flow patterns, integration with the hybrid backend architecture, and evolution from v1.0 to v2.4.0.

**Key Architectural Decisions:**
1. **Next.js App Router** - Server and client components for optimal performance
2. **Zero Hardcoding** - All data fetched dynamically from backend
3. **Context-Based State** - Auth, Student, WebSocket contexts
4. **Centralized API Client** - Single source for all backend communication
5. **Hybrid Backend Integration** - Full integration with Database + Python + LLM + EQ backend

**Quick Stats:**
- **71 source files** across **31 directories**
- **17,174 total lines of code**
- **14 routes** (pages) with 7 agent-specific pages
- **50 React components** organized by layer
- **3 context providers** for state management
- **418 lines** of type-safe API endpoint definitions

---

## Table of Contents

1. [Architecture Overview](#1-architecture-overview)
2. [Component Hierarchy](#2-component-hierarchy)
3. [Data Flow Patterns](#3-data-flow-patterns)
4. [Backend Integration](#4-backend-integration)
5. [State Management](#5-state-management)
6. [Routing Architecture](#6-routing-architecture)
7. [Design System](#7-design-system)
8. [Performance Optimizations](#8-performance-optimizations)
9. [Version Evolution](#9-version-evolution)
10. [Best Practices](#10-best-practices)

---

## 1. Architecture Overview

### 1.1 High-Level Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────────┐
│                         FRONTEND v2.4.0                              │
│                   (Next.js 14 App Router + React 18)                 │
└──────────────────────────────────────────────────────────────────────┘
                                   │
         ┌─────────────────────────┼─────────────────────────┐
         │                         │                         │
    ┌────▼─────┐            ┌──────▼──────┐          ┌──────▼──────┐
    │  Pages   │            │ Components  │          │  Libraries  │
    │ (14 pgs) │            │ (50 comps)  │          │  (11 mods)  │
    └────┬─────┘            └──────┬──────┘          └──────┬──────┘
         │                         │                         │
         │  ┌──────────────────────┼─────────────────────────┘
         │  │                      │
    ┌────▼──▼──────┐        ┌──────▼──────┐
    │ State Mgmt   │        │  API Client │
    │ (Contexts)   │        │ (Trace+Auth)│
    └────┬─────────┘        └──────┬──────┘
         │                         │
         └────────────┬────────────┘
                      │
              ┌───────▼────────┐
              │  HTTP/WebSocket│
              │   (Port 8000)  │
              └───────┬────────┘
                      │
┌─────────────────────▼──────────────────────────────────────────────┐
│                         BACKEND v2.4.0                             │
│              (Hybrid: Database + Python + LLM + EQ)                │
└────────────────────────────────────────────────────────────────────┘
```

---

### 1.2 Layered Architecture

**Layer 1: Pages (App Router)**
- 14 Next.js pages using App Router
- Server and client components
- Route-based code splitting
- Dynamic imports for optimization

**Layer 2: Agent UI Components**
- 36 agent-specific components
- Chat interfaces
- Visualizations (IvyScore, Timeline, Gaps)
- Intelligence attribution

**Layer 3: Core Components**
- Reusable UI components
- Avatar, Badge, Loading states
- Intelligence viewers

**Layer 4: Primitive Components**
- Design system base (7 primitives)
- Button, Input, Card, Avatar, Badge, Loading
- Consistent styling

**Layer 5: Libraries & Utilities**
- API client (trace support)
- Context providers (Auth, Student, WebSocket)
- Orchestration hooks
- Type-safe endpoints

---

### 1.3 Technology Stack

| Category | Technology | Version | Purpose |
|----------|-----------|---------|---------|
| **Framework** | Next.js | 14.x | App Router, SSR, routing |
| **UI Library** | React | 18.x | Component architecture |
| **Language** | TypeScript | 5.x | Type safety |
| **Styling** | Tailwind CSS | 3.x | Utility-first CSS |
| **State** | Context API | (React) | Global state management |
| **API Client** | Fetch API | (Native) | HTTP requests |
| **WebSocket** | Native WS | (Browser) | Real-time updates |
| **Forms** | React Hook Form | (Optional) | Form management |
| **Testing** | Jest + RTL | (Optional) | Component testing |

---

## 2. Component Hierarchy

### 2.1 Complete Component Tree

```
app/layout.tsx (Root Layout)
│
├─ Providers (Nested)
│  ├─ <AuthContext.Provider>
│  │  └─ login(), logout(), user, isAuthenticated
│  │
│  ├─ <StudentContext.Provider>
│  │  └─ student, refreshStudent(), updateStudent()
│  │
│  └─ <WebSocketContext.Provider>
│     └─ subscribe(), send(), isConnected
│
├─ Frame (Layout)
│  ├─ UnifiedHeader
│  │  ├─ Logo
│  │  ├─ Navigation
│  │  └─ LogoutButton
│  │
│  ├─ {children} ← Page content
│  │
│  └─ Footer
│     └─ VersionDisplay (v2.4.0)
│
└─ Pages (14 routes)
   │
   ├─ / (Landing)
   ├─ /dashboard
   │  └─ AgentCard (x7)
   │
   ├─ /assessment
   │  └─ AgentChat
   │     ├─ Avatar (agent)
   │     ├─ Badge (agent type)
   │     ├─ Message bubbles
   │     │  ├─ User messages
   │     │  └─ Agent messages
   │     │     └─ CitationDisplay
   │     │        ├─ Intelligence type badge
   │     │        ├─ Fidelity score (90%)
   │     │        └─ Source sessions (W001, W004, ...)
   │     ├─ Loading (typing indicator)
   │     └─ Input + Button (send)
   │
   ├─ /gameplan
   │  └─ AgentChat
   │     └─ Timeline
   │
   ├─ /execution
   │  └─ AgentChat
   │     └─ HourCircle (168-hour viz)
   │
   ├─ /awards
   │  └─ AgentChat
   │
   ├─ /extracurriculars
   │  └─ AgentChat
   │
   ├─ /programs
   │  └─ AgentChat
   │
   ├─ /scholarships
   │  └─ AgentChat
   │
   ├─ /orchestration
   │  └─ MultiAgentChat
   │     └─ AgentChat (x7) in tabs
   │
   ├─ /specialists
   │  └─ Specialist modes
   │
   └─ /auth
      ├─ /login
      └─ /register
```

---

### 2.2 Component Layer Breakdown

#### Layer 1: Pages (App Router)

**Characteristics:**
- File-based routing (`app/*/page.tsx`)
- Server components by default
- Client components marked with `'use client'`
- Support for `layout.tsx`, `loading.tsx`, `error.tsx`

**Example Structure:**
```typescript
// app/assessment/page.tsx
'use client';

export default function AssessmentPage() {
  const { student } = useStudent();
  const [messages, setMessages] = useState<ChatMessage[]>([]);

  // Fetch welcome message on mount (zero hardcoding)
  useEffect(() => {
    fetchWelcomeMessage();
  }, []);

  return (
    <AgentChat
      agentType="assessment"
      agentName="Assessment Agent"
      messages={messages}
      onSendMessage={handleSendMessage}
    />
  );
}
```

---

#### Layer 2: Agent UI Components

**36 Agent-Specific Components:**

**Chat Components:**
1. `AgentChat.tsx` - Main chat interface (241 lines)
2. `MultiAgentChat.tsx` - Multi-agent UI
3. `ChatMessage.tsx` - Individual message
4. `TypingIndicator.tsx` - Typing animation

**Visualization Components:**
5. `IvyScoreChart.tsx` - IvyScore display (0-100)
6. `GapAnalysisCard.tsx` - Gap matrix
7. `Timeline.tsx` - Student timeline
8. `ProgressTracker.tsx` - Assessment progress
9. `HourCircle.tsx` - 168-hour week visualization

**Intelligence Components:**
10. `CitationDisplay.tsx` - EQ enhancement citations (130 lines)
11. `IntelligenceViewer.tsx` - Intelligence metadata
12. `DebugTraceViewer.tsx` - Debug traces (10 categories)

**Plus 24 more specialized agent UI components**

---

#### Layer 3: Core Components

**Shared Components (Not Agent-Specific):**

1. **`AgentAvatar.tsx`**
   - Display agent avatars
   - Status indicators (online, busy, offline)
   - Sizes: sm (32px), md (48px), lg (64px)

2. **`IntelligenceAttribution.tsx`**
   - "Powered by TYPE-080" badges
   - Hover tooltips with metadata
   - Fidelity score display

3. **`HourCircle.tsx`**
   - 24-hour circle visualization
   - 168-hour week breakdown
   - Color-coded activities

---

#### Layer 4: Primitive Components (Design System)

**7 Base Components:**

1. **`Avatar.tsx`**
   ```typescript
   <Avatar
     initials="AA"
     size="md"
     status="online"
     src="https://example.com/avatar.jpg"
   />
   ```

2. **`Badge.tsx`**
   ```typescript
   <Badge
     agentType="assessment"
     size="sm"
     variant="solid"
   >
     ASSESSMENT
   </Badge>
   ```

3. **`Button.tsx`**
   ```typescript
   <Button
     variant="primary"
     loading={isLoading}
     disabled={disabled}
     onClick={handleClick}
   >
     Send Message
   </Button>
   ```

4. **`Card.tsx`**
   ```typescript
   <Card>
     <Card.Header>Title</Card.Header>
     <Card.Body>Content</Card.Body>
     <Card.Footer>Actions</Card.Footer>
   </Card>
   ```

5. **`Input.tsx`**
   ```typescript
   <Input
     value={input}
     onChange={handleChange}
     placeholder="Type here..."
     error={errorMessage}
   />
   ```

6. **`Loading.tsx`**
   ```typescript
   <Loading variant="spinner" size="md" />
   <Loading variant="dots" size="sm" />
   <Loading variant="skeleton" />
   ```

7. **`index.ts`**
   - Exports all primitives for centralized import

---

#### Layer 5: Libraries & Utilities

**API Client (`lib/api/`):**
- `client.ts` - Centralized API client (130 lines)
- `endpoints.ts` - Type-safe endpoints (418 lines)
- Automatic trace logging
- Auth token injection
- Error handling

**Contexts (`lib/context/`, `lib/auth/`):**
- `AuthContext.tsx` - Authentication
- `StudentContext.tsx` - Student profile
- `WebSocketContext.tsx` - Real-time updates

**Utilities:**
- `lib/trace/` - Client-side tracing
- `lib/orchestration/` - Multi-agent hooks
- `lib/utils/` - Route mapping

---

## 3. Data Flow Patterns

### 3.1 Message Flow (User → Agent → Backend → Response)

```
┌──────────────────────────────────────────────────────────────────┐
│ 1. User Action                                                   │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│   User types: "I am in 10th grade"                              │
│   ↓                                                              │
│   Input component (controlled)                                  │
│   ↓                                                              │
│   User presses Enter or clicks Send                             │
│   ↓                                                              │
│   handleSend() triggered                                        │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│ 2. Component State Update                                        │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│   setInput('') // Clear input                                   │
│   setIsSending(true) // Show loading                            │
│   ↓                                                              │
│   onSendMessage(message) // Call parent handler                 │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│ 3. API Call                                                      │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│   api.agentV2.chat(                                             │
│     agentType: 'assessment',                                    │
│     message: 'I am in 10th grade',                              │
│     studentId: 'new-huda',                                      │
│     studentName: 'Huda'                                         │
│   )                                                             │
│   ↓                                                              │
│   apiClient.post('/api/agents/v2/chat', body)                  │
│   ↓                                                              │
│   trace.start('API:POST /api/agents/v2/chat')                  │
│   ↓                                                              │
│   fetch('http://localhost:8000/api/agents/v2/chat', {          │
│     method: 'POST',                                             │
│     headers: {                                                  │
│       'Content-Type': 'application/json',                       │
│       'Authorization': 'Bearer <token>'                         │
│     },                                                          │
│     body: JSON.stringify({                                      │
│       agent_type: 'assessment',                                 │
│       student_id: 'new-huda',                                   │
│       message: 'I am in 10th grade',                            │
│       student_name: 'Huda'                                      │
│     })                                                          │
│   })                                                            │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│ 4. Backend Processing                                            │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│   Backend (FastAPI)                                             │
│   ↓                                                              │
│   POST /api/agents/v2/chat                                      │
│   ↓                                                              │
│   AssessmentAgentV2                                             │
│   ↓                                                              │
│   1. Load conversation state (DB)                               │
│   2. Load intelligence registry (TYPE-080 metadata from DB)     │
│   3. Execute TYPE-080 with database metadata                    │
│   4. LLM augmentation (Claude API)                              │
│   5. EQ enhancement (AssessmentAgentAdapter)                    │
│   6. Extract facts (FactStore)                                  │
│   7. Save state (DB)                                            │
│   ↓                                                              │
│   Return response:                                              │
│   {                                                             │
│     response: "Great! Let's explore...",                        │
│     citations: {                                                │
│       intelligence_type: 'TYPE-080',                            │
│       intelligence_name: 'Diagnostic Profile Assessment',       │
│       fidelity_score: 0.90,                                     │
│       source_sessions: ['W001', 'W004', 'W008'],                │
│       framework: '4-Quadrant Diagnostic Framework'              │
│     },                                                          │
│     phase: 1,                                                   │
│     facts_collected: 1                                          │
│   }                                                             │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│ 5. Response Handling                                             │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│   API client receives response                                  │
│   ↓                                                              │
│   trace.success(traceId, { status: 200 })                      │
│   ↓                                                              │
│   Return typed response to component                            │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│ 6. UI Update                                                     │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│   Component receives response                                   │
│   ↓                                                              │
│   Add user message to messages array:                           │
│   setMessages([...messages, {                                   │
│     id: generateId(),                                           │
│     role: 'user',                                               │
│     content: 'I am in 10th grade',                              │
│     timestamp: new Date()                                       │
│   }])                                                           │
│   ↓                                                              │
│   Add agent message to messages array:                          │
│   setMessages([...messages, {                                   │
│     id: generateId(),                                           │
│     role: 'agent',                                              │
│     content: response.response,                                 │
│     timestamp: new Date(),                                      │
│     citations: response.citations                               │
│   }])                                                           │
│   ↓                                                              │
│   setIsSending(false) // Hide loading                           │
│   ↓                                                              │
│   Auto-scroll to bottom (messagesEndRef.scrollIntoView())      │
│   ↓                                                              │
│   Render CitationDisplay (shows TYPE-080, fidelity 90%, etc.)  │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

### 3.2 State Flow (Context Updates)

```
┌──────────────────────────────────────────────────────────────────┐
│                      Context Providers                           │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│   AuthContext                                                   │
│   ├─ isAuthenticated: boolean                                  │
│   ├─ user: User | null                                         │
│   └─ Methods: login(), logout(), register()                    │
│                                                                  │
│   StudentContext                                                │
│   ├─ student: Student | null                                   │
│   ├─ loading: boolean                                          │
│   └─ Methods: refreshStudent(), updateStudent()                │
│                                                                  │
│   WebSocketContext                                              │
│   ├─ isConnected: boolean                                      │
│   └─ Methods: subscribe(), unsubscribe(), send()               │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│                    Component Consumption                         │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│   Any component can access contexts:                            │
│                                                                  │
│   const { user, isAuthenticated } = useAuth();                 │
│   const { student, updateStudent } = useStudent();             │
│   const { subscribe, send } = useWebSocket();                  │
│                                                                  │
│   Example: Update student profile                              │
│   ↓                                                              │
│   await updateStudent({ grade: 11 })                           │
│   ↓                                                              │
│   StudentContext updates internal state                         │
│   ↓                                                              │
│   All components using useStudent() re-render                   │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

### 3.3 WebSocket Flow (Real-Time Updates)

```
┌──────────────────────────────────────────────────────────────────┐
│ 1. WebSocket Connection                                          │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│   WebSocketContext initializes                                  │
│   ↓                                                              │
│   Connect to ws://localhost:8000/ws                             │
│   ↓                                                              │
│   Send authentication token                                     │
│   ↓                                                              │
│   Connection established (isConnected = true)                   │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│ 2. Event Subscription                                            │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│   Component subscribes to events:                               │
│                                                                  │
│   useEffect(() => {                                             │
│     subscribe('agent:message', handleAgentMessage);            │
│     subscribe('ivyscore:update', handleIvyScoreUpdate);        │
│     subscribe('assessment:phase_change', handlePhaseChange);   │
│                                                                  │
│     return () => {                                              │
│       unsubscribe('agent:message');                            │
│       unsubscribe('ivyscore:update');                          │
│       unsubscribe('assessment:phase_change');                  │
│     };                                                          │
│   }, []);                                                       │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│ 3. Real-Time Event                                               │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│   Backend sends WebSocket message:                              │
│   {                                                             │
│     event: 'ivyscore:update',                                  │
│     data: {                                                     │
│       student_id: 'new-huda',                                  │
│       ivyscore: 72,                                            │
│       categories: {                                            │
│         academic: 80,                                          │
│         extracurriculars: 65,                                  │
│         awards: 70,                                            │
│         potential: 75                                          │
│       }                                                         │
│     }                                                           │
│   }                                                             │
│   ↓                                                              │
│   WebSocketContext receives message                             │
│   ↓                                                              │
│   Calls subscribed handlers: handleIvyScoreUpdate(data)        │
│   ↓                                                              │
│   Component updates state                                       │
│   ↓                                                              │
│   UI re-renders with new IvyScore                              │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## 4. Backend Integration

### 4.1 Hybrid Architecture Integration

**Frontend ↔ Backend v2.4.0 Hybrid Flow:**

```
┌──────────────────────────────────────────────────────────────────┐
│                    FRONTEND (Next.js + React)                    │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  User Interaction                                               │
│  ↓                                                               │
│  AgentChat Component                                            │
│  ↓                                                               │
│  api.agentV2.chat('assessment', message, studentId)            │
│  ↓                                                               │
│  apiClient.post('/api/agents/v2/chat', {...})                  │
│  ↓                                                               │
│  HTTP POST → http://localhost:8000/api/agents/v2/chat           │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│                    BACKEND (FastAPI + Hybrid)                    │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  1. API Route (api/routes/agents.py)                            │
│     ↓                                                            │
│     POST /api/agents/v2/chat                                    │
│     ↓                                                            │
│     Route to AssessmentAgentV2                                  │
│                                                                  │
│  2. Agent Initialization (agents/assessment_agent_v2.py)        │
│     ↓                                                            │
│     Load dependencies (fact_store, intelligence_registry)       │
│                                                                  │
│  3. Database Layer (primitives.IntelligenceRegistry)            │
│     ↓                                                            │
│     Query: SELECT * FROM intelligence_type_registry             │
│            WHERE type_id = 'TYPE-080'                           │
│     ↓                                                            │
│     Return IntelligenceType with metadata:                      │
│       - fidelity_score: 0.90                                    │
│       - source_data: ['W001', 'W004', 'W008', ...]              │
│       - components.framework: '4-Quadrant Framework'            │
│       - components.tactics: [...]                               │
│       - components.techniques: [...]                            │
│                                                                  │
│  4. Python Logic (intelligence/types/type_080_*.py)             │
│     ↓                                                            │
│     TYPE080_FourPhaseAssessmentFlow(intelligence_data)          │
│     ↓                                                            │
│     Execute with database metadata                              │
│     ↓                                                            │
│     Generate adaptive question                                  │
│                                                                  │
│  5. LLM Augmentation (utils.claude_client)                      │
│     ↓                                                            │
│     ClaudeClient.chat(system_prompt, messages)                  │
│     ↓                                                            │
│     Make question natural language                              │
│                                                                  │
│  6. EQ Enhancement (services.eq.assessment_adapter)             │
│     ↓                                                            │
│     AssessmentAgentAdapter.enhance_coaching_quality()           │
│     ↓                                                            │
│     Add empathy, warmth, personalization                        │
│                                                                  │
│  7. Response with Citations                                     │
│     ↓                                                            │
│     {                                                           │
│       response: "Natural language question...",                 │
│       citations: {                                              │
│         intelligence_type: 'TYPE-080',                          │
│         intelligence_name: 'Diagnostic Profile Assessment',     │
│         fidelity_score: 0.90,                                   │
│         source_sessions: ['W001', 'W004', 'W008'],              │
│         framework: '4-Quadrant Diagnostic Framework'            │
│       },                                                        │
│       phase: 1,                                                 │
│       facts_collected: 1                                        │
│     }                                                           │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│                    FRONTEND (Citation Display)                   │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  CitationDisplay Component                                      │
│  ↓                                                               │
│  Renders:                                                       │
│    [TYPE-080] Diagnostic Profile Assessment                    │
│    Fidelity: ⭐⭐⭐⭐⭐ 90%                                      │
│    Sources: W001, W004, W008                                   │
│    Framework: 4-Quadrant Diagnostic Framework                  │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

**Key Integration Points:**
1. **Zero Hardcoding** - All data from backend (no hardcoded messages, names, scores)
2. **Citation Display** - Shows intelligence type provenance (v2.3.0+)
3. **Real-Time Updates** - WebSocket for live agent messages
4. **Type Safety** - TypeScript interfaces match backend Pydantic models

---

### 4.2 API Endpoint Mapping

**Frontend → Backend Endpoint Mapping:**

| Frontend Function | HTTP Method | Backend Endpoint | Purpose |
|------------------|-------------|------------------|---------|
| `api.agentV2.chat()` | POST | `/api/agents/v2/chat` | Universal agent chat |
| `api.student.getProfile()` | GET | `/api/students/{id}` | Get student profile |
| `api.student.getIvyScore()` | GET | `/api/students/{id}/ivyscore` | Get IvyScore |
| `api.intelligence.execute()` | POST | `/api/intelligence/execute` | Execute intelligence type |
| `api.intelligence.getMetadata()` | GET | `/api/intelligence/{type}/metadata` | Get TYPE-XXX metadata |
| `api.assessment.sendMessage()` | POST | `/api/assessment/message` | Assessment agent (legacy) |
| `api.gameplan.createGamePlan()` | POST | `/api/gameplan/create` | Create strategic plan |
| `api.execution.planWeek()` | POST | `/api/execution/plan-week` | 168-hour schedule |

---

## 5. State Management

### 5.1 Context-Based State Architecture

**Three-Layer Context Hierarchy:**

```
┌──────────────────────────────────────────────────────────────────┐
│                        app/layout.tsx                            │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  <AuthContext.Provider>                                         │
│    │                                                             │
│    ├─ State:                                                    │
│    │  ├─ isAuthenticated: boolean                              │
│    │  └─ user: User | null                                     │
│    │                                                             │
│    ├─ Methods:                                                  │
│    │  ├─ login(email, password) → JWT token → localStorage     │
│    │  ├─ logout() → clear localStorage → redirect              │
│    │  └─ register(data) → create account → auto-login          │
│    │                                                             │
│    └─ <StudentContext.Provider>                                │
│         │                                                        │
│         ├─ State:                                               │
│         │  ├─ student: Student | null                          │
│         │  ├─ loading: boolean                                 │
│         │  └─ error: string | null                             │
│         │                                                        │
│         ├─ Methods:                                             │
│         │  ├─ refreshStudent() → fetch latest profile          │
│         │  └─ updateStudent(data) → PATCH /students/{id}       │
│         │                                                        │
│         └─ <WebSocketContext.Provider>                         │
│              │                                                   │
│              ├─ State:                                          │
│              │  └─ isConnected: boolean                        │
│              │                                                   │
│              ├─ Methods:                                        │
│              │  ├─ subscribe(event, callback)                  │
│              │  ├─ unsubscribe(event)                          │
│              │  └─ send(event, data)                           │
│              │                                                   │
│              └─ {children} ← All pages and components          │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

### 5.2 Local Component State

**Component-Level State (useState, useReducer):**

```typescript
// Example: AgentChat component local state
const [messages, setMessages] = useState<ChatMessage[]>([]);
const [input, setInput] = useState<string>('');
const [isSending, setIsSending] = useState<boolean>(false);
const [isTyping, setIsTyping] = useState<boolean>(false);

// Local state is NOT shared across components
// Use context for shared state
```

**When to Use Local State:**
- ✅ Form inputs (text, checkboxes, etc.)
- ✅ UI state (modals, dropdowns, tabs)
- ✅ Loading/sending states
- ✅ Temporary data (not persisted)

**When to Use Context:**
- ✅ User authentication
- ✅ Student profile
- ✅ Global UI state (theme, language)
- ✅ WebSocket connections

---

### 5.3 State Persistence

**LocalStorage Usage:**

```typescript
// Auth tokens (AuthContext)
localStorage.setItem('ivylevel_access_token', token);
localStorage.setItem('ivylevel_refresh_token', refreshToken);
localStorage.getItem('ivylevel_access_token');

// User data (AuthContext)
localStorage.setItem('ivylevel_user', JSON.stringify(user));
JSON.parse(localStorage.getItem('ivylevel_user') || 'null');

// Clear on logout
localStorage.removeItem('ivylevel_access_token');
localStorage.removeItem('ivylevel_refresh_token');
localStorage.removeItem('ivylevel_user');
```

**SessionStorage Usage:**
- Not currently used (could be used for temporary data)

**Database Persistence:**
- All student data, conversation history, facts stored in backend PostgreSQL
- Frontend only caches in contexts (re-fetched on page reload)

---

## 6. Routing Architecture

### 6.1 Next.js App Router Structure

**File-Based Routing:**

```
app/
├─ page.tsx                        → /
├─ layout.tsx                      → Root layout (all pages)
├─ dashboard/
│  └─ page.tsx                     → /dashboard
├─ assessment/
│  └─ page.tsx                     → /assessment
├─ gameplan/
│  └─ page.tsx                     → /gameplan
├─ execution/
│  └─ page.tsx                     → /execution
├─ awards/
│  └─ page.tsx                     → /awards
├─ extracurriculars/
│  └─ page.tsx                     → /extracurriculars
├─ programs/
│  └─ page.tsx                     → /programs
├─ scholarships/
│  └─ page.tsx                     → /scholarships
├─ orchestration/
│  └─ page.tsx                     → /orchestration
├─ specialists/
│  └─ page.tsx                     → /specialists
└─ auth/
   ├─ login/
   │  └─ page.tsx                  → /auth/login
   └─ register/
      └─ page.tsx                  → /auth/register
```

---

### 6.2 Protected Routes

**Authentication Guards:**

```typescript
// Example: Dashboard page
'use client';

export default function DashboardPage() {
  const { isAuthenticated, user } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/auth/login');
    }
  }, [isAuthenticated]);

  if (!isAuthenticated) {
    return <Loading />;
  }

  return <Dashboard user={user} />;
}
```

**Protected Routes:**
- `/dashboard` - Requires auth
- `/assessment` - Requires auth
- `/gameplan` - Requires auth
- All agent pages - Require auth

**Public Routes:**
- `/` - Landing page
- `/auth/login` - Login
- `/auth/register` - Register

---

### 6.3 Navigation Patterns

**Programmatic Navigation:**

```typescript
import { useRouter } from 'next/navigation';

const router = useRouter();

// Navigate to agent page
router.push('/assessment');

// Navigate with query params
router.push('/gameplan?student_id=new-huda');

// Replace (no history entry)
router.replace('/dashboard');

// Go back
router.back();
```

**Link Component:**

```typescript
import Link from 'next/link';

<Link href="/assessment">
  Start Assessment
</Link>
```

---

## 7. Design System

### 7.1 Color Palette

**Brand Colors:**
```css
--ivy-green: #006633;
--ivy-green-100: #E6F2ED;
--ivy-green-200: #CCE5DB;
--ivy-green-300: #99CCBB;
```

**Neutral Colors:**
```css
--gray-50: #F9FAFB;
--gray-100: #F3F4F6;
--gray-200: #E5E7EB;
--gray-300: #D1D5DB;
--gray-500: #6B7280;
--gray-900: #111827;
```

**Agent Type Colors:**
```css
--assessment: #10B981 (Green)
--gameplan: #3B82F6 (Blue)
--execution: #8B5CF6 (Purple)
--awards: #F59E0B (Amber)
--extracurriculars: #EC4899 (Pink)
--programs: #06B6D4 (Cyan)
--scholarships: #EF4444 (Red)
```

---

### 7.2 Typography

**Font Family:**
```css
font-family: 'Inter', system-ui, -apple-system, sans-serif;
```

**Font Sizes:**
```css
text-xs: 0.75rem (12px)
text-sm: 0.875rem (14px)
text-base: 1rem (16px)
text-lg: 1.125rem (18px)
text-xl: 1.25rem (20px)
text-2xl: 1.5rem (24px)
text-3xl: 1.875rem (30px)
```

---

### 7.3 Spacing System

**Tailwind Spacing Scale:**
```css
0: 0px
1: 0.25rem (4px)
2: 0.5rem (8px)
3: 0.75rem (12px)
4: 1rem (16px)
6: 1.5rem (24px)
8: 2rem (32px)
12: 3rem (48px)
```

---

## 8. Performance Optimizations

### 8.1 Code Splitting

**Next.js Automatic Splitting:**
- Each page is a separate bundle
- Components imported dynamically
- Shared code extracted to common chunks

**Manual Dynamic Imports:**
```typescript
import dynamic from 'next/dynamic';

const HeavyComponent = dynamic(() => import('./HeavyComponent'), {
  loading: () => <Loading />,
  ssr: false, // Client-side only
});
```

---

### 8.2 Lazy Loading

**Images:**
```typescript
import Image from 'next/image';

<Image
  src="/avatar.jpg"
  alt="Avatar"
  width={48}
  height={48}
  loading="lazy"
/>
```

**Components:**
```typescript
// Load only when visible
const LazyChart = dynamic(() => import('./IvyScoreChart'), {
  loading: () => <Skeleton />,
});
```

---

### 8.3 Caching Strategies

**API Client Cache:**
- Browser HTTP cache (Cache-Control headers)
- Optional client-side cache (15-minute TTL)

**Context Caching:**
- StudentContext caches profile in memory
- Re-fetch only on explicit refresh

**Next.js Caching:**
- Static pages cached at build time
- Dynamic pages use server-side cache

---

## 9. Version Evolution

### v1.0 → v1.2 (Initial Assessment Agent)
**Focus:** Single assessment agent implementation

**Changes:**
- Created `app/assessment/page.tsx`
- Built `AgentChat` component
- Implemented 4-phase flow UI
- Progress tracker

**Metrics:**
- 1 agent page
- ~20 components
- ~5,000 LOC

---

### v1.2 → v1.5 (Multi-Agent Platform)
**Focus:** Expand to 7 agents

**Changes:**
- Added 6 agent pages (gameplan, execution, awards, ecs, programs, scholarships)
- Universal v2 API endpoint
- Dashboard with agent cards
- Agent-specific visualizations

**Metrics:**
- 7 agent pages
- ~35 components
- ~10,000 LOC

---

### v1.5 → v2.1.2 (UX Enhancements)
**Focus:** Improve coaching quality visibility

**Changes:**
- **CitationDisplay** component (EQ enhancement)
- **DebugTraceViewer** (10 trace categories)
- Question loop prevention (UX fix)
- Intelligence attribution badges

**Metrics:**
- 7 agent pages
- ~45 components
- ~15,000 LOC

---

### v2.1.2 → v2.4.0 (Hybrid Architecture + Cleanup)
**Focus:** Integrate with hybrid backend, clean architecture

**Changes:**
- **Hybrid Backend Integration:**
  - Citations now show database metadata
  - Fidelity scores (90% for TYPE-080)
  - Source session provenance (W001-W093)
  - Framework references
- **Frontend Cleanup:**
  - Removed 4 backup files
  - Archived to `frontend-archive-20251116_000000/`
  - Clean file structure (71 files, 31 dirs)
  - Comprehensive documentation (this document)
- **Zero Hardcoding Compliance:**
  - All welcome messages from backend
  - All agent responses dynamic
  - No hardcoded student data

**Metrics:**
- 7 agent pages
- ~50 components
- ~17,174 LOC (final count after cleanup)

---

## 10. Best Practices

### 10.1 Component Design

**✅ Do:**
- Use TypeScript for all components
- Define prop interfaces
- Use `'use client'` for client components
- Keep components small (<300 lines)
- Extract reusable logic to hooks
- Use primitive components from design system

**❌ Don't:**
- Hardcode data (fetch from backend)
- Mix server and client components without `'use client'`
- Create duplicate components
- Use inline styles (use Tailwind)

---

### 10.2 State Management

**✅ Do:**
- Use contexts for global state
- Use local state for UI state
- Lift state to parent when sharing
- Use `useEffect` for data fetching
- Clean up subscriptions in `useEffect` return

**❌ Don't:**
- Prop drill (use context instead)
- Store API data in local state (use context)
- Forget to unsubscribe from WebSocket events

---

### 10.3 API Integration

**✅ Do:**
- Use `api.agentV2.chat()` for all agent calls
- Use typed endpoints from `lib/api/endpoints.ts`
- Handle errors with try/catch
- Show loading states
- Log all API calls with trace

**❌ Don't:**
- Make direct `fetch()` calls (use apiClient)
- Hardcode API URLs (use NEXT_PUBLIC_API_URL)
- Ignore error responses
- Skip loading states

---

### 10.4 Code Organization

**✅ Do:**
- Follow Next.js App Router conventions
- Group related components
- Use index files for exports
- Keep files under 500 lines
- Document complex logic

**❌ Don't:**
- Create duplicate files (`*_v2`, `*_backup`)
- Put components in wrong directories
- Use inconsistent naming
- Skip JSDoc comments

---

## Appendix A: Architecture Diagrams

### A.1 Complete System Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                           IVYLEVEL v2.4.0                            │
│                        Full Stack Architecture                        │
└──────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│                            FRONTEND                                  │
│                    (Next.js 14 + React 18)                           │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │ Layer 1: Pages (App Router) - 14 routes                    │    │
│  │ ├─ Landing (/), Dashboard (/dashboard)                     │    │
│  │ ├─ 7 Agent Pages (/assessment, /gameplan, ...)             │    │
│  │ ├─ Orchestration (/orchestration)                          │    │
│  │ └─ Auth (/auth/login, /auth/register)                      │    │
│  └────────────────────────────────────────────────────────────┘    │
│                               ↓                                      │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │ Layer 2: Components - 50 React components                  │    │
│  │ ├─ Agent UI (AgentChat, Citations, Traces)                 │    │
│  │ ├─ Visualizations (IvyScore, Timeline, Gaps)               │    │
│  │ └─ Primitives (Button, Input, Avatar, Badge, ...)          │    │
│  └────────────────────────────────────────────────────────────┘    │
│                               ↓                                      │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │ Layer 3: Libraries - 11 modules                            │    │
│  │ ├─ API Client (trace support, auth injection)              │    │
│  │ ├─ Contexts (Auth, Student, WebSocket)                     │    │
│  │ └─ Utilities (orchestration, routing)                      │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
                                 ↓ HTTP/WebSocket
┌──────────────────────────────────────────────────────────────────────┐
│                            BACKEND                                   │
│                   (FastAPI + Hybrid Architecture)                    │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │ API Layer (FastAPI routes)                                 │    │
│  │ ├─ POST /api/agents/v2/chat (universal endpoint)           │    │
│  │ ├─ GET /api/students/{id}, /api/intelligence/{type}        │    │
│  │ └─ WebSocket /ws (real-time updates)                       │    │
│  └────────────────────────────────────────────────────────────┘    │
│                               ↓                                      │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │ Agent Layer (7 agents)                                     │    │
│  │ └─ AssessmentAgentV2 (+ 6 other agents)                    │    │
│  └────────────────────────────────────────────────────────────┘    │
│                               ↓                                      │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │ Hybrid Intelligence Layer                                  │    │
│  │                                                             │    │
│  │ 1. Database (PostgreSQL)                                   │    │
│  │    └─ Intelligence metadata, fidelity, sources             │    │
│  │                                                             │    │
│  │ 2. Python Logic (intelligence/types/)                      │    │
│  │    └─ Executable intelligence classes                      │    │
│  │                                                             │    │
│  │ 3. LLM Augmentation (ClaudeClient)                         │    │
│  │    └─ Natural language generation                          │    │
│  │                                                             │    │
│  │ 4. EQ Enhancement (AssessmentAgentAdapter)                 │    │
│  │    └─ Coaching quality improvement                         │    │
│  └────────────────────────────────────────────────────────────┘    │
│                               ↓                                      │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │ Data Layer                                                 │    │
│  │ ├─ PostgreSQL (students, conversations, facts, intelligence)    │
│  │ └─ FactStore (student fact extraction and storage)         │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│                       EXTERNAL SERVICES                              │
├──────────────────────────────────────────────────────────────────────┤
│  ├─ Anthropic Claude API (LLM)                                      │
│  └─ PostgreSQL Database (Data persistence)                          │
└──────────────────────────────────────────────────────────────────────┘
```

---

**END OF FRONTEND ARCHITECTURE V2.4**

---

**Document Version:** 1.0
**Last Updated:** 2025-11-16
**Author:** IvyLevel Development Team
**Related Docs:**
- `FRONTEND_V2.4_CLEAN_SPECIFICATION.md` - File system and component details
- `BACKEND_V2.4_CLEAN_SPECIFICATION.md` - Backend specification
- `HYBRID_INTELLIGENCE_ARCHITECTURE_V2.4.md` - Hybrid architecture details
- `CLAUDE.md` - Development rules and best practices
