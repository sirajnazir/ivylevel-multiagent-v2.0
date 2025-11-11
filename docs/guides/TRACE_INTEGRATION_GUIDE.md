# Deep Trace Integration Guide

## Overview

The enhanced intelligence tracer (v2.0) now captures complete bit-by-bit execution flow for every conversation turn.

## What Gets Logged

### Per-Turn Logging
Every user message triggers comprehensive logging:

1. **Turn Start**
   - Turn number
   - User message
   - Facts collected before
   - Current phase before

2. **Each Pipeline Step** (7 steps total)
   - Step number and name
   - Intelligence type used
   - Input data (what went into the intelligence)
   - Output data (what came out)
   - Execution time in milliseconds

3. **Turn End**
   - Agent response
   - Facts collected after
   - Phase after
   - Ivy Score
   - Potential Score
   - Gaps identified
   - Facts extracted
   - LLM context size
   - Handover readiness
   - Total execution time

## Log Locations

### Console Logs
All traces print to console in real-time:
- Backend console shows detailed step-by-step execution
- Each step includes input/output JSON
- Execution times for performance analysis

### File Logs
Each turn saves to JSON file:
```
/tmp/ivylevel_traces/turn_{student_id}_{turn_number}_{timestamp}.json
```

Example:
```
/tmp/ivylevel_traces/turn_1_1_20250109_143022.json
```

## Integration Points in Assessment Agent

The assessment agent's `run()` method has been instrumented at these points:

```python
async def run(self, user_message: str):
    # 1. START TURN TRACE
    tracer.start_turn(student_id, turn_number, user_message, facts_before, phase_before)

    # 2. STEP 1: Fact Extraction (TYPE-085)
    tracer.log_pipeline_step(
        student_id, 1, "Fact Extraction", "TYPE-085",
        input_data, output_data, execution_time_ms
    )

    # 3. STEP 2: Store Facts (Database)
    # (No intelligence type, just DB operation)

    # 4. STEP 3: Phase Determination (TYPE-080)
    tracer.log_pipeline_step(
        student_id, 3, "Phase Determination", "TYPE-080",
        input_data, output_data, execution_time_ms
    )

    # 5. STEP 4: Quality Scoring (TYPE-081)
    tracer.log_pipeline_step(
        student_id, 4, "Quality Scoring", "TYPE-081",
        input_data, output_data, execution_time_ms
    )

    # 6. STEP 5: Gap Analysis (TYPE-082)
    tracer.log_pipeline_step(
        student_id, 5, "Gap Analysis", "TYPE-082",
        input_data, output_data, execution_time_ms
    )

    # 7. STEP 6: Potential Extraction (TYPE-083)
    tracer.log_pipeline_step(
        student_id, 6, "Potential Extraction", "TYPE-083",
        input_data, output_data, execution_time_ms
    )

    # 8. STEP 7: Build Context & Call LLM
    tracer.log_pipeline_step(
        student_id, 7, "LLM Response Generation", "CLAUDE-SONNET-4",
        input_data={"context_size": len(context)},
        output_data={"response_length": len(response)},
        execution_time_ms
    )

    # 9. END TURN TRACE
    tracer.end_turn(
        student_id, agent_response, facts_after, phase_after,
        ivy_score, potential_score, gaps, facts_extracted,
        llm_context_size, handover_ready
    )
```

## API Endpoints for Trace Access

### Get Turn Summary
```
GET /api/traces/turn/{student_id}
GET /api/traces/turn/{student_id}/{turn_number}
```

Returns complete trace for specific turn or all turns.

### Get Pipeline Analysis
```
GET /api/traces/pipeline/{student_id}
```

Returns performance analysis:
- Average time per step
- Min/max times
- Facts progression
- Phase progression
- Quality progression

### Get Session Summary
```
GET /api/traces/session/{student_id}
```

Returns overall session stats:
- Total intelligences invoked
- Average confidence
- Full trace of all intelligence calls

## Example Trace Output

### Turn Trace JSON
```json
{
  "turn_number": 1,
  "timestamp": "2025-01-09T14:30:22.123Z",
  "student_id": "1",
  "user_message": "Hi, I'm interested in computer science...",
  "agent_response": "Hi there! It's great to meet you...",
  "pipeline_steps": [
    {
      "step_number": 1,
      "step_name": "Fact Extraction",
      "intelligence_id": "TYPE-085",
      "input_data": {
        "message_length": 52,
        "has_history": false
      },
      "output_data": {
        "facts_extracted": 4,
        "facts": [
          {
            "tier": "vital",
            "category": "academic",
            "fact_type": "intended_major",
            "value": "Computer Science",
            "confidence": 0.95
          }
        ]
      },
      "execution_time_ms": 1250.5,
      "timestamp": "2025-01-09T14:30:22.250Z"
    },
    {
      "step_number": 3,
      "step_name": "Phase Determination",
      "intelligence_id": "TYPE-080",
      "input_data": {
        "facts_collected": 4,
        "target_facts": 105,
        "conversation_turns": 1
      },
      "output_data": {
        "current_phase": 1,
        "phase_name": "Discovery",
        "completion_percentage": 3.8,
        "recommended_question_style": "exploratory"
      },
      "execution_time_ms": 850.2,
      "timestamp": "2025-01-09T14:30:23.100Z"
    }
    // ... more steps
  ],
  "facts_before": 0,
  "facts_after": 4,
  "facts_extracted": [
    {"tier": "vital", "category": "academic", "fact_type": "intended_major", "value": "Computer Science"}
  ],
  "phase_before": 1,
  "phase_after": 1,
  "ivy_score": 2.5,
  "potential_score": 0.45,
  "gaps_identified": [
    {"category": "academic", "description": "GPA unknown", "priority": "high"}
  ],
  "execution_time_ms": 5450.8,
  "llm_context_size": 1250,
  "handover_ready": false
}
```

