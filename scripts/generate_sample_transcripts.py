"""
Generate sample test transcripts for immediate testing
Uses mock data when real transcripts aren't available
"""

import json
from pathlib import Path

def create_sample_assessment_transcript():
    """Create sample assessment transcript"""
    return {
        "transcript_id": "TRANS-ASSESS-001",
        "agent": "assessment",
        "student": {
            "id": "STU-TEST-001",
            "name": "Alex",
            "archetype": "Late Starter",
            "grade": "11th"
        },
        "coach": {
            "name": "Jenny Duan (simulated)",
            "coaching_session": "Week 1 - Initial Assessment"
        },
        "conversation": [
            {
                "turn": 1,
                "speaker": "coach",
                "message": "Hi Alex! I'm so glad you're here. Tell me a bit about yourself - what grade are you in, and what brings you to college coaching today?",
                "coaching_techniques": ["warm_opening", "open_ended_question"],
                "intelligence_types_used": ["TYPE-010", "TYPE-080"]
            },
            {
                "turn": 2,
                "speaker": "student",
                "message": "Hi! I'm in 11th grade. Honestly, I'm kind of behind. I didn't really think about college until recently, and now I'm worried I don't have enough on my resume. My GPA is okay - 3.7 - but I don't have any leadership positions or major awards.",
                "facts_revealed": [
                    {"fact": "grade", "value": "11th"},
                    {"fact": "gpa", "value": "3.7"},
                    {"fact": "leadership", "value": "none"},
                    {"fact": "awards", "value": "none"},
                    {"fact": "anxiety_level", "value": "high"}
                ]
            },
            {
                "turn": 3,
                "speaker": "coach",
                "message": "First of all, I want you to know that you're NOT behind. A 3.7 GPA is solid, and the fact that you're thinking about this now in 11th grade gives us plenty of time. You'd be surprised how many successful students start exactly where you are. The key is what we do from here. Let's focus on building a strong profile over the next year. Tell me - what are you actually interested in? What gets you excited?",
                "coaching_techniques": ["reframing", "validation", "tension_relief", "curiosity_deepening"],
                "intelligence_types_used": ["TYPE-010", "TYPE-012", "TYPE-084"],
                "fidelity_score": 0.92
            },
            {
                "turn": 4,
                "speaker": "student",
                "message": "I really love coding! I taught myself Python and I've made a few small projects. But I don't know if that's enough for colleges.",
                "facts_revealed": [
                    {"fact": "interest_primary", "value": "coding/computer science"},
                    {"fact": "skill_python", "value": True},
                    {"fact": "projects_count", "value": "few"},
                    {"fact": "self_doubt", "value": "high"}
                ]
            },
            {
                "turn": 5,
                "speaker": "coach",
                "message": "Coding is PERFECT! And self-teaching Python shows initiative - that's exactly what colleges look for. Now we have a clear direction: we're going to build your profile around computer science. Over the next year, we'll turn those 'few small projects' into a portfolio that tells a compelling story. We'll also find you some competitions and opportunities to showcase your skills. Sound good?",
                "coaching_techniques": ["enthusiasm", "validation", "roadmap_preview", "confidence_building"],
                "intelligence_types_used": ["TYPE-011", "TYPE-020", "TYPE-081"],
                "fidelity_score": 0.90
            }
        ],
        "session_outcome": {
            "facts_extracted": 8,
            "student_engagement": "high",
            "trust_established": True,
            "next_steps_clear": True
        },
        "ground_truth": {
            "expected_facts": [
                "grade: 11th",
                "gpa: 3.7",
                "interest: computer science/coding",
                "skill: Python",
                "anxiety: high",
                "leadership: none",
                "awards: none"
            ],
            "expected_techniques": ["validation", "reframing", "curiosity_deepening", "confidence_building"],
            "expected_fidelity": 0.91
        }
    }


def generate_all_sample_transcripts():
    """Generate sample transcripts for all agents"""
    output_dir = Path("data/test-transcripts")

    # Assessment
    assessment_dir = output_dir / "assessment"
    assessment_dir.mkdir(parents=True, exist_ok=True)

    with open(assessment_dir / "transcript-001-alex.json", 'w') as f:
        json.dump(create_sample_assessment_transcript(), f, indent=2)

    print("✅ Generated sample test transcripts")
    print(f"   Location: {output_dir}")
    print(f"   Count: 1 (Assessment)")
    print("\n   To generate more transcripts, use:")
    print("   python backend/tests/validation/generate_test_transcripts.py")


if __name__ == "__main__":
    generate_all_sample_transcripts()
