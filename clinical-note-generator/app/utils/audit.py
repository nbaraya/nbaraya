"""Audit logging for clinical note generation (HIPAA-compliant, no PHI)."""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional
from app.config import settings
from app.models.schemas import AuditLogEntry


class AuditLogger:
    """
    Audit logger for tracking note generation events.

    IMPORTANT: This logger does NOT store any PHI.
    Only metadata about operations is logged.
    """

    def __init__(self, log_dir: Optional[str] = None):
        """
        Initialize the audit logger.

        Args:
            log_dir: Directory for audit logs (defaults to settings)
        """
        self.log_dir = Path(log_dir or settings.audit_log_path)
        self.enabled = settings.audit_log_enabled

        # Create log directory if it doesn't exist
        if self.enabled:
            self.log_dir.mkdir(parents=True, exist_ok=True)

    def log_generation(
        self,
        session_id: str,
        template_type: str,
        success: bool,
        error: Optional[str] = None,
        processing_time_ms: Optional[float] = None,
    ):
        """
        Log a note generation event.

        Args:
            session_id: Random session identifier (not PHI)
            template_type: Type of template used
            success: Whether generation succeeded
            error: Error message if failed
            processing_time_ms: Processing time in milliseconds
        """
        if not self.enabled:
            return

        entry = AuditLogEntry(
            timestamp=datetime.utcnow(),
            action="generate_note",
            template_type=template_type,
            success=success,
            error=error,
            processing_time_ms=processing_time_ms,
            session_id=session_id,
        )

        self._write_log_entry(entry)

    def log_event(
        self,
        action: str,
        session_id: str,
        success: bool,
        error: Optional[str] = None,
    ):
        """
        Log a general event.

        Args:
            action: Action being performed
            session_id: Random session identifier
            success: Whether action succeeded
            error: Error message if failed
        """
        if not self.enabled:
            return

        entry = AuditLogEntry(
            timestamp=datetime.utcnow(),
            action=action,
            success=success,
            error=error,
            session_id=session_id,
        )

        self._write_log_entry(entry)

    def _write_log_entry(self, entry: AuditLogEntry):
        """Write an audit log entry to disk."""
        try:
            # Create log file name based on date
            date_str = entry.timestamp.strftime("%Y-%m-%d")
            log_file = self.log_dir / f"audit_{date_str}.jsonl"

            # Append entry as JSON line
            with open(log_file, "a") as f:
                f.write(entry.model_dump_json() + "\n")

        except Exception as e:
            # Don't let logging errors break the application
            print(f"Warning: Failed to write audit log: {e}")

    def get_logs(
        self, date: Optional[datetime] = None, limit: int = 100
    ) -> list[dict]:
        """
        Retrieve audit logs.

        Args:
            date: Date to retrieve logs for (defaults to today)
            limit: Maximum number of entries to return

        Returns:
            List of log entries as dictionaries
        """
        if not self.enabled:
            return []

        if date is None:
            date = datetime.utcnow()

        date_str = date.strftime("%Y-%m-%d")
        log_file = self.log_dir / f"audit_{date_str}.jsonl"

        if not log_file.exists():
            return []

        entries = []
        try:
            with open(log_file, "r") as f:
                for line in f:
                    if line.strip():
                        entries.append(json.loads(line))

            # Return most recent entries up to limit
            return entries[-limit:]

        except Exception as e:
            print(f"Warning: Failed to read audit logs: {e}")
            return []
