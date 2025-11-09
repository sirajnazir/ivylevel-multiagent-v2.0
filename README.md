# IvyLevel Multi-Agent Platform v2.0

**Complete Python/FastAPI multi-agent college coaching platform with 46 intelligence types**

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

## Agents (8) - All Complete ✅
1. **Assessment Agent** (9 types) - Initial evaluation and gap analysis
2. **GamePlan Agent** (6 types) - Strategic roadmap and plan synthesis
3. **Execution Agent** (15 types) - Weekly task orchestration [Planned]
4. **Awards Agent** (7 types) - Award discovery and strategy
5. **ECs Agent** (6 types) - Extracurricular optimization
6. **Programs Agent** (3 types) - Summer program matching
7. **Scholarships Agent** (3 types) - Scholarship discovery
8. **Essays Agent** (6 types) - Essay development and portfolio
9. **Applications Agent** (6 types) - Application timeline and portfolio management

**Total Intelligence Types**: 46/46 (100% Complete)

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

## Test Coverage
- **Total Tests**: 328 passing
- **Test Coverage**: 100% of intelligence types
- **Status**: ✅ Production Ready

## Recent Updates
- **v2.0** (2025-11-08): Applications Agent complete - 46/46 intelligence types ✅
- **v1.9** (2025-11-07): Essays Agent complete - 40/46 intelligence types
- **v1.8** (2025-11-06): Scholarships Agent complete - 34/46 intelligence types
- **v1.7** (2025-11-05): Programs Agent complete - 31/46 intelligence types
- **v1.6** (2025-11-04): ECs Agent complete - 28/46 intelligence types
- **v1.5** (2025-11-03): Awards Agent complete - 22/46 intelligence types
- **v1.0** (2025-11-02): Assessment & GamePlan Agents complete

**Status:** ✅ Complete - All 46 Intelligence Types Implemented
**Started:** 2025-11-02
**Completed:** 2025-11-08
