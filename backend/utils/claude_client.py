"""
ClaudeClient - Universal Anthropic API Wrapper
================================================

FOUNDATIONAL SOLUTION: Single source of truth for ALL Claude API calls.

This wrapper ensures:
1. ✅ Correct message format (system as top-level parameter)
2. ✅ Validation before API call (catches errors early)
3. ✅ Type-safe responses
4. ✅ Comprehensive logging
5. ✅ Error handling
6. ✅ Future-proof (API changes handled here)

Usage:
    from utils.claude_client import get_claude_client

    client = get_claude_client()
    response = client.chat(
        system="You are...",
        messages=[
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi!"},
        ],
        max_tokens=1000
    )
    print(response.text)
"""

from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
from anthropic import Anthropic
from core.env_config import ANTHROPIC_API_KEY
import logging
import json
import time

# Configure logging
logger = logging.getLogger(__name__)


class MessageValidationError(Exception):
    """Raised when message format is invalid"""
    pass


class ClaudeAPIError(Exception):
    """Raised when Claude API call fails"""
    pass


@dataclass
class ClaudeResponse:
    """Type-safe response from Claude API"""
    text: str
    usage: Dict[str, int]
    model: str
    stop_reason: str
    raw_response: Any

    @property
    def input_tokens(self) -> int:
        return self.usage.get('input_tokens', 0)

    @property
    def output_tokens(self) -> int:
        return self.usage.get('output_tokens', 0)

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


