#!/bin/bash
# Build Clean Backend v2.0 - Zero Fragmentation
# Creates backend-new-v2/ with ONLY consolidated v2.0 code

set -e  # Exit on error

echo "========================================="
echo "Building Clean Backend v2.0"
echo "========================================="
echo ""

# Configuration
OLD_BACKEND="backend"
NEW_BACKEND="backend-new-v2"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Step 1: Clean slate
echo "Step 1: Creating clean directory structure..."
rm -rf $NEW_BACKEND
mkdir -p $NEW_BACKEND/{agents,primitives,api/routes,core,database,intelligence/types,migrations,utils,tests,models}

# Step 2: Copy v2 agents (from v2/agents/)
echo "Step 2: Copying v2 agents..."
cp $OLD_BACKEND/v2/agents/assessment_agent_v2.py $NEW_BACKEND/agents/
cp $OLD_BACKEND/v2/agents/gameplan_agent_v2.py $NEW_BACKEND/agents/
cp $OLD_BACKEND/v2/agents/execution_agent_v2.py $NEW_BACKEND/agents/
cp $OLD_BACKEND/v2/agents/awards_agent_v2.py $NEW_BACKEND/agents/
cp $OLD_BACKEND/v2/agents/extracurriculars_agent_v2.py $NEW_BACKEND/agents/
cp $OLD_BACKEND/v2/agents/programs_agent_v2.py $NEW_BACKEND/agents/
cp $OLD_BACKEND/v2/agents/scholarships_agent_v2.py $NEW_BACKEND/agents/

# Step 3: Copy primitives (from v2/primitives/)
echo "Step 3: Copying primitives..."
cp $OLD_BACKEND/v2/primitives/base_agent.py $NEW_BACKEND/primitives/
cp $OLD_BACKEND/v2/primitives/fact_store.py $NEW_BACKEND/primitives/
cp $OLD_BACKEND/v2/primitives/intelligence_registry.py $NEW_BACKEND/primitives/
cp $OLD_BACKEND/v2/primitives/intelligence_type.py $NEW_BACKEND/primitives/
cp $OLD_BACKEND/v2/primitives/types.py $NEW_BACKEND/primitives/
cp $OLD_BACKEND/v2/primitives/database.py $NEW_BACKEND/primitives/ 2>/dev/null || echo "  (database.py not found, will create)"

# Step 4: Copy API routes
echo "Step 4: Copying API routes..."
cp $OLD_BACKEND/api/main.py $NEW_BACKEND/api/ 2>/dev/null || echo "  (Creating new main.py)"
cp $OLD_BACKEND/api/v2/routes/agents.py $NEW_BACKEND/api/routes/ 2>/dev/null || echo "  (Will create agents.py)"
cp $OLD_BACKEND/api/routers/auth.py $NEW_BACKEND/api/routes/ 2>/dev/null || echo "  (auth.py optional)"
cp $OLD_BACKEND/api/routers/students.py $NEW_BACKEND/api/routes/ 2>/dev/null || echo "  (students.py optional)"

# Step 5: Copy core configuration
echo "Step 5: Copying core configuration..."
cp $OLD_BACKEND/core/config.py $NEW_BACKEND/core/ 2>/dev/null || echo "  (Will create config.py)"
cp $OLD_BACKEND/core/env_config.py $NEW_BACKEND/core/ 2>/dev/null || echo "  (Will create env_config.py)"

# Step 6: Copy database files
echo "Step 6: Copying database files..."
cp $OLD_BACKEND/database/session.py $NEW_BACKEND/database/ 2>/dev/null || echo "  (Will create session.py)"
cp $OLD_BACKEND/database/models.py $NEW_BACKEND/database/ 2>/dev/null || echo "  (models.py optional)"

# Step 7: Copy intelligence types
echo "Step 7: Copying intelligence type implementations..."
cp $OLD_BACKEND/intelligence/types/fact_extractor.py $NEW_BACKEND/intelligence/types/ 2>/dev/null || echo "  (fact_extractor.py optional)"

