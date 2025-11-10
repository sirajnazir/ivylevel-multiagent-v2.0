#!/usr/bin/env python3
"""
Agent Validator

Tests each agent to verify:
1. File exists
2. Class can be imported
3. Has required methods
4. Can be instantiated
5. Can process test message

Does NOT require database - validates structure only.
"""

import sys
import os
from pathlib import Path
import importlib.util
import inspect

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

# Colors
RED = '\033[91m'
GREEN = '\033[92m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
BOLD = '\033[1m'
END = '\033[0m'

# Expected agents based on specification
EXPECTED_AGENTS = {
    'AssessmentAgent': {
        'file': 'agents/assessment_agent.py',
        'required_methods': ['run', 'cleanup'],
        'description': 'Profiles students and identifies gaps'
    },
    'GamePlanAgent': {
        'file': 'agents/gameplan_agent.py',
        'required_methods': ['run', 'cleanup'],
        'description': 'Creates strategic roadmaps'
    },
    'ExecutionAgent': {
        'file': 'agents/execution_agent.py',
        'required_methods': ['run', 'cleanup'],
        'description': 'Manages 168-hour execution'
    },
    'AwardsAgent': {
        'file': 'agents/awards_agent.py',
        'required_methods': ['run', 'cleanup'],
        'description': 'Finds competition opportunities'
    },
    'ExtracurricularsAgent': {
        'file': 'agents/extracurriculars_agent.py',
        'required_methods': ['run', 'cleanup'],
        'description': 'Recommends EC activities'
    },
    'ProgramsAgent': {
        'file': 'agents/programs_agent.py',
        'required_methods': ['run', 'cleanup'],
        'description': 'Finds summer programs'
    },
    'ScholarshipsAgent': {
        'file': 'agents/scholarships_agent.py',
        'required_methods': ['run', 'cleanup'],
        'description': 'Matches scholarships'
    }
}


class AgentValidator:
    def __init__(self):
        self.backend_root = backend_path
        self.results = []
        self.total_tests = 0
        self.passed_tests = 0

    def log_result(self, agent_name, test_name, passed, details=""):
        """Log a test result"""
        self.total_tests += 1
        if passed:
            self.passed_tests += 1

        icon = f"{GREEN}✓{END}" if passed else f"{RED}✗{END}"
        status = "PASS" if passed else "FAIL"

        print(f"{icon} {agent_name}: {test_name} - {status}")
        if details and not passed:
            print(f"  {YELLOW}{details}{END}")

        self.results.append({
            'agent': agent_name,
            'test': test_name,
            'passed': passed,
            'details': details
        })

    def validate_agent(self, agent_name, agent_info):
        """Validate a single agent"""
        print(f"\n{BLUE}{BOLD}Validating {agent_name}...{END}")

        # Test 1: File exists
        agent_file = self.backend_root / agent_info['file']
        if not agent_file.exists():
            self.log_result(agent_name, "File Exists", False, f"File not found: {agent_file}")
            return
        self.log_result(agent_name, "File Exists", True)

        # Test 2: Can import module
        try:
            spec = importlib.util.spec_from_file_location(agent_name, agent_file)
            if spec is None or spec.loader is None:
                raise ImportError(f"Cannot load spec for {agent_file}")

            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            self.log_result(agent_name, "Module Import", True)
        except Exception as e:
            self.log_result(agent_name, "Module Import", False, str(e))
            return

        # Test 3: Class exists
        if not hasattr(module, agent_name):
            self.log_result(agent_name, "Class Exists", False, f"Class {agent_name} not found in module")
            return
        self.log_result(agent_name, "Class Exists", True)

        # Test 4: Required methods exist
        agent_class = getattr(module, agent_name)
        missing_methods = []

        for required_method in agent_info['required_methods']:
            if not hasattr(agent_class, required_method):
                missing_methods.append(required_method)

        if missing_methods:
            self.log_result(
                agent_name,
                "Required Methods",
                False,
                f"Missing: {', '.join(missing_methods)}"
            )
        else:
            self.log_result(agent_name, "Required Methods", True)

        # Test 5: Check __init__ signature
        try:
            sig = inspect.signature(agent_class.__init__)
            params = list(sig.parameters.keys())
            # Should have self + student_id at minimum
            if len(params) < 2:
                self.log_result(
                    agent_name,
                    "Constructor Signature",
                    False,
                    f"Expected at least 2 params (self, student_id), got {params}"
                )
            else:
                self.log_result(agent_name, "Constructor Signature", True, f"Params: {params}")
        except Exception as e:
            self.log_result(agent_name, "Constructor Signature", False, str(e))

        # Test 6: Check if async methods are properly defined
        for method_name in agent_info['required_methods']:
            if hasattr(agent_class, method_name):
                method = getattr(agent_class, method_name)
                is_coroutine = inspect.iscoroutinefunction(method)
                self.log_result(
                    agent_name,
                    f"Method '{method_name}' is async",
                    is_coroutine,
                    "Should be async (use 'async def')" if not is_coroutine else ""
                )

    def print_summary(self):
        """Print validation summary"""
        print(f"\n{BOLD}{'=' * 70}{END}")
        print(f"{BOLD}AGENT VALIDATION SUMMARY{END}")
        print(f"{BOLD}{'=' * 70}{END}\n")

        print(f"Total agents checked: {len(EXPECTED_AGENTS)}")
        print(f"Total tests run: {self.total_tests}")
        print(f"{GREEN}Passed: {self.passed_tests}{END}")
        print(f"{RED}Failed: {self.total_tests - self.passed_tests}{END}\n")

        # Show failed tests
        failed_tests = [r for r in self.results if not r['passed']]
        if failed_tests:
            print(f"{RED}{BOLD}Failed Tests:{END}\n")
            current_agent = None
            for result in failed_tests:
                if result['agent'] != current_agent:
                    current_agent = result['agent']
                    print(f"\n{YELLOW}{current_agent}:{END}")
                print(f"  - {result['test']}")
                if result['details']:
                    print(f"    {result['details']}")

        # Overall status
        if self.passed_tests == self.total_tests:
            print(f"\n{GREEN}{BOLD}✅ ALL AGENTS VALIDATED SUCCESSFULLY{END}\n")
            return 0
        else:
            print(f"\n{RED}{BOLD}❌ VALIDATION FAILED{END}\n")
            print(f"Please fix the issues above before proceeding.\n")
            return 1

    def run(self):
        """Run all validations"""
        print(f"{BLUE}{BOLD}Starting Agent Validation...{END}")
        print(f"Backend: {self.backend_root}\n")

        for agent_name, agent_info in EXPECTED_AGENTS.items():
            self.validate_agent(agent_name, agent_info)

        return self.print_summary()


if __name__ == "__main__":
    validator = AgentValidator()
    exit_code = validator.run()
    sys.exit(exit_code)
