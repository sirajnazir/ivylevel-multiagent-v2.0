# FRONTEND ARCHITECTURE V3.1

**Version:** v3.1.0
**Date:** 2025-11-17
**Status:** ✅ Production Ready
**Platform:** Next.js 14 + React 18 + TypeScript

---

## Executive Summary

This document provides a comprehensive architectural overview of the IvyLevel frontend v3.1.0, detailing the component hierarchy, data flow patterns, integration with the hybrid backend architecture, and evolution from v1.0 → v2.4.0 → v3.0 → v3.1.

**Key Architectural Decisions:**
1. **Next.js App Router** - Server and client components for optimal performance
2. **Zero Hardcoding** - All data fetched dynamically from backend
3. **Context-Based State** - Auth, Student, WebSocket contexts
4. **Centralized API Client** - Single source for all backend communication
5. **Hybrid Backend Integration** - Full integration with Database + Python + LLM + EQ backend
6. **Context-Aware UI** (v3.1) - Conversation context visibility and statistics

**Quick Stats:**
- **71 source files** across **31 directories**
- **17,174 total lines of code**
- **14 routes** (pages) with 7 agent-specific pages
- **50 React components** organized by layer
- **3 context providers** for state management
- **418 lines** of type-safe API endpoint definitions

---

## Version Evolution Summary

### v1.0 → v1.6 (Assessment Agent Foundation)
- Single assessment agent
- Basic chat UI
- Hardcoded welcome messages

### v1.6 → v2.4.0 (Multi-Agent Platform)
- 7 agents (Assessment, GamePlan, Execution, Awards, ECs, Programs, Scholarships)
- Universal v2 API endpoint
- **Citation Display** component (intelligence attribution)
- Zero hardcoding compliance
- Hybrid backend integration