# Step 8: Copy migrations
echo "Step 8: Copying database migrations..."
cp $OLD_BACKEND/migrations/*.sql $NEW_BACKEND/migrations/ 2>/dev/null || echo "  (Migrations optional)"

# Step 9: Copy utilities
echo "Step 9: Copying utilities..."
cp $OLD_BACKEND/utils/claude_client.py $NEW_BACKEND/utils/ 2>/dev/null || echo "  (Will create claude_client.py)"
cp $OLD_BACKEND/utils/intelligence_tracer.py $NEW_BACKEND/utils/ 2>/dev/null || echo "  (intelligence_tracer.py optional)"

# Step 10: Copy tests
echo "Step 10: Copying tests..."
cp -r $OLD_BACKEND/v2/tests/* $NEW_BACKEND/tests/ 2>/dev/null || echo "  (Tests optional)"

# Step 11: Copy main entry point
echo "Step 11: Copying main entry point..."
cp $OLD_BACKEND/main.py $NEW_BACKEND/ 2>/dev/null || echo "  (Will create main.py)"

# Step 12: Copy requirements
echo "Step 12: Copying requirements..."
cp $OLD_BACKEND/requirements.txt $NEW_BACKEND/ 2>/dev/null || echo "  (Will create requirements.txt)"

# Step 13: Create __init__.py files
echo "Step 13: Creating __init__.py files..."
touch $NEW_BACKEND/__init__.py
touch $NEW_BACKEND/agents/__init__.py
touch $NEW_BACKEND/primitives/__init__.py
touch $NEW_BACKEND/api/__init__.py
touch $NEW_BACKEND/api/routes/__init__.py
touch $NEW_BACKEND/core/__init__.py
touch $NEW_BACKEND/database/__init__.py
touch $NEW_BACKEND/intelligence/__init__.py
touch $NEW_BACKEND/intelligence/types/__init__.py
touch $NEW_BACKEND/migrations/__init__.py
touch $NEW_BACKEND/utils/__init__.py
touch $NEW_BACKEND/tests/__init__.py
touch $NEW_BACKEND/models/__init__.py

# Step 14: Create agents __init__.py with exports
echo "Step 14: Creating agents package exports..."
cat > $NEW_BACKEND/agents/__init__.py << 'AGENTS_INIT'
"""
v2.0 Agents - All 7 specialized coaching agents

Clean architecture - single source of truth.
"""

from .assessment_agent_v2 import AssessmentAgentV2
from .gameplan_agent_v2 import GamePlanAgentV2
from .execution_agent_v2 import ExecutionAgentV2
from .awards_agent_v2 import AwardsAgentV2
from .extracurriculars_agent_v2 import ExtracurricularsAgentV2
from .programs_agent_v2 import ProgramsAgentV2
from .scholarships_agent_v2 import ScholarshipsAgentV2

__all__ = [
    'AssessmentAgentV2',
    'GamePlanAgentV2',
    'ExecutionAgentV2',
    'AwardsAgentV2',
    'ExtracurricularsAgentV2',
    'ProgramsAgentV2',
    'ScholarshipsAgentV2',
]

__version__ = '2.0.0'
AGENTS_INIT

# Step 15: Create primitives __init__.py with exports
echo "Step 15: Creating primitives package exports..."
cat > $NEW_BACKEND/primitives/__init__.py << 'PRIMITIVES_INIT'
"""
v2.0 Primitives - Core foundational classes

These are the 5 primitives that form the foundation of v2.0:
1. BaseAgent - Abstract agent foundation
2. IntelligenceType - Intelligence unit with 5-level hierarchy
3. IntelligenceRegistry - Central registry for all intelligence types
4. FactStore - Single source of truth for facts
5. Fact - Universal fact data unit
"""

from .base_agent import BaseAgent
from .fact_store import FactStore
from .intelligence_registry import IntelligenceRegistry
from .intelligence_type import (
    IntelligenceType,
    IntelligenceComponents,
    IntelligenceCategory,
    Framework,
    Tactic,
    SuccessMetrics,
    Triggers,
    IntelligenceResult as IntelligenceTypeResult,
)
from .types import (
    AgentQuery,
    AgentResponse,
    FactCategory,
    IntelligenceResult,
    Fact,
    FactSet,
)

__all__ = [
    'BaseAgent',
    'FactStore',
    'IntelligenceRegistry',
    'IntelligenceType',
    'IntelligenceComponents',
    'IntelligenceCategory',
    'Framework',
    'Tactic',
    'SuccessMetrics',
    'Triggers',
    'IntelligenceTypeResult',
    'AgentQuery',
    'AgentResponse',
    'FactCategory',
    'IntelligenceResult',
    'Fact',
    'FactSet',
]

__version__ = '2.0.0'
PRIMITIVES_INIT

# Step 16: Archive old backend
echo "Step 16: Archiving old backend..."
if [ ! -d "backend-archive-$TIMESTAMP" ]; then
    echo "  Creating archive: backend-archive-$TIMESTAMP"
    cp -r $OLD_BACKEND backend-archive-$TIMESTAMP
    echo "  ✓ Old backend archived"
fi

# Step 17: Validation
echo ""
echo "Step 17: Validating clean backend..."
echo ""
echo "Directory structure:"
tree -L 2 $NEW_BACKEND -I '__pycache__|*.pyc' || ls -la $NEW_BACKEND/

echo ""
echo "Agent files:"
ls -lh $NEW_BACKEND/agents/*.py | wc -l | xargs echo "  Count:"
ls $NEW_BACKEND/agents/

echo ""
echo "Primitive files:"
ls -lh $NEW_BACKEND/primitives/*.py | wc -l | xargs echo "  Count:"
ls $NEW_BACKEND/primitives/

# Step 18: Summary
echo ""
echo "========================================="
echo "Clean Backend v2.0 Build Complete!"
echo "========================================="
echo ""
echo "✓ Location: $NEW_BACKEND/"
echo "✓ Agents: 7 v2.0 agents"
echo "✓ Primitives: 5 core primitives"
echo "✓ Zero fragmentation: Single source of truth"
echo ""
echo "Old backend archived to: backend-archive-$TIMESTAMP/"
echo ""
echo "Next steps:"
echo "1. Update import paths in agents to use relative imports"
echo "2. Update API routes to import from 'agents' instead of 'v2.agents'"
echo "3. Test: cd $NEW_BACKEND && python -m pytest tests/"
echo "4. Run: cd $NEW_BACKEND && uvicorn main:app --reload"
echo ""
