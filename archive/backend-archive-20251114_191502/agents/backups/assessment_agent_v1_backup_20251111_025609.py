"""
Assessment Agent - Production Implementation v2.0
==================================================

Complete 27-layer assessment system with:
- Proper state persistence across API calls
- Full conversation history tracking
- Phase transition management
- Infinite loop prevention
- Comprehensive debug tracing
- Welcome message flow

This implementation fixes ALL 6 critical issues identified in BUG_REPORT_001.
"""

import json
import re
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from utils.claude_client import get_claude_client
from agents.intelligence_integration import get_intelligence_integration

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Initialize Claude client (universal wrapper with message validation)
claude_client = get_claude_client()

# Initialize intelligence integration
intelligence_integration = get_intelligence_integration()


class DebugTracer:
    """
    Comprehensive debug tracing system with intelligence tracking (v1.5)

    Traces 18 categories including intelligence operations:
    - CHIP: Individual intelligence chip usage
    - FRAMEWORK: Coaching framework applications
    - EQPROFILE: EQ profile applications
    - PROVENANCE: Source file tracking
    - INTEL_TYPE: Intelligence type execution
    """

    # All trace categories (v1.5 expanded)
    TRACE_CATEGORIES = {
        # Original v1.4 categories
        'STATE': 'State management operations',
        'INTEL': 'Intelligence execution',
        'PHASE': 'Phase transitions',
        'DB': 'Database operations',
        'LLM': 'Claude API calls',
        'QUESTION': 'Question generation',
        'FACT': 'Fact extraction',
        'WELCOME': 'Welcome message flow',
        'MESSAGE': 'Message processing',
        'API': 'API endpoint calls',
        'LOOP': 'Infinite loop prevention',
        'TRANSITION': 'Layer/phase transitions',
        'VALIDATION': 'Data validation',

        # New v1.5 intelligence tracking categories
        'CHIP': 'Intelligence chip usage (silver bullets from KB chips)',
        'FRAMEWORK': 'Coaching framework application',
        'EQPROFILE': 'EQ profile tone application',
        'PROVENANCE': 'Source file tracking (week/file references)',
        'INTEL_TYPE': 'Intelligence type execution (TYPE-XXX)'
    }

    def __init__(self, student_id: str, db_conn):
        self.student_id = student_id
        self.db_conn = db_conn
        self.traces = []

        # v1.5: Track intelligence operations per response
        self.intelligence_operations = []
        self.current_response_intel = {
            'chips_used': [],           # KB chips (silver bullets)
            'frameworks_applied': [],    # Coaching frameworks
            'eq_profile_applied': False, # Whether EQ profile was used
            'provenance': [],           # Source files/weeks referenced
            'intel_types': []           # TYPE-XXX intelligence types
        }

    def log(self, category: str, message: str, metadata: Dict = None):
        """Log trace with category prefix"""
        prefix = f"[{category}]"
        full_message = f"{prefix} {message}"

        logger.info(full_message)

        # Save to database
        try:
            cur = self.db_conn.cursor()
            cur.execute("""
                INSERT INTO assessment_debug_traces (student_id, trace_category, message, metadata)
                VALUES (%s, %s, %s, %s)
            """, (self.student_id, category, message, json.dumps(metadata or {})))
            self.db_conn.commit()
            cur.close()
        except Exception as e:
            logger.error(f"[DB] Failed to save trace: {e}")

        # Add to return traces
        self.traces.append({
            'category': category,
            'message': message,
            'metadata': metadata or {},
            'timestamp': datetime.utcnow().isoformat()
        })

    # =========================================================================
    # v1.5: Intelligence Tracking Methods
    # =========================================================================

    def log_chip_usage(self, chip_id: str, silver_bullet_title: str, source_week: str):
        """Track KB chip (silver bullet) usage"""
        self.log('CHIP', f'Using silver bullet: {silver_bullet_title}', {
            'chip_id': chip_id,
            'title': silver_bullet_title,
            'source_week': source_week
        })

        self.current_response_intel['chips_used'].append({
            'chip_id': chip_id,
            'title': silver_bullet_title,
            'source_week': source_week
        })

    def log_framework_application(self, framework_name: str, framework_description: str):
        """Track coaching framework application"""
        self.log('FRAMEWORK', f'Applying framework: {framework_name}', {
            'framework': framework_name,
            'description': framework_description
        })

        self.current_response_intel['frameworks_applied'].append({
            'name': framework_name,
            'description': framework_description
        })

    def log_eq_profile_application(self, warmth_freq: float, celebration_freq: float, specificity_freq: float):
        """Track EQ profile tone application"""
        self.log('EQPROFILE', f'Applying Jenny\'s tone profile', {
            'warmth_frequency': f'{warmth_freq:.1%}',
            'celebration_frequency': f'{celebration_freq:.1%}',
            'specificity_frequency': f'{specificity_freq:.1%}'
        })

        self.current_response_intel['eq_profile_applied'] = True
        self.current_response_intel['eq_stats'] = {
            'warmth_freq': warmth_freq,
            'celebration_freq': celebration_freq,
            'specificity_freq': specificity_freq
        }

    def log_provenance(self, source_type: str, source_reference: str, content_summary: str):
        """Track source file provenance"""
        self.log('PROVENANCE', f'{source_type}: {source_reference}', {
            'source_type': source_type,
            'reference': source_reference,
            'summary': content_summary
        })

        self.current_response_intel['provenance'].append({
            'type': source_type,
            'reference': source_reference,
            'summary': content_summary
        })

    def log_intelligence_type(self, intel_type: str, intel_description: str, result_summary: str):
        """Track intelligence type execution (TYPE-XXX)"""
        self.log('INTEL_TYPE', f'{intel_type}: {intel_description}', {
            'type': intel_type,
            'description': intel_description,
            'result': result_summary
        })

        self.current_response_intel['intel_types'].append({
            'type': intel_type,
            'description': intel_description,
            'result': result_summary
        })

    def get_current_response_intelligence(self) -> Dict[str, Any]:
        """Get all intelligence operations for current response"""
        return self.current_response_intel.copy()

    def reset_response_intelligence(self):
        """Reset intelligence tracking for next response"""
        self.current_response_intel = {
            'chips_used': [],
            'frameworks_applied': [],
            'eq_profile_applied': False,
            'provenance': [],
            'intel_types': []
        }

    def get_traces(self) -> List[Dict]:
        """Get all traces for this request"""
        return self.traces