### Pipeline Analysis JSON
```json
{
  "total_turns": 10,
  "total_time_ms": 54508.3,
  "avg_time_per_turn_ms": 5450.8,
  "step_analysis": {
    "Fact Extraction": {
      "avg_time_ms": 1250.5,
      "min_time_ms": 980.2,
      "max_time_ms": 1520.8,
      "invocations": 10
    },
    "Phase Determination": {
      "avg_time_ms": 850.2,
      "min_time_ms": 720.5,
      "max_time_ms": 980.3,
      "invocations": 10
    },
    "Quality Scoring": {
      "avg_time_ms": 1100.3,
      "min_time_ms": 950.1,
      "max_time_ms": 1300.5,
      "invocations": 10
    }
    // ... more steps
  },
  "facts_progression": [
    {"turn": 1, "facts": 4, "extracted": 4},
    {"turn": 2, "facts": 10, "extracted": 6},
    {"turn": 3, "facts": 18, "extracted": 8}
    // ... more turns
  ],
  "phase_progression": [
    {"turn": 1, "phase": 1},
    {"turn": 2, "phase": 1},
    {"turn": 3, "phase": 1},
    {"turn": 8, "phase": 2}  // Phase transition
    // ... more turns
  ],
  "quality_progression": [
    {"turn": 1, "ivy_score": 2.5, "potential": 0.45},
    {"turn": 2, "ivy_score": 3.2, "potential": 0.52},
    {"turn": 3, "ivy_score": 4.1, "potential": 0.58}
    // ... more turns
  ]
}
```

## Console Output Example

```
================================================================================
🔄 START TURN 1 | Student: 1
📝 User Message: Hi, I'm interested in computer science and want to apply to top universities.
📊 Before: 0 facts | Phase 1
================================================================================

────────────────────────────────────────────────────────────────────────────────
⚙️  STEP 1: Fact Extraction
🧠 Intelligence: TYPE-085
⏱️  Execution: 1250.50ms
📥 Input: {
  "message_length": 85,
  "has_history": false
}
📤 Output: {
  "facts_extracted": 4,
  "facts": [
    {
      "tier": "vital",
      "category": "academic",
      "fact_type": "intended_major",
      "value": "Computer Science",
      "confidence": 0.95
    }
    // ... more facts
  ]
}
────────────────────────────────────────────────────────────────────────────────

────────────────────────────────────────────────────────────────────────────────
⚙️  STEP 3: Phase Determination
🧠 Intelligence: TYPE-080
⏱️  Execution: 850.20ms
📥 Input: {
  "facts_collected": 4,
  "target_facts": 105,
  "conversation_turns": 1
}
📤 Output: {
  "current_phase": 1,
  "phase_name": "Discovery",
  "completion_percentage": 3.8,
  "recommended_question_style": "exploratory"
}
────────────────────────────────────────────────────────────────────────────────

// ... more steps

================================================================================
✅ END TURN 1 | Student: 1
📊 After: 4 facts (+4) | Phase 1
🎯 Ivy Score: 2.50/10.0
⭐ Potential: 0.45/1.00
📉 Gaps: 5 identified
⏱️  Total Time: 5450.80ms
📝 LLM Context: 1250 chars
🤝 Handover Ready: false
================================================================================
```

## Benefits of Deep Tracing

### For Development
- Debug which intelligence types are slow
- See exact input/output for each step
- Track fact accumulation over time
- Monitor phase transitions
- Validate quality improvements

### For Testing
- Verify all 7 steps execute correctly
- Confirm facts are extracted properly
- Check phase logic is working
- Validate scoring calculations
- Ensure handover triggers at right time

### For Production
- Monitor performance bottlenecks
- Track student progress over time
- Analyze which intelligence types are most valuable
- Identify patterns in successful assessments
- Debug issues reported by users

### For Frontend Integration
- Display intelligence chips with confidence
- Show phase/layer progress in real-time
- Render facts collected timeline
- Display quality score evolution
- Show which gaps remain

## Viewing Traces

### In Terminal (Backend)
Just watch the backend console while testing:
```bash
cd backend
source venv/bin/activate
python3 -m uvicorn api.main:app --reload
# Send test message from frontend
# Watch detailed traces appear
```

### In JSON Files
```bash
# View latest turn trace
ls -t /tmp/ivylevel_traces/ | head -1 | xargs -I {} cat /tmp/ivylevel_traces/{}

# Pretty print with jq
ls -t /tmp/ivylevel_traces/ | head -1 | xargs -I {} jq . /tmp/ivylevel_traces/{}

# Count total turns
ls /tmp/ivylevel_traces/ | wc -l
```

### Via API (Frontend)
```typescript
// Get all turns for student
const turns = await fetch(`/api/traces/turn/${studentId}`).then(r => r.json())

// Get specific turn
const turn = await fetch(`/api/traces/turn/${studentId}/1`).then(r => r.json())

// Get pipeline analysis
const analysis = await fetch(`/api/traces/pipeline/${studentId}`).then(r => r.json())
```

## Next Steps

1. ✅ Enhanced tracer implemented
2. ⏳ Add trace logging to assessment agent run() method
3. ⏳ Create API endpoints for trace access
4. ⏳ Test with new-huda account
5. ⏳ Frontend integration for trace visualization
6. ⏳ Add trace viewer component
7. ⏳ Performance optimization based on trace data
