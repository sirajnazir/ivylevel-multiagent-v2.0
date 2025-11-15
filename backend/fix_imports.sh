#!/bin/bash
# Fix Import Paths - Clean Backend v2.0
# Converts fragmented imports to clean single-source imports

set -e

echo "========================================="
echo "Fixing Import Paths - Clean Backend v2.0"
echo "========================================="
echo ""

# Verify we're in backend directory
if [ ! -d "agents" ] || [ ! -d "primitives" ]; then
    echo "ERROR: Must run from backend/ directory"
    echo "Current directory: $(pwd)"
    exit 1
fi

echo "Step 1: Fixing agents/ imports..."
# Fix agents to use: from primitives import ...
find agents -name "*.py" -type f ! -name "__init__.py" -exec sed -i '' 's/from \.\.primitives import/from primitives import/g' {} \;
echo "  ✓ Fixed agents/ imports"

echo ""
echo "Step 2: Fixing primitives/ internal imports..."
# Fix primitives to use: from primitives.X import ...
find primitives -name "*.py" -type f ! -name "__init__.py" -exec sed -i '' 's/from \.types import/from primitives.types import/g' {} \;
find primitives -name "*.py" -type f ! -name "__init__.py" -exec sed -i '' 's/from \.database import/from primitives.database import/g' {} \;
find primitives -name "*.py" -type f ! -name "__init__.py" -exec sed -i '' 's/from \.intelligence_type import/from primitives.intelligence_type import/g' {} \;
find primitives -name "*.py" -type f ! -name "__init__.py" -exec sed -i '' 's/from \.intelligence_registry import/from primitives.intelligence_registry import/g' {} \;
find primitives -name "*.py" -type f ! -name "__init__.py" -exec sed -i '' 's/from \.fact_store import/from primitives.fact_store import/g' {} \;
echo "  ✓ Fixed primitives/ imports"

echo ""
echo "Step 3: Fixing API routes imports..."
if [ -f "api/routes/agents.py" ]; then
    sed -i '' 's/from v2\.agents import/from agents import/g' api/routes/agents.py
    sed -i '' 's/from v2\.primitives import/from primitives import/g' api/routes/agents.py
    echo "  ✓ Fixed api/routes/agents.py"
else
    echo "  ⚠ api/routes/agents.py not found (may need manual creation)"
fi

echo ""
echo "Step 4: Validating import paths..."
# Check for any remaining problematic imports
echo "  Checking for 'from v2.' imports..."
if grep -r "from v2\." agents primitives api 2>/dev/null; then
    echo "  ⚠ WARNING: Found 'from v2.' imports - may need manual fix"
else
    echo "  ✓ No 'from v2.' imports found"
fi

echo ""
echo "  Checking for 'from ..primitives' imports..."
if grep -r "from \.\.primitives" agents 2>/dev/null; then
    echo "  ⚠ WARNING: Found 'from ..primitives' imports - may need manual fix"
else
    echo "  ✓ No 'from ..primitives' imports found"
fi

echo ""
echo "========================================="
echo "✓ Import Fixes Complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Test imports: python3 test_imports.py"
echo "2. Start server: uvicorn main:app --reload --port 8000"
echo "3. Test health: curl http://localhost:8000/health"
echo ""