class QuestionTracker:
    """Prevents infinite loops by tracking asked questions"""

    def __init__(self, questions_asked: List[str]):
        self.questions_asked = questions_asked
        self.normalized_questions = [self._normalize(q) for q in questions_asked]

    def _normalize(self, question: str) -> str:
        """Normalize question for comparison"""
        q = question.lower().strip()
        q = re.sub(r'[?.!,;:]', '', q)

        fillers = ['tell me', 'can you', 'what about', 'how about', 'could you',
                   'would you', 'please', 'just', 'really', 'actually']
        for filler in fillers:
            q = q.replace(filler, '')

        q = ' '.join(q.split())
        return q

    def is_asked(self, question: str) -> bool:
        """Check if question already asked"""
        normalized = self._normalize(question)
        words = set(normalized.split())

        for asked_norm in self.normalized_questions:
            asked_words = set(asked_norm.split())

            if len(words) > 0 and len(asked_words) > 0:
                overlap = len(words & asked_words) / max(len(words), len(asked_words))

                if overlap > 0.7:
                    return True

        return False

    def add_question(self, question: str):
        """Track newly asked question"""
        self.questions_asked.append(question)
        self.normalized_questions.append(self._normalize(question))


class PhaseManager:
    """Manages 27-layer phase progression"""

    PHASE_CONFIGS = {
        1: {
            'name': 'Discovery',
            'layers': list(range(1, 8)),
            'min_facts': 25,
            'description': 'Building your foundation',
            'layer_names': {
                1: 'Rapport establishment',
                2: 'Permission field creation',
                3: 'Baseline academic data',
                4: 'Current activities inventory',
                5: 'Initial interests exploration',
                6: 'Constraint identification',
                7: 'Parent dynamics assessment'
            }
        },
        2: {
            'name': 'Narrative',
            'layers': list(range(8, 16)),
            'min_facts': 50,
            'description': 'Understanding your unique story',
            'layer_names': {
                8: 'Interest deep-dive',
                9: 'Passion validation',
                10: 'Cross-domain connections',
                11: 'Identity synthesis preparation',
                12: 'Identity fusion statement (CRITICAL)',
                13: 'Narrative thread extraction',
                14: 'Unique positioning articulation',
                15: 'Confidence trajectory establishment'
            }
        },
        3: {
            'name': 'Strategy',
            'layers': list(range(16, 22)),
            'min_facts': 85,
            'description': 'Assessing your position',
            'layer_names': {
                16: 'Rubric baseline: Academics',
                17: 'Rubric baseline: Extracurriculars',
                18: 'Rubric baseline: Summer programs',
                19: 'Rubric baseline: Awards',
                20: 'Rubric baseline: Essays',
                21: 'Gap analysis + prioritization'
            }
        },
        4: {
            'name': 'Time',
            'layers': list(range(22, 28)),
            'min_facts': 105,
            'description': 'Creating your action plan',
            'layer_names': {
                22: '2-week action plan',
                23: 'Week 1 commitment',
                24: 'Success metrics definition',
                25: 'Next session scheduling',
                26: 'Momentum building',
                27: 'Excitement + closure'
            }
        }
    }

    def get_phase_name(self, phase: int) -> str:
        return self.PHASE_CONFIGS.get(phase, {}).get('name', f'Phase {phase}')

    def get_layer_name(self, layer: int) -> str:
        for phase_config in self.PHASE_CONFIGS.values():
            if layer in phase_config.get('layer_names', {}):
                return phase_config['layer_names'][layer]
        return f'Layer {layer}'

    def should_transition(self, current_phase: int, current_layer: int,
                         facts_collected: int, tracer: DebugTracer) -> Tuple[bool, int]:
        """Determine if should transition to next phase"""

        config = self.PHASE_CONFIGS.get(current_phase)
        if not config:
            return (False, current_phase)

        tracer.log('PHASE', f'Checking transition criteria for Phase {current_phase}')
        tracer.log('PHASE', f'Current: Layer {current_layer}, Facts {facts_collected}')

        max_layer = max(config['layers'])
        layers_complete = current_layer >= max_layer

        tracer.log('PHASE', f'Layers complete: {layers_complete} (current={current_layer}, max={max_layer})')

        facts_sufficient = facts_collected >= config['min_facts']

        tracer.log('PHASE', f'Facts sufficient: {facts_sufficient} (collected={facts_collected}, min={config["min_facts"]})')

        if layers_complete and facts_sufficient:
            next_phase = current_phase + 1
            if next_phase <= 4:
                tracer.log('PHASE', f'✓ Transition criteria met: Phase {current_phase} → Phase {next_phase}')
                return (True, next_phase)

        tracer.log('PHASE', f'✗ Staying in Phase {current_phase}')
        return (False, current_phase)

    def advance_layer(self, current_phase: int, current_layer: int) -> int:
        """Advance to next layer within phase"""
        config = self.PHASE_CONFIGS.get(current_phase)
        if not config:
            return current_layer

        next_layer = current_layer + 1
        max_layer = max(config['layers'])

        if next_layer > max_layer:
            return current_layer

        return next_layer


