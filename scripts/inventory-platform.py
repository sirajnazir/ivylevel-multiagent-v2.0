#!/usr/bin/env python3
"""
Platform Implementation Inventory

Generates detailed report of:
- All files that exist
- File sizes and line counts
- Implementation status
- Feature completion
"""

import os
import json
from pathlib import Path
from collections import defaultdict

def count_lines(filepath):
    """Count non-empty, non-comment lines"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            code_lines = [l for l in lines if l.strip() and not l.strip().startswith('#')]
            return len(lines), len(code_lines)
    except:
        return 0, 0

def analyze_directory(root_path, name):
    """Analyze a directory tree"""
    root = Path(root_path)

    inventory = {
        'name': name,
        'total_files': 0,
        'total_lines': 0,
        'total_code_lines': 0,
        'files_by_type': defaultdict(list),
        'directories': {}
    }

    for item in root.rglob('*'):
        if item.is_file():
            # Skip unwanted files
            if any(x in str(item) for x in ['__pycache__', 'node_modules', '.next', '.git', 'venv']):
                continue

            rel_path = item.relative_to(root)
            total, code = count_lines(item)
            size_kb = item.stat().st_size / 1024

            file_info = {
                'path': str(rel_path),
                'size_kb': round(size_kb, 2),
                'total_lines': total,
                'code_lines': code,
                'extension': item.suffix
            }

            inventory['total_files'] += 1
            inventory['total_lines'] += total
            inventory['total_code_lines'] += code
            inventory['files_by_type'][item.suffix].append(file_info)

            # Group by directory
            dir_name = str(rel_path.parent)
            if dir_name not in inventory['directories']:
                inventory['directories'][dir_name] = []
            inventory['directories'][dir_name].append(file_info)

    return inventory

def main():
    project_root = Path(__file__).parent.parent

    print("Analyzing platform implementation...")

    # Analyze backend
    backend_inv = analyze_directory(project_root / 'backend', 'Backend')

    # Analyze frontend
    frontend_inv = analyze_directory(project_root / 'frontend', 'Frontend')

    # Save detailed JSON
    report = {
        'backend': backend_inv,
        'frontend': frontend_inv,
        'summary': {
            'backend_files': backend_inv['total_files'],
            'backend_lines': backend_inv['total_code_lines'],
            'frontend_files': frontend_inv['total_files'],
            'frontend_lines': frontend_inv['total_code_lines'],
            'total_files': backend_inv['total_files'] + frontend_inv['total_files'],
            'total_lines': backend_inv['total_code_lines'] + frontend_inv['total_code_lines']
        }
    }

    output_file = project_root / 'PLATFORM_INVENTORY.json'
    with open(output_file, 'w') as f:
        json.dump(report, f, indent=2)

    print(f"✅ Inventory saved to: {output_file}")
    print(f"\nSummary:")
    print(f"  Backend: {backend_inv['total_files']} files, {backend_inv['total_code_lines']:,} lines of code")
    print(f"  Frontend: {frontend_inv['total_files']} files, {frontend_inv['total_code_lines']:,} lines of code")
    print(f"  Total: {report['summary']['total_files']} files, {report['summary']['total_lines']:,} lines of code")

if __name__ == "__main__":
    main()
