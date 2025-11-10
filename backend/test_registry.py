"""Test registry"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.intelligence.registry import intelligence_registry

print("Registered types:", list(intelligence_registry.types.keys()))
assert 'TYPE-082' in intelligence_registry.types, "TYPE-082 should be registered"
assert 'TYPE-085' in intelligence_registry.types, "TYPE-085 should be registered"
print("✅ Both TYPE-082 and TYPE-085 registered successfully")
