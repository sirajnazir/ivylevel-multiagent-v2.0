# IvyLevel Multi-Agent Platform v1.0

**Clean Python/FastAPI implementation of multi-agent college coaching platform**

## Quick Start

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Architecture
- **Backend:** Python + FastAPI + LangGraph
- **Frontend:** Next.js 14 + TypeScript
- **Database:** PostgreSQL
- **Memory:** Redis (hot) + PostgreSQL (warm) + Pinecone (cold)
- **LLM:** Anthropic Claude Sonnet 4

## Agents (7)
1. Assessment Agent - Initial evaluation
2. GamePlan Agent - Strategic roadmap
3. Execution Agent - Weekly tasks
4. Awards Agent - Award strategy
5. ECs Agent - Extracurricular optimization
6. Programs Agent - Summer programs
7. Scholarships Agent - Scholarship matching

## Documentation
- `CLAUDE.md` - Development rules
- `IMPLEMENTATION.md` - Progress tracking
- `docs/` - Architecture documentation

## Development Principles
1. Single source of truth (no duplicates)
2. Test before commit
3. Incremental development
4. One .env file
5. Track everything

**Status:** 🚧 Under Development
**Started:** 2025-11-07
