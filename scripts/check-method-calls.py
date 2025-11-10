#!/usr/bin/env python3
"""
Quick Method Mismatch Checker

Searches for common method call patterns and checks if they exist.
Focuses on known problem areas:
- Memory system calls
- Agent method calls
- Database access patterns
"""

import os
import re
from pathlib import Path
from collections import defaultdict

# ANSI colors
RED = '\033[91m'
GREEN = '\033[92m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
BOLD = '\033[1m'
END = '\033[0m'

class MethodChecker:
    def __init__(self, project_root):
        self.project_root = Path(project_root)
        self.backend_root = self.project_root / "backend"
        self.issues = []

    def check_memory_calls(self):
        """Check for memory system method calls"""
        print(f"\n{BLUE}{BOLD}Checking Memory System Calls...{END}\n")

        # Known memory methods from WarmMemory
        warm_memory_methods = {
            'get_facts', 'get_all_facts', 'get_facts_by_tier',
            'get_facts_by_category', 'store_fact', 'get_fact_count'
        }

        # Search for memory calls in agents
        agent_files = list(self.backend_root.glob("agents/*.py"))

        for agent_file in agent_files:
            with open(agent_file, 'r') as f:
                content = f.read()
                lines = content.split('\n')

            # Look for memory.warm. or self.memory.warm. calls
            for i, line in enumerate(lines, 1):
                # Pattern: memory.warm.method_name or self.memory.warm.method_name
                matches = re.finditer(r'(?:self\.)?memory\.warm\.(\w+)', line)
                for match in matches:
                    method = match.group(1)
                    if method not in warm_memory_methods:
                        issue = {
                            'type': 'unknown_method',
                            'file': str(agent_file.relative_to(self.project_root)),
                            'line': i,
                            'class': 'WarmMemory',
                            'method': method,
                            'code': line.strip()
                        }
                        self.issues.append(issue)
                        print(f"{RED}❌ {agent_file.name}:{i}{END}")
                        print(f"   Unknown method: WarmMemory.{method}()")
                        print(f"   {YELLOW}{line.strip()}{END}\n")

    def check_agent_instantiation(self):
        """Check how agents are instantiated"""
        print(f"\n{BLUE}{BOLD}Checking Agent Instantiation...{END}\n")

        # Check API routers for agent instantiation
        router_files = list(self.backend_root.glob("api/routers/*.py"))

        for router_file in router_files:
            with open(router_file, 'r') as f:
                content = f.read()
                lines = content.split('\n')

            # Look for Agent( constructor calls
            for i, line in enumerate(lines, 1):
                # Pattern: SomeAgent(...) constructor
                if 'Agent(' in line and '=' in line:
                    # Extract the call
                    agent_match = re.search(r'(\w+Agent)\s*\(([^)]*)\)', line)
                    if agent_match:
                        agent_class = agent_match.group(1)
                        args = agent_match.group(2)

                        print(f"{BLUE}Found: {agent_class} in {router_file.name}:{i}{END}")
                        print(f"   Args: {args if args else '(none)'}")
                        print(f"   {line.strip()}\n")

    def check_common_patterns(self):
        """Check for common error patterns"""
        print(f"\n{BLUE}{BOLD}Checking Common Error Patterns...{END}\n")

        patterns = [
            (r'\.get_facts\(\)', 'Calling get_facts() - check parameters'),
            (r'await\s+(\w+)\.(\w+)\(', 'Async method call - verify method exists'),
        ]

        python_files = list(self.backend_root.rglob("*.py"))

        for pattern, description in patterns:
            found_count = 0
            for py_file in python_files:
                if '__pycache__' in str(py_file):
                    continue

                with open(py_file, 'r') as f:
                    content = f.read()

                matches = re.finditer(pattern, content)
                for match in matches:
                    found_count += 1

            if found_count > 0:
                print(f"{GREEN}✓{END} {description}: {found_count} occurrences")

    def check_database_calls(self):
        """Check database session usage"""
        print(f"\n{BLUE}{BOLD}Checking Database Calls...{END}\n")

        # Look for db.query, db.add, db.commit patterns
        python_files = list(self.backend_root.rglob("*.py"))

        db_methods = set()
        for py_file in python_files:
            if '__pycache__' in str(py_file):
                continue

            with open(py_file, 'r') as f:
                content = f.read()

            # Find db.method_name patterns
            matches = re.finditer(r'\bdb\.(\w+)\(', content)
            for match in matches:
                db_methods.add(match.group(1))

        print(f"Database methods used: {', '.join(sorted(db_methods))}")

    def print_summary(self):
        """Print summary of findings"""
        print(f"\n{BOLD}{'=' * 70}{END}")
        print(f"{BOLD}SUMMARY{END}")
        print(f"{BOLD}{'=' * 70}{END}\n")

        if not self.issues:
            print(f"{GREEN}✅ No critical issues found!{END}\n")
            print("Note: This is a quick check. Run full AST analysis for comprehensive validation.\n")
            return 0
        else:
            print(f"{RED}Found {len(self.issues)} potential issues{END}\n")

            # Group by type
            by_type = defaultdict(list)
            for issue in self.issues:
                by_type[issue['type']].append(issue)

            for issue_type, issues in by_type.items():
                print(f"\n{YELLOW}{issue_type}: {len(issues)} issues{END}")
                for issue in issues[:3]:  # Show first 3
                    print(f"  - {issue['file']}:{issue['line']} - {issue.get('method', 'N/A')}")
                if len(issues) > 3:
                    print(f"  ... and {len(issues) - 3} more")

            return 1

    def run(self):
        """Run all checks"""
        print(f"{BLUE}{BOLD}Starting Method Call Analysis...{END}")
        print(f"Project: {self.project_root}\n")

        self.check_memory_calls()
        self.check_agent_instantiation()
        self.check_database_calls()
        self.check_common_patterns()

        return self.print_summary()


if __name__ == "__main__":
    project_root = Path(__file__).parent.parent
    checker = MethodChecker(project_root)
    exit_code = checker.run()
    exit(exit_code)