class ClaudeClient:
    """
    Universal Claude API client wrapper

    Ensures correct message format and provides type-safe responses.
    """

    DEFAULT_MODEL = "claude-sonnet-4-20250514"
    DEFAULT_MAX_TOKENS = 1000

    def __init__(self, api_key: Optional[str] = None):
        """Initialize Claude client with API key from env_config"""
        self.api_key = api_key or ANTHROPIC_API_KEY
        self.client = Anthropic(api_key=self.api_key)
        logger.info("[CLAUDE_CLIENT] ✓ Initialized with validated API key")

    def _validate_messages(self, messages: List[Dict[str, str]], auto_fix: bool = False) -> tuple[List[Dict[str, str]], Optional[str]]:
        """
        Validate message format before API call

        Args:
            messages: List of message dicts
            auto_fix: If True, extract system messages automatically

        Returns:
            (validated_messages, extracted_system_prompt)

        Raises:
            MessageValidationError: If validation fails and auto_fix=False
        """
        if not messages:
            raise MessageValidationError("Messages list cannot be empty")

        validated_messages = []
        extracted_system = None

        for i, msg in enumerate(messages):
            # Check required fields
            if "role" not in msg:
                raise MessageValidationError(f"Message {i} missing 'role' field: {msg}")

            if "content" not in msg:
                raise MessageValidationError(f"Message {i} missing 'content' field: {msg}")

            role = msg["role"]

            # Check for system role in messages (WRONG)
            if role == "system":
                if auto_fix:
                    # Extract system message automatically
                    if extracted_system is None:
                        extracted_system = msg["content"]
                        logger.warning(
                            f"[CLAUDE_CLIENT] ⚠️  System message found in messages array (auto-fixing)\n"
                            f"  Message: {msg['content'][:100]}...\n"
                            f"  → Extracting to top-level system parameter"
                        )
                        continue  # Skip adding to validated_messages
                    else:
                        raise MessageValidationError(
                            "Multiple system messages found. Only one system prompt allowed."
                        )
                else:
                    raise MessageValidationError(
                        f"❌ System message found in messages array at index {i}.\n"
                        f"   WRONG: messages=[{{'role': 'system', 'content': '...'}}]\n"
                        f"   RIGHT: system='...', messages=[{{'role': 'user', ...}}]\n"
                        f"   Set auto_fix=True to extract automatically."
                    )

            # Validate role is user or assistant
            if role not in ["user", "assistant"]:
                raise MessageValidationError(
                    f"Invalid role '{role}' at index {i}. Must be 'user' or 'assistant'."
                )

            # Validate content is string
            if not isinstance(msg["content"], str):
                raise MessageValidationError(
                    f"Content must be string, got {type(msg['content'])} at index {i}"
                )

            validated_messages.append(msg)

        # Ensure messages alternate user/assistant (optional - can be relaxed)
        if len(validated_messages) > 0:
            # First message should be user
            if validated_messages[0]["role"] != "user":
                logger.warning(
                    "[CLAUDE_CLIENT] ⚠️  First message should be 'user', got '%s'",
                    validated_messages[0]["role"]
                )

        return validated_messages, extracted_system

    def chat(
        self,
        messages: List[Dict[str, str]],
        system: Optional[str] = None,
        model: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: float = 1.0,
        auto_fix: bool = False,
        metadata: Optional[Dict[str, Any]] = None
    ) -> ClaudeResponse:
        """
        Send chat request to Claude API

        Args:
            messages: List of message dicts [{"role": "user", "content": "..."}]
            system: System prompt (separate from messages)
            model: Model to use (default: claude-sonnet-4-20250514)
            max_tokens: Max tokens to generate
            temperature: Temperature (0.0 to 1.0)
            auto_fix: Auto-extract system messages from messages array
            metadata: Optional metadata for logging/tracing

        Returns:
            ClaudeResponse with text, usage, etc.

        Raises:
            MessageValidationError: If message format invalid
            ClaudeAPIError: If API call fails
        """
        model = model or self.DEFAULT_MODEL
        max_tokens = max_tokens or self.DEFAULT_MAX_TOKENS

        # Log request
        logger.info(
            "[CLAUDE_CLIENT] 🤖 Starting Claude API call\n"
            "  Model: %s\n"
            "  Messages: %d\n"
            "  System prompt: %s\n"
            "  Max tokens: %d",
            model,
            len(messages),
            "Yes" if system else "No",
            max_tokens
        )

        # Validate and potentially auto-fix messages
        start_validation = time.time()
        validated_messages, extracted_system = self._validate_messages(messages, auto_fix=auto_fix)

        # Use extracted system if no explicit system provided
        if extracted_system and not system:
            system = extracted_system
            logger.info("[CLAUDE_CLIENT] ✓ Using auto-extracted system prompt")

        validation_time = time.time() - start_validation
        logger.info("[CLAUDE_CLIENT] ✓ Message validation passed (%.2fs)", validation_time)

        # Build API call parameters
        api_params = {
            "model": model,
            "max_tokens": max_tokens,
            "messages": validated_messages,
            "temperature": temperature,
        }

        if system:
            api_params["system"] = system

        # Make API call
        try:
            start_api = time.time()
            logger.info("[CLAUDE_CLIENT] 📡 Calling Anthropic API...")

            response = self.client.messages.create(**api_params)

            api_time = time.time() - start_api

            # Extract response data
            text = response.content[0].text
            usage = {
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
            }

            logger.info(
                "[CLAUDE_CLIENT] ✅ API call successful (%.2fs)\n"
                "  Input tokens: %d\n"
                "  Output tokens: %d\n"
                "  Total tokens: %d\n"
                "  Response length: %d chars",
                api_time,
                usage["input_tokens"],
                usage["output_tokens"],
                usage["input_tokens"] + usage["output_tokens"],
                len(text)
            )

            return ClaudeResponse(
                text=text,
                usage=usage,
                model=response.model,
                stop_reason=response.stop_reason,
                raw_response=response
            )

        except Exception as e:
            logger.error(
                "[CLAUDE_CLIENT] ❌ API call failed: %s\n"
                "  Error type: %s\n"
                "  Model: %s\n"
                "  Messages: %d",
                str(e),
                type(e).__name__,
                model,
                len(validated_messages)
            )
            raise ClaudeAPIError(f"Claude API call failed: {str(e)}") from e

    def chat_with_json(
        self,
        messages: List[Dict[str, str]],
        system: Optional[str] = None,
        **kwargs
    ) -> Union[Dict, List]:
        """
        Chat with Claude and parse JSON response

        Automatically appends instruction to return valid JSON if not present.
        Handles markdown-wrapped JSON responses (```json ... ```).

        Args:
            messages: Message list
            system: System prompt
            **kwargs: Additional args for chat()

        Returns:
            Parsed JSON (dict or list)

        Raises:
            ClaudeAPIError: If response is not valid JSON
        """
        # Ensure system prompt requests JSON
        if system and "json" not in system.lower():
            system = f"{system}\n\nIMPORTANT: Return ONLY valid JSON, no other text."
        elif not system:
            system = "Return ONLY valid JSON, no other text."

        response = self.chat(messages=messages, system=system, **kwargs)

        # Extract JSON from response text
        text = response.text.strip()

        # ✅ FIX: Strip markdown code blocks if present
        if text.startswith("```"):
            # Remove opening ```json or ```
            lines = text.split('\n')
            if lines[0].startswith("```"):
                lines = lines[1:]  # Remove first line (```json)
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]  # Remove last line (```)
            text = '\n'.join(lines).strip()

        # Parse JSON
        try:
            parsed = json.loads(text)
            logger.debug(
                "[CLAUDE_CLIENT] ✓ Successfully parsed JSON response (%d chars)",
                len(text)
            )
            return parsed
        except json.JSONDecodeError as e:
            logger.error(
                "[CLAUDE_CLIENT] ❌ Failed to parse JSON response\n"
                "  Error: %s\n"
                "  Response: %s",
                str(e),
                response.text[:500]
            )
            raise ClaudeAPIError(f"Response is not valid JSON: {str(e)}") from e

    def chat_streaming(
        self,
        messages: List[Dict[str, str]],
        system: Optional[str] = None,
        **kwargs
    ):
        """
        Stream chat response from Claude (future implementation)

        Args:
            messages: Message list
            system: System prompt
            **kwargs: Additional args

        Yields:
            Text chunks as they arrive
        """
        raise NotImplementedError("Streaming not yet implemented")

    def chat_with_context(
        self,
        user_message: str,
        conversation_context: List[Dict[str, str]],
        system: str,
        **kwargs
    ) -> ClaudeResponse:
        """
        v3.1: Context-aware chat helper

        Ensures conversation context is properly used.

        Args:
            user_message: Current user message
            conversation_context: Previous messages (role/content dicts)
            system: System prompt
            **kwargs: Additional args for chat()

        Returns:
            ClaudeResponse

        Example:
            response = client.chat_with_context(
                user_message="What should I focus on?",
                conversation_context=state.conversation_context,
                system="You are an assessment agent..."
            )
        """
        # Build messages WITH context
        messages = conversation_context.copy() if conversation_context else []
        messages.append({"role": "user", "content": user_message})

        # Log context usage
        logger.info(
            "[CLAUDE_CLIENT v3.1] 🔄 Context-aware call\n"
            "  Context messages: %d\n"
            "  User message length: %d chars",
            len(conversation_context) if conversation_context else 0,
            len(user_message)
        )

        # Make API call
        return self.chat(
            messages=messages,
            system=system,
            **kwargs
        )


# Global client instance (singleton)
_claude_client: Optional[ClaudeClient] = None


def get_claude_client() -> ClaudeClient:
    """
    Get or create global ClaudeClient instance

    Usage:
        client = get_claude_client()
        response = client.chat(...)
    """
    global _claude_client

    if _claude_client is None:
        _claude_client = ClaudeClient()
        logger.info("[CLAUDE_CLIENT] ✓ Global client initialized")

    return _claude_client


def reset_claude_client():
    """Reset global client (for testing)"""
    global _claude_client
    _claude_client = None
    logger.info("[CLAUDE_CLIENT] ✓ Global client reset")


# Convenience function for quick chat
def quick_chat(
    prompt: str,
    system: Optional[str] = None,
    **kwargs
) -> str:
    """
    Quick chat with single user message

    Args:
        prompt: User message
        system: System prompt
        **kwargs: Additional args for chat()

    Returns:
        Response text

    Example:
        answer = quick_chat("What is 2+2?", system="You are a math tutor")
    """
    client = get_claude_client()
    response = client.chat(
        messages=[{"role": "user", "content": prompt}],
        system=system,
        **kwargs
    )
    return response.text
