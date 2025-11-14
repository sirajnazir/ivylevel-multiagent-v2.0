"""
Universal State Manager for IvyLevel V1.3
Fixes foundational state synchronization issues with version tokens

This module provides:
1. State version tracking (eliminates race conditions)
2. Transactional guarantees (ensures commits happen)
3. Verification mechanisms (proves state freshness)
4. Context managers for safe state operations

Usage:
    from state.manager import state_transaction

    with state_transaction(db, "clear_conversation", student_id) as txn:
        clear_all_tables(student_id)
        new_version = txn.commit(student_id)
        return {"state_version": str(new_version.id)}
"""

from contextlib import contextmanager
from typing import Optional, Dict, Any
from dataclasses import dataclass
from datetime import datetime
import uuid
import time
import logging

logger = logging.getLogger(__name__)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# EXCEPTIONS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class StateManagementError(Exception):
    """Base exception for state management errors"""
    pass


class StateCommitVerificationError(StateManagementError):
    """Raised when state commit cannot be verified"""
    pass


class StateTransactionError(StateManagementError):
    """Raised when state transaction fails"""
    pass


class StateVersionMismatchError(StateManagementError):
    """Raised when state version doesn't match expected"""
    pass


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STATE VERSION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@dataclass
class StateVersion:
    """
    Represents a specific version of conversation state

    Used to:
    - Detect stale state in frontend
    - Verify state changes committed
    - Debug synchronization issues
    """
    id: uuid.UUID
    timestamp: datetime

    def __init__(self):
        self.id = uuid.uuid4()
        self.timestamp = datetime.now()

    def __str__(self) -> str:
        return str(self.id)

    def __repr__(self) -> str:
        return f"StateVersion({self.id}, {self.timestamp.isoformat()})"

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dict for API responses"""
        return {
            "id": str(self.id),
            "timestamp": self.timestamp.isoformat()
        }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STATE TRANSACTION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class StateTransaction:
    """
    Represents a state-changing transaction with guarantees

    Ensures:
    - State changes are committed to database
    - New version is generated and persisted
    - Commit is verifiable within timeout
    - Rollback happens on error
    """

    def __init__(self, db_conn, operation_name: str):
        self.db_conn = db_conn
        self.operation_name = operation_name
        self.old_version: Optional[str] = None
        self.new_version: Optional[StateVersion] = None
        self.committed = False
        self.started_at = datetime.now()

    def begin(self, student_id: str) -> Optional[str]:
        """
        Begin transaction, capture current state version

        Args:
            student_id: Student identifier

        Returns:
            Current state version (or None if no state exists)
        """
        logger.info(f"[StateTransaction] Beginning: {self.operation_name} for student {student_id}")

        try:
            cur = self.db_conn.cursor()
            cur.execute("""
                SELECT state_version
                FROM conversation_state
                WHERE student_id = %s
            """, (student_id,))

            result = cur.fetchone()
            self.old_version = result[0] if result else None

            logger.info(
                f"[StateTransaction] Current version: {self.old_version or 'None (no state)'}"
            )

            return self.old_version

        except Exception as e:
            logger.error(f"[StateTransaction] Failed to begin: {e}")
            raise StateTransactionError(f"Failed to begin transaction: {e}")

    def commit(self, student_id: str, timeout: float = 5.0) -> StateVersion:
        """
        Commit transaction with verification

        Args:
            student_id: Student identifier
            timeout: Maximum time to wait for commit verification (seconds)

        Returns:
            New state version

        Raises:
            StateCommitVerificationError: If commit cannot be verified
        """
        # Generate new version
        self.new_version = StateVersion()

        logger.info(
            f"[StateTransaction] Committing: {self.operation_name}, "
            f"old_version={self.old_version}, new_version={self.new_version}"
        )

        try:
            # Update state version in database
            cur = self.db_conn.cursor()

            # Check if row exists
            cur.execute("""
                SELECT id FROM conversation_state WHERE student_id = %s
            """, (student_id,))

            if cur.fetchone():
                # Update existing row
                cur.execute("""
                    UPDATE conversation_state
                    SET state_version = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE student_id = %s
                """, (str(self.new_version.id), student_id))
            else:
                # Create new row with state_version
                cur.execute("""
                    INSERT INTO conversation_state (
                        student_id,
                        state_version,
                        current_phase,
                        current_layer,
                        facts_collected,
                        message_count,
                        questions_asked,
                        conversation_history,
                        welcome_sent
                    ) VALUES (%s, %s, 1, 1, 0, 0, '[]'::jsonb, '[]'::jsonb, FALSE)
                """, (student_id, str(self.new_version.id)))

            # CRITICAL: Explicit commit
            self.db_conn.commit()

            logger.info(f"[StateTransaction] Database COMMIT executed")

            # Verify commit
            self._verify_commit(student_id, timeout)

            self.committed = True
            elapsed = (datetime.now() - self.started_at).total_seconds()

            logger.info(
                f"[StateTransaction] ✓ Commit verified in {elapsed:.3f}s, "
                f"new_version={self.new_version}"
            )

            return self.new_version

        except Exception as e:
            logger.error(f"[StateTransaction] Commit failed: {e}")
            self.db_conn.rollback()
            raise StateTransactionError(f"Commit failed for {self.operation_name}: {e}")

    def _verify_commit(self, student_id: str, timeout: float):
        """
        Verify state version was actually updated in database

        Polls database until new version appears or timeout

        Args:
            student_id: Student identifier
            timeout: Maximum wait time (seconds)

        Raises:
            StateCommitVerificationError: If verification fails
        """
        start = time.time()
        attempt = 0

        while time.time() - start < timeout:
            attempt += 1

            try:
                cur = self.db_conn.cursor()
                cur.execute("""
                    SELECT state_version
                    FROM conversation_state
                    WHERE student_id = %s
                """, (student_id,))

                result = cur.fetchone()

                if result and result[0] == str(self.new_version.id):
                    logger.info(
                        f"[StateTransaction] Verification successful on attempt {attempt}"
                    )
                    return  # Success!

                logger.debug(
                    f"[StateTransaction] Verification attempt {attempt}: "
                    f"expected={self.new_version.id}, got={result[0] if result else None}"
                )

            except Exception as e:
                logger.warning(f"[StateTransaction] Verification attempt {attempt} failed: {e}")

            # Wait before retry
            time.sleep(0.1)

        # Timeout - verification failed
        elapsed = time.time() - start
        raise StateCommitVerificationError(
            f"State version not updated after {elapsed:.1f}s. "
            f"Operation: {self.operation_name}, "
            f"Expected version: {self.new_version.id}, "
            f"Student: {student_id}"
        )

    def rollback(self):
        """Rollback transaction on error"""
        logger.warning(f"[StateTransaction] Rolling back: {self.operation_name}")
        self.db_conn.rollback()


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# CONTEXT MANAGER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@contextmanager
def state_transaction(db_conn, operation_name: str, student_id: str):
    """
    Context manager for state-changing operations

    Ensures:
    - Transaction begins with version capture
    - Commit happens explicitly
    - Rollback on error
    - Verification of commit

    Usage:
        with state_transaction(db, "clear_conversation", student_id) as txn:
            # Do state-changing operations
            clear_all_tables(student_id)

            # Commit returns new version
            new_version = txn.commit(student_id)
            return {"state_version": str(new_version.id)}

    Args:
        db_conn: Database connection
        operation_name: Human-readable operation name (for logging)
        student_id: Student identifier

    Yields:
        StateTransaction instance

    Raises:
        StateTransactionError: If transaction fails
    """
    txn = StateTransaction(db_conn, operation_name)
    old_version = txn.begin(student_id)

    try:
        yield txn
    except Exception as e:
        txn.rollback()
        logger.error(f"[StateTransaction] {operation_name} failed: {e}")
        raise StateTransactionError(f"{operation_name} failed: {e}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STATE VERIFICATION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def verify_state_version(
    db_conn,
    student_id: str,
    expected_version: str,
    timeout: float = 5.0
) -> bool:
    """
    Verify that conversation state has expected version

    Used by frontend to ensure state is fresh after login/reset

    Args:
        db_conn: Database connection
        student_id: Student identifier
        expected_version: Expected state version UUID
        timeout: Maximum wait time (seconds)

    Returns:
        True if version matches, raises on mismatch after timeout

    Raises:
        StateVersionMismatchError: If version doesn't match after timeout
    """
    start = time.time()
    attempt = 0

    while time.time() - start < timeout:
        attempt += 1

        try:
            cur = db_conn.cursor()
            cur.execute("""
                SELECT state_version
                FROM conversation_state
                WHERE student_id = %s
            """, (student_id,))

            result = cur.fetchone()
            actual_version = result[0] if result else None

            if actual_version == expected_version:
                logger.info(
                    f"[StateVerification] ✓ Version match on attempt {attempt}: "
                    f"{expected_version}"
                )
                return True

            logger.debug(
                f"[StateVerification] Attempt {attempt}: "
                f"expected={expected_version}, got={actual_version}"
            )

        except Exception as e:
            logger.warning(f"[StateVerification] Attempt {attempt} failed: {e}")

        time.sleep(0.1)

    # Timeout - version mismatch
    elapsed = time.time() - start
    raise StateVersionMismatchError(
        f"State version mismatch after {elapsed:.1f}s. "
        f"Expected: {expected_version}, "
        f"Student: {student_id}"
    )


def get_current_state_version(db_conn, student_id: str) -> Optional[str]:
    """
    Get current state version for student

    Args:
        db_conn: Database connection
        student_id: Student identifier

    Returns:
        Current state version UUID string, or None if no state
    """
    try:
        cur = db_conn.cursor()
        cur.execute("""
            SELECT state_version
            FROM conversation_state
            WHERE student_id = %s
        """, (student_id,))

        result = cur.fetchone()
        return result[0] if result else None

    except Exception as e:
        logger.error(f"[StateVerification] Failed to get version: {e}")
        return None


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# MIGRATION HELPER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def add_state_version_column(db_conn):
    """
    Add state_version column to conversation_state table

    Run this migration before using StateTransaction
    """
    try:
        cur = db_conn.cursor()

        # Check if column exists
        cur.execute("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name='conversation_state'
            AND column_name='state_version'
        """)

        if cur.fetchone():
            logger.info("[Migration] state_version column already exists")
            return

        # Add column
        logger.info("[Migration] Adding state_version column...")
        cur.execute("""
            ALTER TABLE conversation_state
            ADD COLUMN state_version UUID DEFAULT gen_random_uuid(),
            ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        """)

        # Create index
        cur.execute("""
            CREATE INDEX idx_conversation_state_version
            ON conversation_state(state_version)
        """)

        db_conn.commit()
        logger.info("[Migration] ✓ state_version column added successfully")

    except Exception as e:
        logger.error(f"[Migration] Failed to add state_version column: {e}")
        db_conn.rollback()
        raise


if __name__ == "__main__":
    print("State manager module loaded successfully")
    print("Run add_state_version_column(db_conn) to migrate database")
