"""Base class for all intelligence types"""

from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseIntelligenceType(ABC):
    """Base class for intelligence types

    All intelligence types (TYPE-001 through TYPE-086) inherit from this.
    """

    def __init__(self, type_code: str, name: str, description: str):
        self.type_code = type_code
        self.name = name
        self.description = description

    @abstractmethod
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the intelligence type logic

        Args:
            input_data: Input parameters specific to this type

        Returns:
            Output data specific to this type
        """
        pass

    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Validate input data (override in subclass if needed)"""
        return True

    def get_info(self) -> Dict[str, str]:
        """Get intelligence type information"""
        return {
            "type_code": self.type_code,
            "name": self.name,
            "description": self.description
        }
