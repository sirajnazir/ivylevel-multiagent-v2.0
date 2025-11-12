"""
Database utilities for v2.0 primitives

Provides database connection management and query utilities.
"""

import os
import logging
from typing import Any, Dict, List, Optional
import asyncpg
from contextlib import asynccontextmanager

logger = logging.getLogger(__name__)


class DatabaseConfig:
    """Database configuration"""

    @staticmethod
    def get_connection_params() -> Dict[str, Any]:
        """
        Get database connection parameters from environment

        Returns:
            Dictionary of connection parameters for asyncpg
        """
        return {
            'host': os.getenv('DB_HOST', 'localhost'),
            'port': int(os.getenv('DB_PORT', '5432')),
            'database': os.getenv('DB_NAME', 'ivylevel'),
            'user': os.getenv('DB_USER', 'postgres'),
            'password': os.getenv('DB_PASSWORD', ''),
        }


class DatabasePool:
    """
    Database connection pool (singleton)

    Usage:
        pool = await DatabasePool.get_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch('SELECT * FROM vital_facts')
    """

    _pool: Optional[asyncpg.Pool] = None

    @classmethod
    async def get_pool(cls) -> asyncpg.Pool:
        """Get or create the connection pool"""
        if cls._pool is None:
            config = DatabaseConfig.get_connection_params()
            cls._pool = await asyncpg.create_pool(
                min_size=2,
                max_size=10,
                command_timeout=60,
                **config
            )
            logger.info('[DB] Connection pool created')
        return cls._pool

    @classmethod
    async def close(cls):
        """Close the connection pool"""
        if cls._pool is not None:
            await cls._pool.close()
            cls._pool = None
            logger.info('[DB] Connection pool closed')

    @classmethod
    @asynccontextmanager
    async def acquire(cls):
        """
        Acquire a connection from the pool

        Usage:
            async with DatabasePool.acquire() as conn:
                rows = await conn.fetch('SELECT * FROM vital_facts')
        """
        pool = await cls.get_pool()
        async with pool.acquire() as conn:
            yield conn


async def execute_query(query: str, *args) -> List[Dict[str, Any]]:
    """
    Execute a SELECT query and return results as list of dicts

    Args:
        query: SQL query string
        *args: Query parameters

    Returns:
        List of dictionaries (one per row)
    """
    async with DatabasePool.acquire() as conn:
        rows = await conn.fetch(query, *args)
        return [dict(row) for row in rows]


async def execute_one(query: str, *args) -> Optional[Dict[str, Any]]:
    """
    Execute a SELECT query and return first result

    Args:
        query: SQL query string
        *args: Query parameters

    Returns:
        Dictionary of first row, or None if no results
    """
    async with DatabasePool.acquire() as conn:
        row = await conn.fetchrow(query, *args)
        return dict(row) if row else None


async def execute_update(query: str, *args) -> str:
    """
    Execute an INSERT/UPDATE/DELETE query

    Args:
        query: SQL query string
        *args: Query parameters

    Returns:
        Status string from database
    """
    async with DatabasePool.acquire() as conn:
        status = await conn.execute(query, *args)
        return status