class AssessmentAgent:
    """Production Assessment Agent with complete 27-layer framework"""

    def __init__(self, student_id: str, db_conn):
        self.student_id = student_id
        self.db_conn = db_conn
        self.tracer = DebugTracer(student_id, db_conn)
        self.phase_manager = PhaseManager()

        # Load or create state
        self.state = self._load_or_create_state()

        # Initialize question tracker
        self.question_tracker = QuestionTracker(
            self.state.get('questions_asked', [])
        )

        self.tracer.log('STATE', f'Agent initialized for student {student_id}')
        self.tracer.log('STATE', f'Phase: {self.state["current_phase"]}, Layer: {self.state["current_layer"]}, Facts: {self.state["facts_collected"]}')

    def _load_or_create_state(self) -> Dict:
        """Load conversation state from database or create new"""
        self.tracer.log('STATE', f'Loading conversation state for student {self.student_id}')

        try:
            cur = self.db_conn.cursor()
            cur.execute("SELECT * FROM get_or_create_conversation_state(%s)", (self.student_id,))
            result = cur.fetchone()
            cur.close()

            if result:
                state = {
                    'id': result[0],
                    'student_id': result[1],
                    'current_phase': result[2],
                    'current_layer': result[3],
                    'facts_collected': result[4],
                    'message_count': result[5],
                    'questions_asked': result[6] if result[6] else [],
                    'conversation_history': result[7] if result[7] else [],
                    'welcome_sent': result[8]
                }

                self.tracer.log('STATE', f'✓ State loaded from database')
                self.tracer.log('STATE', f'Message count: {state["message_count"]}, Welcome sent: {state["welcome_sent"]}')

                return state
            else:
                raise Exception("Failed to create conversation state")

        except Exception as e:
            self.tracer.log('STATE', f'✗ Failed to load state: {e}')
            raise

    def _persist_state(self):
        """Save current state to database"""
        self.tracer.log('STATE', 'Persisting state to database')

        try:
            cur = self.db_conn.cursor()
            cur.execute("""
                UPDATE conversation_state
                SET
                    current_phase = %s,
                    current_layer = %s,
                    facts_collected = %s,
                    message_count = %s,
                    questions_asked = %s,
                    conversation_history = %s,
                    welcome_sent = %s,
                    last_activity = CURRENT_TIMESTAMP
                WHERE student_id = %s
            """, (
                self.state['current_phase'],
                self.state['current_layer'],
                self.state['facts_collected'],
                self.state['message_count'],
                json.dumps(self.state['questions_asked']),
                json.dumps(self.state['conversation_history']),
                self.state['welcome_sent'],
                self.student_id
            ))

            self.db_conn.commit()
            cur.close()
            self.tracer.log('STATE', '✓ State persisted successfully')
            self.tracer.log('DB', 'COMMIT successful')

        except Exception as e:
            self.tracer.log('STATE', f'✗ Failed to persist state: {e}')
            self.db_conn.rollback()
            raise

    async def process_message(self, message: str) -> Dict[str, Any]:
        """Process user message through 27-layer framework"""

        # v1.5: Reset intelligence tracking for this response
        self.tracer.reset_response_intelligence()

        self.tracer.log('MESSAGE', f'Processing message from student {self.student_id}')
        self.tracer.log('MESSAGE', f'Message length: {len(message)} chars')

        # Check if this is first message (welcome flow)
        if not self.state['welcome_sent']:
            self.tracer.log('WELCOME', 'First message detected, generating welcome')
            response = await self._generate_welcome_message()
            self.state['welcome_sent'] = True
            self.state['message_count'] = 1
            self._persist_state()

            # v1.5: Get intelligence citations (will be empty for welcome, but consistent API)
            intelligence_citations = self.tracer.get_current_response_intelligence()

            return {
                'response': response,
                'facts_extracted': [],
                'phase': self.state['current_phase'],
                'layer': self.state['current_layer'],
                'progress': f'{self.state["facts_collected"]}/105 facts',
                'debug_traces': self.tracer.get_traces(),
                'citations': intelligence_citations  # v1.5: Consistent API
            }

        # Add user message to history
        self.state['conversation_history'].append({
            'role': 'user',
            'content': message,
            'timestamp': datetime.utcnow().isoformat()
        })
        self.state['message_count'] += 1

        self.tracer.log('STATE', f'Message count: {self.state["message_count"]}')

        # STEP 1: Extract facts from message
        self.tracer.log('FACT', 'Extracting facts from user message')
        facts = await self._extract_facts(message)
        self.tracer.log('FACT', f'Extracted {len(facts)} facts')

        # STEP 2: Store facts in database
        self.tracer.log('DB', f'Storing {len(facts)} facts to vital_facts table')
        await self._store_facts(facts)

        # Update facts count
        self.state['facts_collected'] += len(facts)
        self.tracer.log('STATE', f'Total facts collected: {self.state["facts_collected"]}/105')

        # STEP 3: Check for phase transition
        should_transition, next_phase = self.phase_manager.should_transition(
            self.state['current_phase'],
            self.state['current_layer'],
            self.state['facts_collected'],
            self.tracer
        )

        if should_transition:
            self.tracer.log('PHASE', f'TRANSITIONING: Phase {self.state["current_phase"]} → Phase {next_phase}')
            self.state['current_phase'] = next_phase
            self.state['current_layer'] = self.phase_manager.PHASE_CONFIGS[next_phase]['layers'][0]
        else:
            # Advance layer within phase
            new_layer = self.phase_manager.advance_layer(
                self.state['current_phase'],
                self.state['current_layer']
            )
            if new_layer != self.state['current_layer']:
                self.tracer.log('PHASE', f'Advancing layer: {self.state["current_layer"]} → {new_layer}')
                self.state['current_layer'] = new_layer

        # STEP 4: Generate next question
        self.tracer.log('QUESTION', f'Generating question for Phase {self.state["current_phase"]}, Layer {self.state["current_layer"]}')
        response_text = await self._generate_response()

        # Add assistant response to history
        self.state['conversation_history'].append({
            'role': 'assistant',
            'content': response_text,
            'timestamp': datetime.utcnow().isoformat()
        })

        # Persist state
        self._persist_state()

        # v1.5: Get intelligence citations for this response
        intelligence_citations = self.tracer.get_current_response_intelligence()

        return {
            'response': response_text,
            'facts_extracted': [f.get('value', '') for f in facts],
            'phase': self.state['current_phase'],
            'layer': self.state['current_layer'],
            'progress': f'{self.state["facts_collected"]}/105 facts',
            'debug_traces': self.tracer.get_traces(),
            'citations': intelligence_citations  # v1.5: Intelligence operations used
        }

    async def _generate_welcome_message(self) -> str:
        """Generate welcome message for new session"""
        self.tracer.log('WELCOME', 'Generating welcome message')

        welcome = f"""Hi! I'm your IvyLevel Assessment Coach. 👋

Over the next hour, I'll get to know you through a structured conversation with **4 phases**:

**Phase 1 - Discovery (15 min):** Your background, interests, and context
**Phase 2 - Narrative (20 min):** Your unique story and what drives you
**Phase 3 - Strategy (15 min):** Assessing your current profile
**Phase 4 - Action Plan (10 min):** Next steps and your roadmap

We'll collect about **105 key facts** to build your IvyScore and personalized college strategy.

Ready to begin? Let's start with: **What grade are you currently in?**"""

        self.tracer.log('WELCOME', '✓ Welcome message generated')
        return welcome

    async def _extract_facts(self, message: str) -> List[Dict]:
        """Extract facts using Claude API"""
        self.tracer.log('INTEL', 'Executing TYPE-002: Fact Extraction')
        self.tracer.log('LLM', 'Calling Claude API for fact extraction')

        try:
            prompt = f"""Extract ALL facts from this student message.

Student message: "{message}"

For each fact, provide:
- category: One of ['profile', 'activities', 'context', 'interests', 'psychology']
- tier: Priority (1=highest, 5=lowest)
- fact_type: Specific type
- value: The fact
- confidence: 0.0-1.0
- evidence: Exact quote

TIER RULES:
- Tier 1: Core profile (GPA, test scores, grade level)
- Tier 2: Major activities, leadership roles
- Tier 3: Supporting details, interests
- Tier 4: Context, background
- Tier 5: Soft facts, motivations

Respond with ONLY JSON array - no other text:
[
  {{
    "category": "profile",
    "tier": 1,
    "fact_type": "grade_level",
    "value": "11th grade",
    "confidence": 0.95,
    "evidence": "I'm in 11th grade"
  }}
]

Extract now:"""

            response = claude_client.chat(
                model="claude-sonnet-4-20250514",
                max_tokens=2000,
                messages=[{'role': 'user', 'content': prompt}]
            )

            self.tracer.log('LLM', f'Response received: {len(response.text)} chars')

            # Parse JSON response
            self.tracer.log('LLM', 'Parsing JSON fact extraction')
            response_text = response.text.strip()

            # Remove markdown code blocks if present
            response_text = re.sub(r'```json\n?', '', response_text)
            response_text = re.sub(r'```\n?', '', response_text)

            facts = json.loads(response_text)

            self.tracer.log('FACT', f'Parsed {len(facts)} facts from LLM response')
            for i, fact in enumerate(facts):
                self.tracer.log('FACT', f'Fact {i+1}: {fact.get("category")}.{fact.get("fact_type")} = {fact.get("value", "")[:50]}')

            self.tracer.log('INTEL', f'✓ TYPE-002 execution complete')

            return facts

        except Exception as e:
            self.tracer.log('INTEL', f'✗ TYPE-002 failed: {e}')
            self.tracer.log('LLM', f'Error: {e}')
            return []

    async def _store_facts(self, facts: List[Dict]):
        """Store facts in vital_facts table"""
        for fact in facts:
            try:
                cur = self.db_conn.cursor()
                cur.execute("""
                    INSERT INTO vital_facts (
                        student_id, kind, value, confidence, tier, created_ts
                    ) VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                """, (
                    self.student_id,
                    f"{fact.get('category', 'unknown')}_{fact.get('fact_type', 'general')}",
                    fact.get('value', ''),
                    fact.get('confidence', 0.5),
                    fact.get('tier', 5)
                ))
                cur.close()
                self.tracer.log('DB', f'✓ INSERT fact: {fact.get("value", "")[:50]}')
            except Exception as e:
                self.tracer.log('DB', f'✗ Failed to insert fact: {e}')

        self.db_conn.commit()
        self.tracer.log('DB', f'✓ Committed {len(facts)} facts')

    async def _generate_response(self) -> str:
        """Generate contextual response using Claude API"""
        self.tracer.log('INTEL', 'Executing TYPE-080: Adaptive Question Generation')

        phase_name = self.phase_manager.get_phase_name(self.state['current_phase'])
        layer_name = self.phase_manager.get_layer_name(self.state['current_layer'])

        self.tracer.log('QUESTION', f'Context: Phase {self.state["current_phase"]} ({phase_name}), Layer {self.state["current_layer"]} ({layer_name})')

        # Build system prompt and conversation history for LLM
        self.tracer.log('LLM', f'Building message history: {len(self.state["conversation_history"])} messages')
        system_prompt, messages = self._build_message_history()

        self.tracer.log('LLM', f'Calling Claude API with system prompt + {len(messages)} messages')

        try:
            response = claude_client.chat(
                model="claude-sonnet-4-20250514",
                max_tokens=1000,
                system=system_prompt,  # ✅ System prompt as top-level parameter
                messages=messages      # ✅ Only user/assistant messages
            )

            response_text = response.text
            self.tracer.log('LLM', f'Response received: {len(response_text)} chars')

            # Track question if it's a question
            if '?' in response_text:
                self.question_tracker.add_question(response_text)
                self.state['questions_asked'].append(response_text)
                self.tracer.log('QUESTION', f'Tracked new question (total: {len(self.state["questions_asked"])})')

            self.tracer.log('INTEL', '✓ TYPE-080 execution complete')

            return response_text

        except Exception as e:
            self.tracer.log('INTEL', f'✗ TYPE-080 failed: {e}')
            self.tracer.log('LLM', f'Error: {e}')
            return "I'm having trouble generating a response. Can you tell me more about yourself?"

    def _build_message_history(self) -> Tuple[str, List[Dict]]:
        """Build system prompt and conversation history for LLM context

        Returns:
            (system_prompt, messages) - Separated for correct Anthropic API format
        """

        phase_name = self.phase_manager.get_phase_name(self.state['current_phase'])
        layer_name = self.phase_manager.get_layer_name(self.state['current_layer'])

        # Base system prompt (generic)
        base_prompt = f"""You are Coach Jenny, an experienced college admissions coach conducting an assessment.

CURRENT ASSESSMENT STATE:
- Phase: {self.state['current_phase']}/4 ({phase_name})
- Layer: {self.state['current_layer']}/27 ({layer_name})
- Facts collected: {self.state['facts_collected']}/105
- Message count: {self.state['message_count']}

YOUR TASK:
Generate ONE specific question for Layer {self.state['current_layer']} ({layer_name}) that:
1. Fits the current phase focus ({phase_name})
2. Builds on previous conversation naturally
3. Extracts new facts (not already discussed)
4. Feels conversational, not interrogative

LAYER FOCUS:
{layer_name}

STYLE GUIDELINES:
- Be warm and encouraging
- Ask one clear question at a time
- Reference what student shared previously
- Don't repeat questions from earlier in conversation
- Keep questions specific to current layer

Generate your response now:"""

        # Enhance with real intelligence (v1.5: with tracer for intelligence tracking)
        system_prompt = intelligence_integration.enhance_system_prompt(
            base_prompt=base_prompt,
            phase=self.state['current_phase'],
            layer=self.state['current_layer'],
            facts_collected=self.state['facts_collected'],
            tracer=self.tracer  # v1.5: Track all intelligence operations
        )

        # Build messages WITHOUT system role (only user/assistant)
        messages = []
        for msg in self.state['conversation_history']:
            messages.append({
                'role': msg['role'],
                'content': msg['content']
            })

        return system_prompt, messages


def get_or_create_agent(student_id: str, db_conn) -> AssessmentAgent:
    """Factory function to get assessment agent"""
    return AssessmentAgent(student_id, db_conn)
