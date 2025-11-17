"""
Test V2 Agent API Routes
Tests the universal v2 endpoints for all 7 agents
"""
import pytest
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


class TestV2AgentEndpoints:
    """Test v2 agent API endpoints"""

    def test_v2_health_check(self):
        """Test v2 health endpoint"""
        response = client.get("/api/agents/v2/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["version"] == "v2.0"
        assert len(data["agents"]) == 7

    def test_assessment_metadata(self):
        """Test assessment agent metadata"""
        response = client.get("/api/agents/v2/assessment/metadata")
        assert response.status_code == 200
        data = response.json()
        assert data["agent_type"] == "assessment"
        assert len(data["intelligence_types"]) == 13  # 7 universal + 6 domain
        assert "foundation" in data["phases"]

    def test_gameplan_metadata(self):
        """Test gameplan agent metadata"""
        response = client.get("/api/agents/v2/gameplan/metadata")
        assert response.status_code == 200
        data = response.json()
        assert data["agent_type"] == "gameplan"
        assert len(data["intelligence_types"]) == 13
        assert "discovery" in data["phases"]

    def test_execution_metadata(self):
        """Test execution agent metadata"""
        response = client.get("/api/agents/v2/execution/metadata")
        assert response.status_code == 200
        data = response.json()
        assert data["agent_type"] == "execution"
        assert len(data["intelligence_types"]) == 13
        assert "planning" in data["phases"]

    def test_awards_metadata(self):
        """Test awards agent metadata"""
        response = client.get("/api/agents/v2/awards/metadata")
        assert response.status_code == 200
        data = response.json()
        assert data["agent_type"] == "awards"
        assert len(data["intelligence_types"]) == 13
        assert "strategy" in data["phases"]

    def test_extracurriculars_metadata(self):
        """Test extracurriculars agent metadata"""
        response = client.get("/api/agents/v2/extracurriculars/metadata")
        assert response.status_code == 200
        data = response.json()
        assert data["agent_type"] == "extracurriculars"
        assert len(data["intelligence_types"]) == 13
        assert "leadership" in data["phases"]

    def test_programs_metadata(self):
        """Test programs agent metadata"""
        response = client.get("/api/agents/v2/programs/metadata")
        assert response.status_code == 200
        data = response.json()
        assert data["agent_type"] == "programs"
        assert len(data["intelligence_types"]) == 13
        assert "application" in data["phases"]

    def test_scholarships_metadata(self):
        """Test scholarships agent metadata"""
        response = client.get("/api/agents/v2/scholarships/metadata")
        assert response.status_code == 200
        data = response.json()
        assert data["agent_type"] == "scholarships"
        assert len(data["intelligence_types"]) == 13
        assert "tracking" in data["phases"]

    def test_invalid_agent_type(self):
        """Test invalid agent type returns 404"""
        response = client.get("/api/agents/v2/invalid/metadata")
        assert response.status_code == 404

    def test_chat_requires_all_fields(self):
        """Test chat endpoint validates required fields"""
        response = client.post("/api/agents/v2/chat", json={
            "agent_type": "assessment",
            "student_id": "test-123"
            # Missing 'message' field
        })
        assert response.status_code == 422  # Validation error

    def test_assessment_chat_welcome(self):
        """Test assessment agent chat with empty message (welcome)"""
        response = client.post("/api/agents/v2/chat", json={
            "agent_type": "assessment",
            "student_id": "test-student-001",
            "message": "",
            "student_name": "Test"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["agent_type"] == "assessment"
        assert data["student_id"] == "test-student-001"
        assert len(data["response"]) > 0  # Should have welcome message

    def test_gameplan_chat_welcome(self):
        """Test gameplan agent chat"""
        response = client.post("/api/agents/v2/chat", json={
            "agent_type": "gameplan",
            "student_id": "test-student-002",
            "message": "",
            "student_name": "Test"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["agent_type"] == "gameplan"

    def test_execution_chat_welcome(self):
        """Test execution agent chat"""
        response = client.post("/api/agents/v2/chat", json={
            "agent_type": "execution",
            "student_id": "test-student-003",
            "message": "",
            "student_name": "Test"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["agent_type"] == "execution"

    def test_awards_chat_welcome(self):
        """Test awards agent chat"""
        response = client.post("/api/agents/v2/chat", json={
            "agent_type": "awards",
            "student_id": "test-student-004",
            "message": "",
            "student_name": "Test"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["agent_type"] == "awards"

    def test_extracurriculars_chat_welcome(self):
        """Test extracurriculars agent chat"""
        response = client.post("/api/agents/v2/chat", json={
            "agent_type": "extracurriculars",
            "student_id": "test-student-005",
            "message": "",
            "student_name": "Test"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["agent_type"] == "extracurriculars"

    def test_programs_chat_welcome(self):
        """Test programs agent chat"""
        response = client.post("/api/agents/v2/chat", json={
            "agent_type": "programs",
            "student_id": "test-student-006",
            "message": "",
            "student_name": "Test"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["agent_type"] == "programs"

    def test_scholarships_chat_welcome(self):
        """Test scholarships agent chat"""
        response = client.post("/api/agents/v2/chat", json={
            "agent_type": "scholarships",
            "student_id": "test-student-007",
            "message": "",
            "student_name": "Test"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["agent_type"] == "scholarships"

    def test_agent_status(self):
        """Test agent status endpoint"""
        # First send a message to initialize the agent
        client.post("/api/agents/v2/chat", json={
            "agent_type": "assessment",
            "student_id": "test-student-status",
            "message": "",
            "student_name": "Test"
        })

        # Then get status
        response = client.get("/api/agents/v2/assessment/status/test-student-status")
        assert response.status_code == 200
        data = response.json()
        assert data["agent_type"] == "assessment"
        assert data["student_id"] == "test-student-status"
        assert "current_phase" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
