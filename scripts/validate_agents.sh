#!/bin/bash
# Quick validation script for all agents

cd /Users/snazir/new-ivylevel-multiagent-platform-v1.0

echo "🧪 IvyLevel Agent Validation Suite"
echo "=================================="
echo ""

# Check if test transcripts exist
if [ ! -d "data/test-transcripts" ]; then
    echo "❌ Error: Test transcripts directory not found"
    echo "   Expected: data/test-transcripts/"
    echo "   Run: python scripts/generate_sample_transcripts.py"
    exit 1
fi

# Count transcripts
TRANSCRIPT_COUNT=$(find data/test-transcripts -name "*.json" 2>/dev/null | wc -l | tr -d ' ')
echo "📁 Found $TRANSCRIPT_COUNT test transcripts"
echo ""

# Run validation
echo "🚀 Running validation..."
echo ""
python3 backend/tests/validation/agent_validator.py

# Check exit code
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Validation complete!"
else
    echo ""
    echo "❌ Validation failed"
    exit 1
fi
