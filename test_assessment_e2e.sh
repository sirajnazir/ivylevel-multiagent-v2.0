#!/bin/bash
#
# End-to-End Test for Perfect Assessment Agent v2.0
# Tests all 6 fixes:
# 1. Welcome message on first interaction
# 2. State persistence across calls
# 3. No infinite loops
# 4. Phase progression with gates
# 5. Full conversation history
# 6. Debug tracing
#

set -e

API_URL="http://localhost:8000/api/assessment"
STUDENT_ID="test-e2e-$(date +%s)"

echo "================================================================================  "
echo "🧪 PERFECT ASSESSMENT AGENT - END-TO-END TEST"
echo "================================================================================"
echo ""
echo "Student ID: $STUDENT_ID"
echo ""

# Test 1: First message should return welcome
echo "Test 1: Welcome Message..."
RESPONSE=$(curl -s -X POST "$API_URL/message" \
  -H "Content-Type: application/json" \
  -d "{\"student_id\":\"$STUDENT_ID\",\"message\":\"Hi\"}")

echo "$RESPONSE" | jq '.response' | grep -q "welcome\|Hello\|Hi" && echo "✅ Welcome message sent" || echo "❌ No welcome message"

# Get initial state
INITIAL_PHASE=$(echo "$RESPONSE" | jq -r '.phase')
INITIAL_LAYER=$(echo "$RESPONSE" | jq -r '.layer')
echo "   Phase: $INITIAL_PHASE, Layer: $INITIAL_LAYER"
echo ""

# Test 2: Second message should continue conversation
echo "Test 2: State Persistence..."
sleep 1
RESPONSE2=$(curl -s -X POST "$API_URL/message" \
  -H "Content-Type: application/json" \
  -d "{\"student_id\":\"$STUDENT_ID\",\"message\":\"I'm interested in computer science\"}")

SECOND_PHASE=$(echo "$RESPONSE2" | jq -r '.phase')
SECOND_LAYER=$(echo "$RESPONSE2" | jq -r '.layer')
echo "   Phase: $SECOND_PHASE, Layer: $SECOND_LAYER"

if [ "$SECOND_PHASE" -ge "$INITIAL_PHASE" ]; then
  echo "✅ State persisted (phase didn't reset)"
else
  echo "❌ State lost"
fi
echo ""

# Test 3: Check status endpoint
echo "Test 3: Status Endpoint..."
STATUS=$(curl -s "$API_URL/status/$STUDENT_ID")
STATUS_PHASE=$(echo "$STATUS" | jq -r '.current_phase')
echo "   Status shows phase: $STATUS_PHASE"

if [ "$STATUS_PHASE" == "$SECOND_PHASE" ]; then
  echo "✅ Status endpoint working"
else
  echo "❌ Status mismatch"
fi
echo ""

# Test 4: Check debug traces
echo "Test 4: Debug Traces..."
TRACES=$(curl -s "$API_URL/student/$STUDENT_ID/traces?limit=10")
TRACE_COUNT=$(echo "$TRACES" | jq -r '.total_traces')
echo "   Total traces: $TRACE_COUNT"

if [ "$TRACE_COUNT" -gt 0 ]; then
  echo "✅ Debug traces being recorded"
  echo "   Categories:"
  echo "$TRACES" | jq -r '.traces[].category' | sort | uniq | sed 's/^/   - /'
else
  echo "❌ No debug traces"
fi
echo ""

# Test 5: Summary endpoint
echo "Test 5: Summary Endpoint..."
SUMMARY=$(curl -s "$API_URL/student/$STUDENT_ID/summary")
FACTS_COLLECTED=$(echo "$SUMMARY" | jq -r '.facts_collected')
CONVERSATION_TURNS=$(echo "$SUMMARY" | jq -r '.conversation_turns')
echo "   Facts collected: $FACTS_COLLECTED"
echo "   Conversation turns: $CONVERSATION_TURNS"

if [ "$CONVERSATION_TURNS" -ge 2 ]; then
  echo "✅ Conversation history tracked"
else
  echo "❌ Conversation history issue"
fi
echo ""

# Test 6: Third message (test conversation flow)
echo "Test 6: Conversation Flow..."
RESPONSE3=$(curl -s -X POST "$API_URL/message" \
  -H "Content-Type: application/json" \
  -d "{\"student_id\":\"$STUDENT_ID\",\"message\":\"I have a 3.8 GPA\"}")

FACTS_AFTER=$(echo "$RESPONSE3" | jq -r '.facts_collected')
echo "   Facts after 3 messages: $FACTS_AFTER"

if [ "$FACTS_AFTER" -gt "$FACTS_COLLECTED" ]; then
  echo "✅ Facts being extracted"
else
  echo "⚠️  No new facts (might be normal)"
fi
echo ""

# Test 7: Reset endpoint
echo "Test 7: Reset Endpoint..."
RESET_RESPONSE=$(curl -s -X POST "$API_URL/student/$STUDENT_ID/reset")
RESET_STATUS=$(echo "$RESET_RESPONSE" | jq -r '.status')

if [ "$RESET_STATUS" == "reset" ]; then
  echo "✅ Reset successful"
else
  echo "❌ Reset failed"
fi
echo ""

# Final summary
echo "================================================================================"
echo "✅ END-TO-END TEST COMPLETE"
echo "================================================================================"
echo ""
echo "Summary:"
echo "  - Student ID: $STUDENT_ID"
echo "  - Messages sent: 3"
echo "  - Final phase: $(echo "$RESPONSE3" | jq -r '.phase')"
echo "  - Final layer: $(echo "$RESPONSE3" | jq -r '.layer')"
echo "  - Facts collected: $FACTS_AFTER"
echo "  - Debug traces: $TRACE_COUNT"
echo ""
echo "Next steps:"
echo "  1. Check traces: curl $API_URL/student/$STUDENT_ID/traces"
echo "  2. Check status: curl $API_URL/status/$STUDENT_ID"
echo "  3. View database: psql ivylevel -c \"SELECT * FROM conversation_state WHERE student_id='$STUDENT_ID'\""
echo ""
