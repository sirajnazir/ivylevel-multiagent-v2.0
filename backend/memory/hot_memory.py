"""Hot Memory - Redis (Last 20 messages)"""

import redis.asyncio as redis
import json
from typing import List, Dict, Any
from datetime import datetime
import os

class HotMemory:
    """Redis-based recent conversation memory"""

    def __init__(self, student_id: str):
        self.student_id = student_id
        self.redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        self.redis_client = None
        self.key = f"conversation:{student_id}"
        self.max_messages = 20

    async def connect(self):
        """Connect to Redis"""
        if not self.redis_client:
            self.redis_client = await redis.from_url(self.redis_url, decode_responses=True)

    async def disconnect(self):
        """Close Redis connection"""
        if self.redis_client:
            await self.redis_client.close()

    async def add_message(self, role: str, content: str, metadata: Dict = None):
        """Add message to hot memory"""
        await self.connect()

        message = {
            "role": role,
            "content": content,
            "metadata": metadata or {},
            "timestamp": datetime.now().isoformat()
        }

        # Add to list (left push = most recent first)
        await self.redis_client.lpush(self.key, json.dumps(message))

        # Keep only last N messages
        await self.redis_client.ltrim(self.key, 0, self.max_messages - 1)

    async def get_recent_messages(self, count: int = 20) -> List[Dict[str, Any]]:
        """Get recent messages"""
        await self.connect()

        # Get messages (already in reverse chronological order)
        messages_json = await self.redis_client.lrange(self.key, 0, count - 1)

        messages = [json.loads(msg) for msg in messages_json]

        # Reverse to get chronological order (oldest first)
        return list(reversed(messages))

    async def clear(self):
        """Clear all messages for this student"""
        await self.connect()
        await self.redis_client.delete(self.key)
