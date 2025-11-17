"""
Safe Attribute Access Utilities for Defensive Programming

This module provides utilities for safely accessing object attributes and building
dictionaries from objects without risking AttributeErrors crashing the application.

Key Features:
- Graceful degradation when attributes don't exist
- Support for nested attribute access (dot notation)
- Default value support
- Comprehensive logging for debugging

Author: IvyLevel Engineering
Version: 2.5.4
Date: 2025-11-16
"""

from typing import Any, Optional, Dict, List
import logging

logger = logging.getLogger(__name__)


def safe_get(obj: Any, path: str, default: Any = None) -> Any:
    """
    Safely get nested attributes with dot notation

    Prevents AttributeErrors from crashing the application by returning
    a default value when the attribute path doesn't exist.

    Examples:
        >>> safe_get(type_080, 'name', 'Unknown')
        'Diagnostic Profile Assessment'

        >>> safe_get(type_080, 'components.framework.name', 'Default Framework')
        '4-Phase Assessment Framework'

        >>> safe_get(type_080, 'coaching_fidelity_score', 0.0)
        0.9

        >>> safe_get(type_080, 'non_existent_field', 'fallback')
        'fallback'

    Args:
        obj: Object to access attributes from
        path: Dot-separated path to attribute (e.g., 'name' or 'components.framework.name')
        default: Default value to return if path doesn't exist

    Returns:
        Attribute value if found, otherwise default value
    """
    try:
        parts = path.split('.')
        result = obj

        for part in parts:
            # Try as object attribute
            if hasattr(result, part):
                result = getattr(result, part)
            # Try as dictionary key
            elif isinstance(result, dict) and part in result:
                result = result[part]
            else:
                logger.debug(
                    f"[SAFE_ACCESS] Path '{path}' not found on {type(obj).__name__} "
                    f"(failed at '{part}')"
                )
                return default

        # Return result if not None, otherwise default
        return result if result is not None else default

    except Exception as e:
        logger.warning(
            f"[SAFE_ACCESS] Error accessing '{path}' on {type(obj).__name__}: {e}"
        )
        return default


def safe_build_dict(
    obj: Any,
    mapping: Dict[str, str],
    defaults: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Build dictionary from object attributes safely

    Uses safe_get internally to prevent AttributeErrors. Ideal for building
    response dictionaries or metadata from database objects.

    Example:
        >>> safe_build_dict(
        ...     type_080,
        ...     {
        ...         'name': 'name',
        ...         'description': 'description',
        ...         'fidelity': 'coaching_fidelity_score',
        ...         'framework': 'components.framework.name'
        ...     },
        ...     defaults={
        ...         'fidelity': 0.0,
        ...         'framework': 'Unknown'
        ...     }
        ... )
        {
            'name': 'Diagnostic Profile Assessment',
            'description': '...',
            'fidelity': 0.9,
            'framework': '4-Phase Assessment Framework'
        }

    Args:
        obj: Source object to extract attributes from
        mapping: Dict mapping result keys to attribute paths
        defaults: Optional dict of default values per key

    Returns:
        Dictionary with extracted values (or defaults)
    """
    defaults = defaults or {}
    result = {}

    for key, path in mapping.items():
        result[key] = safe_get(obj, path, defaults.get(key))

    return result


def safe_list_get(
    items: List[Any],
    index: int,
    default: Any = None
) -> Any:
    """
    Safely get item from list by index

    Example:
        >>> safe_list_get([1, 2, 3], 0)
        1
        >>> safe_list_get([1, 2, 3], 10, 'default')
        'default'

    Args:
        items: List to access
        index: Index to retrieve
        default: Default value if index out of range

    Returns:
        Item at index or default
    """
    try:
        return items[index] if 0 <= index < len(items) else default
    except (TypeError, IndexError):
        return default


def safe_dict_get(
    data: Dict[str, Any],
    key: str,
    default: Any = None
) -> Any:
    """
    Safely get value from dictionary (similar to dict.get but with logging)

    Example:
        >>> safe_dict_get({'name': 'Test'}, 'name', 'Unknown')
        'Test'
        >>> safe_dict_get({'name': 'Test'}, 'missing', 'Unknown')
        'Unknown'

    Args:
        data: Dictionary to access
        key: Key to retrieve
        default: Default value if key doesn't exist

    Returns:
        Value for key or default
    """
    try:
        if not isinstance(data, dict):
            logger.warning(f"[SAFE_DICT] Expected dict, got {type(data).__name__}")
            return default

        return data.get(key, default)

    except Exception as e:
        logger.warning(f"[SAFE_DICT] Error accessing key '{key}': {e}")
        return default


def safe_enum_value(
    enum_obj: Any,
    default: str = "unknown"
) -> str:
    """
    Safely get value from enum object

    Example:
        >>> safe_enum_value(SomeEnum.VALUE)
        'value'
        >>> safe_enum_value(None, 'default')
        'default'

    Args:
        enum_obj: Enum object
        default: Default value if not an enum

    Returns:
        Enum value or default
    """
    try:
        if hasattr(enum_obj, 'value'):
            return str(enum_obj.value)
        return str(enum_obj) if enum_obj is not None else default
    except Exception as e:
        logger.warning(f"[SAFE_ENUM] Error getting enum value: {e}")
        return default


def safe_format_percentage(
    value: Any,
    default: str = "0%"
) -> str:
    """
    Safely format number as percentage

    Example:
        >>> safe_format_percentage(0.85)
        '85%'
        >>> safe_format_percentage(None, '0%')
        '0%'

    Args:
        value: Numeric value (0-1 range)
        default: Default string if value invalid

    Returns:
        Formatted percentage string
    """
    try:
        if value is None:
            return default

        # Handle both 0-1 and 0-100 ranges
        num = float(value)
        if num <= 1.0:
            return f"{num * 100:.0f}%"
        else:
            return f"{num:.0f}%"

    except (TypeError, ValueError) as e:
        logger.warning(f"[SAFE_FORMAT] Error formatting percentage from {value}: {e}")
        return default


# Convenience exports
__all__ = [
    'safe_get',
    'safe_build_dict',
    'safe_list_get',
    'safe_dict_get',
    'safe_enum_value',
    'safe_format_percentage'
]
