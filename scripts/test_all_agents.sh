#!/bin/bash

echo "=== COMPREHENSIVE V2 AGENT TEST ==="
echo ""

agents=("assessment" "gameplan" "execution" "awards" "extracurriculars" "programs" "scholarships")
count=1

for agent in "${agents[@]}"; do
  echo "$count. Testing $agent agent..."
  response=$(curl -s -X POST 'http://localhost:8000/api/agents/v2/chat' \
    -H 'Content-Type: application/json' \
    -d "{\"agent_type\":\"$agent\",\"student_id\":\"test-$count\",\"student_name\":\"Test\",\"message\":\"\"}")

  if echo "$response" | grep -q '"response":'; then
    echo "✓ $agent - Working"
  else
    echo "✗ $agent - Failed: $(echo $response | head -c 80)"
  fi
  echo ""
  count=$((count + 1))
done

echo "=== TEST COMPLETE ==="