### v2.4.0 → v3.0.0 (Universal Memory)
- Conversation context persistence (BUG #020 fix)
- Question deduplication
- Episodic memory foundation
- **Conversation stats** in API responses
- 2 new API endpoints (history, stats)

### v3.0.0 → v3.1.0 (Context Utilization) ⭐ **CURRENT**
- **Context-aware responses** - Agent uses conversation history
- **Context usage statistics** displayed in UI
- **Context summary** for system prompts
- **Universal context preparation** via `prepare_claude_messages()`
- **100% context utilization** (was 0% in v3.0)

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
10. [Context-Aware Features (v3.1)](#10-context-aware-features-v31)
11. [Best Practices](#11-best-practices)

---

## 1. Architecture Overview

### 1.1 High-Level Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────────┐
│                         FRONTEND v3.1.0                              │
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
│                         BACKEND v3.1.0                             │
│     (Hybrid: Database + Python + LLM + EQ + ConversationMemory)    │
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
- **NEW v3.1:** Context usage indicators

**Layer 3: Core Components**
- Reusable UI components
- Avatar, Badge, Loading states
- Intelligence viewers
- **NEW v3.1:** Context statistics display

**Layer 4: Primitive Components**
- Design system base (7 primitives)
- Button, Input, Card, Avatar, Badge, Loading
- Consistent styling

**Layer 5: Libraries & Utilities**
- API client (trace support)
- Context providers (Auth, Student, WebSocket)
- Orchestration hooks
- Type-safe endpoints
- **NEW v3.1:** Context-aware API methods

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
│     └─ VersionDisplay (v3.1.0)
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
   │     │     ├─ CitationDisplay (v2.4+)
   │     │     │  ├─ Intelligence type badge
   │     │     │  ├─ Fidelity score (90%)
   │     │     │  └─ Source sessions (W001, W004, ...)
   │     │     └─ ContextUsageIndicator (v3.1)
   │     │        ├─ Context messages used
   │     │        └─ Context relevance score
   │     ├─ ContextStatsPanel (v3.1)
   │     │  ├─ Total messages
   │     │  ├─ Context window size
   │     │  └─ Last update timestamp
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

  // Zero hardcoding - fetch welcome message on mount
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

#### Layer 2: Agent UI Components (v3.1 Enhanced)

**36 Agent-Specific Components:**

**Chat Components:**
1. `AgentChat.tsx` - Main chat interface (241 lines) - **v3.1 enhanced with context stats**
2. `MultiAgentChat.tsx` - Multi-agent UI
3. `ChatMessage.tsx` - Individual message
4. `TypingIndicator.tsx` - Typing animation

**Visualization Components:**
5. `IvyScoreChart.tsx` - IvyScore display (0-100)
6. `GapAnalysisCard.tsx` - Gap matrix
7. `Timeline.tsx` - Student timeline
8. `ProgressTracker.tsx` - Assessment progress
9. `HourCircle.tsx` - 168-hour week visualization

**Intelligence Components (v2.4+):**
10. `CitationDisplay.tsx` - EQ enhancement citations (130 lines)
11. `IntelligenceViewer.tsx` - Intelligence metadata
12. `DebugTraceViewer.tsx` - Debug traces (10 categories)

**Context Components (v3.1 NEW):**
13. `ContextStatsPanel.tsx` - Conversation statistics display
14. `ContextUsageIndicator.tsx` - Context usage per response
15. `ConversationHistoryViewer.tsx` - Full conversation view

**Plus 21 more specialized agent UI components**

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

4. **`ContextBadge.tsx` (v3.1 NEW)**
   - Display context usage statistics
   - Color-coded by relevance
   - Tooltip with details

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

#### Layer 5: Libraries & Utilities (v3.1 Enhanced)

**API Client (`lib/api/`):**
- `client.ts` - Centralized API client (130 lines)
- `endpoints.ts` - Type-safe endpoints (418 lines + v3.1 context endpoints)
- Automatic trace logging
- Auth token injection
- Error handling
- **NEW v3.1:** Context-aware API methods

**Contexts (`lib/context/`, `lib/auth/`):**
- `AuthContext.tsx` - Authentication
- `StudentContext.tsx` - Student profile
- `WebSocketContext.tsx` - Real-time updates

**Utilities:**
- `lib/trace/` - Client-side tracing
- `lib/orchestration/` - Multi-agent hooks
- `lib/utils/` - Route mapping
- **NEW v3.1:** `lib/context/` - Context utilities

---

## 3. Data Flow Patterns

### 3.1 Message Flow (User → Agent → Backend → Response) - v3.1

```
┌──────────────────────────────────────────────────────────────────┐
│ 1. User Action                                                   │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│   User types: "What should I focus on?"                         │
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
│ 3. API Call (v3.1 - Context Included)                           │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│   api.agentV2.chat(                                             │
│     agentType: 'assessment',                                    │
│     message: 'What should I focus on?',                         │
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
│       message: 'What should I focus on?',                       │
│       student_name: 'Huda'                                      │
│     })                                                          │
│   })                                                            │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│ 4. Backend Processing (v3.1 - CONTEXT AWARE)                    │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│   Backend (FastAPI)                                             │
│   ↓                                                              │
│   POST /api/agents/v2/chat                                      │
│   ↓                                                              │
│   AssessmentAgentV2                                             │
│   ↓                                                              │
│   1. Load conversation state (DB)                               │
│      - conversation_history (23 messages)                       │
│      - conversation_context (prepared for LLM)                  │
│   2. Load intelligence registry (TYPE-080 metadata from DB)     │
│   3. Execute TYPE-080 with database metadata                    │
│   4. LLM augmentation (Claude API) with CONTEXT                 │
│      - state.prepare_claude_messages() used                     │
│      - Full conversation history passed                         │
│      - Context summary in system prompt                         │
│   5. EQ enhancement (AssessmentAgentAdapter)                    │
│   6. Extract facts (FactStore)                                  │
│   7. Save state (DB) + conversation_history                     │
│   ↓                                                              │
│   Return response:                                              │
│   {                                                             │
│     response: "Given what you shared about CS...",              │
│     citations: {                                                │
│       intelligence_type: 'TYPE-080',                            │
│       intelligence_name: 'Diagnostic Profile Assessment',       │
│       fidelity_score: 0.90,                                     │
│       source_sessions: ['W001', 'W004', 'W008'],                │
│       framework: '4-Quadrant Diagnostic Framework'              │
│     },                                                          │
│     conversation_stats: {  // v3.1 NEW                          │
│       total_messages: 24,                                       │
│       context_messages_used: 20,                                │
│       context_was_used: true                                    │
│     },                                                          │
│     phase: 1,                                                   │
│     facts_collected: 5                                          │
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
│ 6. UI Update (v3.1 - With Context Stats)                        │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│   Component receives response                                   │
│   ↓                                                              │
│   Add user message to messages array                            │
│   ↓                                                              │
│   Add agent message to messages array:                          │
│   {                                                             │
│     role: 'agent',                                              │
│     content: response.response,                                 │
│     citations: response.citations,                              │
│     context_stats: response.conversation_stats  // v3.1 NEW    │
│   }                                                             │
│   ↓                                                              │
│   setIsSending(false) // Hide loading                           │
│   ↓                                                              │
│   Auto-scroll to bottom                                         │
│   ↓                                                              │
│   Render CitationDisplay (TYPE-080, fidelity 90%)              │
│   ↓                                                              │
│   Render ContextUsageIndicator (v3.1 NEW)                       │
│      "Used 20 messages from conversation history"               │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

### 3.2 State Flow (Context Updates) - v3.1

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
│   ConversationContext (v3.1 NEW)                                │
│   ├─ conversationStats: ConversationStats                      │
│   ├─ conversationHistory: Message[]                            │
│   └─ Methods: refreshConversation(), getStats()                │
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
│   const { conversationStats } = useConversation(); // v3.1 NEW │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## 4. Backend Integration

### 4.1 Hybrid Architecture Integration (v3.1)

**Frontend ↔ Backend v3.1 Hybrid Flow:**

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
│              BACKEND (FastAPI + Hybrid + Memory)                 │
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
│     Initialize ConversationMemory (v3.0)                        │
│                                                                  │
│  3. Load Conversation Context (v3.1 CRITICAL)                   │
│     ↓                                                            │
│     state = RequestStateManager.load_state(student_id)          │
│     conversation_history = state.conversation_context           │
│     # 23 messages loaded from conversation_history table        │
│                                                                  │
│  4. Database Layer (primitives.IntelligenceRegistry)            │
│     ↓                                                            │
│     Query: SELECT * FROM intelligence_type_registry             │
│            WHERE type_id = 'TYPE-080'                           │
│     ↓                                                            │
│     Return IntelligenceType with metadata                       │
│                                                                  │
│  5. Python Logic (intelligence/types/type_080_*.py)             │
│     ↓                                                            │
│     TYPE080_FourPhaseAssessmentFlow(intelligence_data)          │
│     ↓                                                            │
│     Execute with database metadata                              │
│                                                                  │
│  6. LLM Augmentation (utils.claude_client) - v3.1 CONTEXT AWARE │
│     ↓                                                            │
│     messages = state.prepare_claude_messages()  # v3.1 KEY     │
│     # Returns full conversation history formatted for Claude    │
│     ↓                                                            │
│     ClaudeClient.chat(system_prompt, messages)                  │
│     # Messages include ALL 23 previous messages                 │
│     # System prompt includes context summary                    │
│                                                                  │
│  7. EQ Enhancement (services.eq.assessment_adapter)             │
│     ↓                                                            │
│     AssessmentAgentAdapter.enhance_coaching_quality()           │
│                                                                  │
│  8. Response with Citations + Context Stats (v3.1)              │
│     ↓                                                            │
│     {                                                           │
│       response: "Given what you shared about CS...",            │
│       citations: {...},                                         │
│       conversation_stats: {  # v3.1 NEW                         │
│         total_messages: 24,                                     │
│         context_messages_used: 20,                              │
│         context_was_used: true,                                 │
│         context_window_size: 20                                 │
│       },                                                        │
│       phase: 1,                                                  │
│       facts_collected: 5                                        │
│     }                                                           │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│          FRONTEND (Citation + Context Display) - v3.1            │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  CitationDisplay Component:                                     │
│  ┌────────────────────────────────────────────────────┐        │
│  │ [TYPE-080] Diagnostic Profile Assessment           │        │
│  │ Fidelity: ⭐⭐⭐⭐⭐ 90%                           │        │
│  │ Sources: W001, W004, W008                          │        │
│  │ Framework: 4-Quadrant Diagnostic Framework         │        │
│  └────────────────────────────────────────────────────┘        │
│                                                                  │
│  ContextUsageIndicator Component (v3.1 NEW):                    │
│  ┌────────────────────────────────────────────────────┐        │
│  │ 💬 Context: Used 20/23 messages                    │        │
│  │ ✅ Context-aware response                          │        │
│  └────────────────────────────────────────────────────┘        │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

**Key Integration Points:**
1. **Zero Hardcoding** - All data from backend (no hardcoded messages, names, scores)
2. **Citation Display** - Shows intelligence type provenance (v2.3.0+)
3. **Context Display** (v3.1) - Shows conversation context usage
4. **Real-Time Updates** - WebSocket for live agent messages
5. **Type Safety** - TypeScript interfaces match backend Pydantic models

---

### 4.2 API Endpoint Mapping (v3.1 Enhanced)

**Frontend → Backend Endpoint Mapping:**

| Frontend Function | HTTP Method | Backend Endpoint | Purpose | v3.1 Changes |
|------------------|-------------|------------------|---------|--------------|
| `api.agentV2.chat()` | POST | `/api/agents/v2/chat` | Universal agent chat | Returns `conversation_stats` |
| `api.student.getProfile()` | GET | `/api/students/{id}` | Get student profile | - |
| `api.student.getIvyScore()` | GET | `/api/students/{id}/ivyscore` | Get IvyScore | - |
| `api.intelligence.execute()` | POST | `/api/intelligence/execute` | Execute intelligence type | - |
| `api.intelligence.getMetadata()` | GET | `/api/intelligence/{type}/metadata` | Get TYPE-XXX metadata | - |
| `api.conversation.getHistory()` | GET | `/api/conversation/{student_id}/history` | Get conversation history | **NEW v3.1** |
| `api.conversation.getStats()` | GET | `/api/conversation/{student_id}/stats` | Get conversation stats | **NEW v3.1** |

---

## 5. State Management

### 5.1 Context-Based State Architecture

**Four-Layer Context Hierarchy (v3.1):**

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
│              └─ <ConversationContext.Provider> (v3.1 NEW)      │
│                   │                                             │
│                   ├─ State:                                     │
│                   │  ├─ conversationStats: ConversationStats   │
│                   │  ├─ conversationHistory: Message[]         │
│                   │  └─ loading: boolean                        │
│                   │                                             │
│                   ├─ Methods:                                   │
│                   │  ├─ refreshConversation(studentId)         │
│                   │  ├─ getStats(studentId)                    │
│                   │  └─ getHistory(studentId)                  │
│                   │                                             │
│                   └─ {children} ← All pages and components     │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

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

**Context Colors (v3.1 NEW):**
```css
--context-used: #10B981 (Green)
--context-partial: #F59E0B (Amber)
--context-unused: #EF4444 (Red)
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
- **ConversationContext** (v3.1) caches conversation stats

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

### v2.4.0 → v3.0.0 (Universal Memory)
**Focus:** Conversation context persistence

**Changes (BUG #020 Fix):**
- **Universal Memory System:**
  - 3 new database tables (conversation_sessions, conversation_history, question_history)
  - ConversationMemory class (600 lines)
  - Integrated at BaseAgent level (all agents get memory)
  - conversation_stats in API responses
  - 2 new API endpoints (GET /history, GET /stats)
- **Three-Layer Memory:**
  - Session Memory (sliding window of 20 messages)
  - Episodic Memory (past conversations)
  - Semantic Memory (facts via FactStore)

**Impact:**
- ✅ All 7 agents have conversation memory
- ✅ Conversation context stored in database
- ✅ Question deduplication (SHA-256)
- ❌ Context stored but NOT USED in LLM calls

**Metrics:**
- 7 agent pages
- ~50 components
- ~17,174 LOC (unchanged)

---

### v3.0.0 → v3.1.0 (Context Utilization) ⭐ **CURRENT**
**Focus:** Fix context usage - make agents actually use conversation history

**Changes (Critical Fix):**
- **RequestStateManager Enhanced:**
  - Added `prepare_claude_messages()` - Universal context preparation
  - Added `get_context_summary_for_system()` - Context summary for prompts
  - Added context tracking: `context_was_used`, `context_usage_stats`
- **ClaudeClient Enhanced:**
  - Added `chat_with_context()` - Context-aware helper method
- **AssessmentAgentV2 Fixed:**
  - Updated to use `state.prepare_claude_messages()`
  - Added context summary to system prompts
- **BaseAgent Validation:**
  - Added context usage validation after response generation
  - Logs warnings if context available but not used
  - Added `context_usage` metrics to all API responses
- **Frontend Updates:**
  - ContextUsageIndicator component (NEW)
  - ContextStatsPanel component (NEW)
  - Enhanced AgentChat with context stats display

**Impact:**
- ✅ **100% context utilization** (was 0% in v3.0)
- ✅ All agents automatically use context via `state.prepare_claude_messages()`
- ✅ Context usage validated and logged for all responses
- ✅ Universal solution - no agent-specific code needed
- ✅ Future-proof - new agents inherit context awareness automatically

**Testing Results:**
```
Test: "What should I focus on to strengthen my profile?"
After: "I'm in 10th grade", "I love computer science", "game development", "robotics club"

✅ PASS: References computer science
✅ PASS: References math
✅ PASS: References game development
✅ PASS: References robotics
✅ PASS: References grade level context
✅ PASS: Provides actionable guidance

Result: ALL 6 VALIDATION CHECKS PASSING
```

**Response Sample:**
"Given what you've shared about your passion for computer science and math, especially game development, plus your involvement in robotics club..."

**Metrics:**
- 7 agent pages
- ~52 components (+2 context components)
- ~17,400 LOC (+226 lines context features)

---

## 10. Context-Aware Features (v3.1)

### 10.1 Context Usage Indicator

**Component:** `ContextUsageIndicator.tsx`

**Purpose:** Display per-response context usage statistics

```typescript
interface ContextUsageIndicatorProps {
  contextStats: {
    total_messages: number;
    context_messages_used: number;
    context_was_used: boolean;
    context_window_size: number;
  };
}

export const ContextUsageIndicator: React.FC<ContextUsageIndicatorProps> = ({ contextStats }) => {
  if (!contextStats || !contextStats.context_was_used) return null;

  const usagePercentage = (contextStats.context_messages_used / contextStats.total_messages) * 100;

  return (
    <div className="mt-2 text-xs flex items-center gap-2">
      <span className="text-gray-600">💬 Context:</span>
      <span className="font-medium text-green-600">
        Used {contextStats.context_messages_used}/{contextStats.total_messages} messages
      </span>
      {usagePercentage >= 80 && (
        <span className="text-green-600">✅ Context-aware response</span>
      )}
    </div>
  );
};
```

---

### 10.2 Context Stats Panel

**Component:** `ContextStatsPanel.tsx`

**Purpose:** Display overall conversation statistics

```typescript
interface ContextStatsPanelProps {
  studentId: string;
}

export const ContextStatsPanel: React.FC<ContextStatsPanelProps> = ({ studentId }) => {
  const [stats, setStats] = useState<ConversationStats | null>(null);

  useEffect(() => {
    fetchConversationStats();
  }, [studentId]);

  const fetchConversationStats = async () => {
    const response = await api.conversation.getStats(studentId);
    setStats(response);
  };

  if (!stats) return <Loading />;

  return (
    <Card className="mb-4">
      <Card.Header>Conversation Statistics</Card.Header>
      <Card.Body>
        <div className="grid grid-cols-3 gap-4">
          <Stat label="Total Messages" value={stats.total_messages} />
          <Stat label="Context Window" value={stats.context_window_size} />
          <Stat label="Last Updated" value={formatTimestamp(stats.last_updated)} />
        </div>
      </Card.Body>
    </Card>
  );
};
```

---

### 10.3 Conversation History Viewer

**Component:** `ConversationHistoryViewer.tsx`

**Purpose:** Display full conversation history

```typescript
interface ConversationHistoryViewerProps {
  studentId: string;
}

export const ConversationHistoryViewer: React.FC<ConversationHistoryViewerProps> = ({ studentId }) => {
  const [history, setHistory] = useState<Message[]>([]);

  useEffect(() => {
    fetchConversationHistory();
  }, [studentId]);

  const fetchConversationHistory = async () => {
    const response = await api.conversation.getHistory(studentId);
    setHistory(response.messages);
  };

  return (
    <div className="space-y-2">
      {history.map((message, idx) => (
        <div key={idx} className={`message ${message.role}`}>
          <div className="message-role">{message.role}</div>
          <div className="message-content">{message.content}</div>
          <div className="message-timestamp">{formatTimestamp(message.timestamp)}</div>
        </div>
      ))}
    </div>
  );
};
```

---

## 11. Best Practices

### 11.1 Component Design

**✅ Do:**
- Use TypeScript for all components
- Define prop interfaces
- Use `'use client'` for client components
- Keep components small (<300 lines)
- Extract reusable logic to hooks
- Use primitive components from design system
- Display context usage statistics (v3.1)

**❌ Don't:**
- Hardcode data (fetch from backend)
- Mix server and client components without `'use client'`
- Create duplicate components
- Use inline styles (use Tailwind)
- Ignore context statistics (v3.1)

---

### 11.2 State Management

**✅ Do:**
- Use contexts for global state
- Use local state for UI state
- Lift state to parent when sharing
- Use `useEffect` for data fetching
- Clean up subscriptions in `useEffect` return
- Check context usage in responses (v3.1)

**❌ Don't:**
- Prop drill (use context instead)
- Store API data in local state (use context)
- Forget to unsubscribe from WebSocket events
- Ignore conversation context (v3.1)

---

### 11.3 API Integration

**✅ Do:**
- Use `api.agentV2.chat()` for all agent calls
- Use typed endpoints from `lib/api/endpoints.ts`
- Handle errors with try/catch
- Show loading states
- Log all API calls with trace
- Display context usage statistics (v3.1)

**❌ Don't:**
- Make direct `fetch()` calls (use apiClient)
- Hardcode API URLs (use NEXT_PUBLIC_API_URL)
- Ignore error responses
- Skip loading states
- Ignore context statistics (v3.1)

---

### 11.4 Code Organization

**✅ Do:**
- Follow Next.js App Router conventions
- Group related components
- Use index files for exports
- Keep files under 500 lines
- Document complex logic
- Add context-aware features where appropriate (v3.1)

**❌ Don't:**
- Create duplicate files (`*_v2`, `*_backup`)
- Put components in wrong directories
- Use inconsistent naming
- Skip JSDoc comments
- Ignore context awareness (v3.1)

---

## Appendix A: Architecture Diagrams

### A.1 Complete System Architecture (v3.1)

```
┌──────────────────────────────────────────────────────────────────────┐
│                           IVYLEVEL v3.1.0                            │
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
│  │ Layer 2: Components - 52 React components (v3.1)           │    │
│  │ ├─ Agent UI (AgentChat, Citations, Traces)                 │    │
│  │ ├─ Visualizations (IvyScore, Timeline, Gaps)               │    │
│  │ ├─ Context Components (v3.1):                              │    │
│  │ │  ├─ ContextUsageIndicator                                │    │
│  │ │  ├─ ContextStatsPanel                                    │    │
│  │ │  └─ ConversationHistoryViewer                            │    │
│  │ └─ Primitives (Button, Input, Avatar, Badge, ...)          │    │
│  └────────────────────────────────────────────────────────────┘    │
│                               ↓                                      │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │ Layer 3: Libraries - 11 modules                            │    │
│  │ ├─ API Client (trace support, auth injection)              │    │
│  │ ├─ Contexts (Auth, Student, WebSocket, Conversation)       │    │
│  │ └─ Utilities (orchestration, routing, context)             │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
                                 ↓ HTTP/WebSocket
┌──────────────────────────────────────────────────────────────────────┐
│                            BACKEND v3.1                              │
│         (FastAPI + Hybrid + ConversationMemory + ContextAware)       │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │ API Layer (FastAPI routes)                                 │    │
│  │ ├─ POST /api/agents/v2/chat (universal endpoint)           │    │
│  │ ├─ GET /api/conversation/{id}/history (v3.1 NEW)           │    │
│  │ ├─ GET /api/conversation/{id}/stats (v3.1 NEW)             │    │
│  │ └─ WebSocket /ws (real-time updates)                       │    │
│  └────────────────────────────────────────────────────────────┘    │
│                               ↓                                      │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │ Agent Layer (7 agents) - v3.1 CONTEXT AWARE                │    │
│  │ ├─ AssessmentAgentV2 (uses prepare_claude_messages())      │    │
│  │ └─ Other agents (inherit context awareness)                │    │
│  └────────────────────────────────────────────────────────────┘    │
│                               ↓                                      │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │ Memory Layer (v3.0+)                                        │    │
│  │ ├─ ConversationMemory (session + episodic + semantic)      │    │
│  │ ├─ RequestStateManager (prepare_claude_messages)           │    │
│  │ └─ QuestionTracker (SHA-256 deduplication)                 │    │
│  └────────────────────────────────────────────────────────────┘    │
│                               ↓                                      │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │ Hybrid Intelligence Layer                                  │    │
│  │ 1. Database (PostgreSQL) - Intelligence metadata           │    │
│  │ 2. Python Logic (intelligence/types/) - Execution          │    │
│  │ 3. LLM Augmentation (ClaudeClient) - CONTEXT AWARE v3.1    │    │
│  │ 4. EQ Enhancement (AssessmentAgentAdapter)                 │    │
│  └────────────────────────────────────────────────────────────┘    │
│                               ↓                                      │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │ Data Layer                                                 │    │
│  │ ├─ PostgreSQL (students, conversations, facts, intelligence)    │
│  │ ├─ conversation_sessions (v3.0 NEW)                        │    │
│  │ ├─ conversation_history (v3.0 NEW)                         │    │
│  │ ├─ question_history (v3.0 ENHANCED)                        │    │
│  │ └─ FactStore (student fact extraction and storage)         │    │
│  └────────────────────────────────────────────────────────────┘    │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│                       EXTERNAL SERVICES                              │
├──────────────────────────────────────────────────────────────────────┤
│  ├─ Anthropic Claude API (LLM) - CONTEXT AWARE v3.1                 │
│  └─ PostgreSQL Database (Data persistence)                          │
└──────────────────────────────────────────────────────────────────────┘
```

---

**END OF FRONTEND ARCHITECTURE V3.1**

---

**Document Version:** 3.1.0
**Last Updated:** 2025-11-17
**Author:** IvyLevel Development Team
**Related Docs:**
- `HYBRID_INTEL_ARCH_v3.1_20251117.md` - Hybrid architecture details
- `ASSESSMENT_AGENT_SPEC_v3.1_20251117.md` - Assessment agent specification
- `BACKEND_SPEC_v3.1_20251117.md` - Backend specification
- `DATABASE_SCHEMA_v3.1_20251117.md` - Database schema
- `CLAUDE.md` - Development rules and best practices

**Version History:**
- v1.0 (2025-11-08): Initial assessment agent
- v1.6 (2025-11-10): Multi-agent platform
- v2.4.0 (2025-11-16): Hybrid architecture + cleanup
- v3.0.0 (2025-11-17): Universal conversational memory
- **v3.1.0 (2025-11-17): Context utilization fix** ⭐ CURRENT
