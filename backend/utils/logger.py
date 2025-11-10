"""Comprehensive logging system with intelligence tracking

This logger proves that intelligence types are being used.
Every fact extraction, gap analysis, and phase transition is logged.
"""

import logging
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

class IntelligenceLogger:
    """Logger that tracks all intelligence type executions"""

    def __init__(self):
        # Get the backend directory (parent of utils)
        backend_dir = Path(__file__).parent.parent
        self.log_dir = backend_dir / "logs"
        self.log_dir.mkdir(parents=True, exist_ok=True)

        # Create subdirectories
        (self.log_dir / "intelligence").mkdir(exist_ok=True)
        (self.log_dir / "agents").mkdir(exist_ok=True)
        (self.log_dir / "memory").mkdir(exist_ok=True)
        (self.log_dir / "validation").mkdir(exist_ok=True)
        (self.log_dir / "conversations").mkdir(exist_ok=True)

        self.setup_logging()

    def setup_logging(self):
        """Setup Python logging"""
        logging.basicConfig(
            level=logging.DEBUG,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_dir / "system.log"),
                logging.StreamHandler()
            ]
        )

        self.intelligence_logger = logging.getLogger("intelligence")
        self.agent_logger = logging.getLogger("agent")
        self.memory_logger = logging.getLogger("memory")
        self.validation_logger = logging.getLogger("validation")

    def log_intelligence_execution(
        self,
        type_code: str,
        input_data: Dict[str, Any],
        output_data: Dict[str, Any],
        execution_time: float,
        student_id: str
    ):
        """Log intelligence type execution"""
        timestamp = datetime.now().isoformat()

        log_entry = {
            "timestamp": timestamp,
            "student_id": student_id,
            "type_code": type_code,
            "execution_time_ms": execution_time * 1000,
            "input": input_data,
            "output": output_data
        }

        # Write to file
        log_file = self.log_dir / "intelligence" / f"{type_code}_{timestamp.split('T')[0]}.jsonl"
        with open(log_file, "a") as f:
            f.write(json.dumps(log_entry) + "\n")

        self.intelligence_logger.info(
            f"{type_code} executed in {execution_time*1000:.2f}ms for {student_id}"
        )

    def log_fact_extraction(
        self,
        student_id: str,
        message: str,
        facts_extracted: List[Dict[str, Any]],
        extraction_time: float
    ):
        """Log fact extraction"""
        timestamp = datetime.now().isoformat()

        log_entry = {
            "timestamp": timestamp,
            "student_id": student_id,
            "message": message,
            "facts_count": len(facts_extracted),
            "facts": facts_extracted,
            "extraction_time_ms": extraction_time * 1000
        }

        log_file = self.log_dir / "intelligence" / f"fact_extraction_{timestamp.split('T')[0]}.jsonl"
        with open(log_file, "a") as f:
            f.write(json.dumps(log_entry) + "\n")

        self.intelligence_logger.info(f"Extracted {len(facts_extracted)} facts")
        for fact in facts_extracted:
            self.intelligence_logger.debug(
                f"  - {fact['category']}.{fact['fact_type']}: {fact['value']}"
            )

    def log_database_write(
        self,
        table: str,
        operation: str,
        data: Dict[str, Any],
        success: bool
    ):
        """Log database operations"""
        timestamp = datetime.now().isoformat()

        log_entry = {
            "timestamp": timestamp,
            "table": table,
            "operation": operation,
            "data": data,
            "success": success
        }

        log_file = self.log_dir / "memory" / f"database_{timestamp.split('T')[0]}.jsonl"
        with open(log_file, "a") as f:
            f.write(json.dumps(log_entry) + "\n")

        status = "✅" if success else "❌"
        self.memory_logger.info(f"{status} {operation} to {table}")

    def log_validation_result(
        self,
        test_name: str,
        expected: Any,
        actual: Any,
        passed: bool,
        details: str = ""
    ):
        """Log test validation"""
        timestamp = datetime.now().isoformat()

        log_entry = {
            "timestamp": timestamp,
            "test_name": test_name,
            "expected": str(expected),
            "actual": str(actual),
            "passed": passed,
            "details": details
        }

        log_file = self.log_dir / "validation" / f"tests_{timestamp.split('T')[0]}.jsonl"
        with open(log_file, "a") as f:
            f.write(json.dumps(log_entry) + "\n")

        status = "✅ PASS" if passed else "❌ FAIL"
        self.validation_logger.info(
            f"{status}: {test_name} - Expected: {expected}, Actual: {actual}"
        )

# Global instance
intelligence_logger = IntelligenceLogger()
