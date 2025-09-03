"""Progress Tracking MCP Server for managing goal progress and achievements."""
from typing import Any, Dict, Optional
import uuid
from datetime import datetime

from mcp.server import Server
import mcp.server

from ..database.database import get_db
from ..models.models import User, Goal, ProgressEntry

# Constants
INVALID_USER_ID_ERROR = "Invalid user ID format"
INVALID_GOAL_ID_ERROR = "Invalid goal ID format"
USER_NOT_FOUND_ERROR = "User not found"
GOAL_NOT_FOUND_ERROR = "Goal not found"


class ProgressTrackingServer:
    """MCP Server for managing progress tracking and achievements."""

    def __init__(self):
        self.server = Server("progress-tracking")

    def _validate_user_id(self, user_id: str) -> Optional[uuid.UUID]:
        """Validate and convert user ID to UUID."""
        try:
            return uuid.UUID(user_id)
        except ValueError:
            return None

    def _validate_goal_id(self, goal_id: str) -> Optional[uuid.UUID]:
        """Validate and convert goal ID to UUID."""
        try:
            return uuid.UUID(goal_id)
        except ValueError:
            return None

    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse date string to datetime object."""
        try:
            return datetime.fromisoformat(date_str)
        except ValueError:
            return None

    @mcp.server.tool()
    async def get_user_progress(
        self,
        user_id: str,
        goal_id: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get user's progress entries, optionally filtered by goal and date range."""
        user_uuid = self._validate_user_id(user_id)
        if not user_uuid:
            return {"error": INVALID_USER_ID_ERROR}

        async for session in get_db():
            user = await session.get(User, user_uuid)
            if not user:
                return {"error": USER_NOT_FOUND_ERROR}

            query = self._build_progress_query(session, user_uuid, goal_id,
                                             date_from, date_to)
            if isinstance(query, dict):
                return query  # Error response

            result = await session.execute(
                query.order_by(ProgressEntry.date.desc())
            )
            entries = result.scalars().all()

            return self._format_progress_entries(entries)

    def _build_progress_query(self, session, user_uuid, goal_id,
                            date_from, date_to):
        """Build the progress query with filters."""
        query = session.query(ProgressEntry).filter(
            ProgressEntry.user_id == user_uuid
        )

        if goal_id:
            goal_uuid = self._validate_goal_id(goal_id)
            if not goal_uuid:
                return {"error": INVALID_GOAL_ID_ERROR}
            query = query.filter(ProgressEntry.goal_id == goal_uuid)

        if date_from:
            from_date = self._parse_date(date_from)
            if not from_date:
                return {"error": "Invalid date_from format"}
            query = query.filter(ProgressEntry.date >= from_date.date())

        if date_to:
            to_date = self._parse_date(date_to)
            if not to_date:
                return {"error": "Invalid date_to format"}
            query = query.filter(ProgressEntry.date <= to_date.date())

        return query

    def _format_progress_entries(self, entries):
        """Format progress entries for response."""
        return {
            "progress_entries": [
                {
                    "id": str(entry.id),
                    "goal_id": str(entry.goal_id),
                    "date": entry.date.isoformat(),
                    "description": entry.description,
                    "value": entry.value,
                    "unit": entry.unit,
                    "notes": entry.notes,
                    "created_at": entry.created_at.isoformat()
                }
                for entry in entries
            ]
        }

    @mcp.server.tool()
    async def add_progress_entry(
        self,
        user_id: str,
        goal_id: str,
        entry_date: str,
        description: str,
        value: float,
        unit: str,
        notes: Optional[str] = None
    ) -> Dict[str, Any]:
        """Add a new progress entry for a goal."""
        try:
            user_uuid = uuid.UUID(user_id)
            goal_uuid = uuid.UUID(goal_id)
        except ValueError:
            return {"error": "Invalid user ID or goal ID format"}

        try:
            entry_date_parsed = datetime.fromisoformat(entry_date).date()
        except ValueError:
            return {"error": "Invalid date format"}

        async for session in get_db():
            user = await session.get(User, user_uuid)
            if not user:
                return {"error": USER_NOT_FOUND_ERROR}

            goal = await session.get(Goal, goal_uuid)
            if not goal:
                return {"error": GOAL_NOT_FOUND_ERROR}

            progress_entry = ProgressEntry(
                user_id=user_uuid,
                goal_id=goal_uuid,
                date=entry_date_parsed,
                description=description,
                value=value,
                unit=unit,
                notes=notes
            )

            session.add(progress_entry)
            await session.commit()
            await session.refresh(progress_entry)

            return {
                "success": True,
                "progress_entry_id": str(progress_entry.id),
                "message": "Progress entry added successfully"
            }

    @mcp.server.tool()
    async def update_progress_entry(
        self,
        entry_id: str,
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update an existing progress entry."""
        entry_uuid = self._validate_entry_id(entry_id)
        if not entry_uuid:
            return {"error": "Invalid progress entry ID format"}

        async for session in get_db():
            entry = await session.get(ProgressEntry, entry_uuid)
            if not entry:
                return {"error": "Progress entry not found"}

            update_result = self._apply_updates(entry, updates)
            if isinstance(update_result, dict):
                return update_result  # Error response

            await session.commit()
            return {"success": True, "message": "Progress entry updated"}

    def _validate_entry_id(self, entry_id: str) -> Optional[uuid.UUID]:
        """Validate and convert entry ID to UUID."""
        try:
            return uuid.UUID(entry_id)
        except ValueError:
            return None

    def _apply_updates(self, entry, updates: Dict[str, Any]):
        """Apply updates to progress entry."""
        for key, value in updates.items():
            if hasattr(entry, key):
                if key == "date" and isinstance(value, str):
                    parsed_date = self._parse_date(value)
                    if not parsed_date:
                        return {"error": "Invalid date format"}
                    entry.date = parsed_date.date()
                else:
                    setattr(entry, key, value)
        return True

    @mcp.server.tool()
    async def delete_progress_entry(
        self,
        entry_id: str
    ) -> Dict[str, Any]:
        """Delete a progress entry."""
        try:
            entry_uuid = uuid.UUID(entry_id)
        except ValueError:
            return {"error": "Invalid progress entry ID format"}

        async for session in get_db():
            entry = await session.get(ProgressEntry, entry_uuid)
            if not entry:
                return {"error": "Progress entry not found"}

            await session.delete(entry)
            await session.commit()

            return {"success": True, "message": "Progress entry deleted"}

    @mcp.server.tool()
    async def get_goal_progress_summary(
        self,
        user_id: str,
        goal_id: str
    ) -> Dict[str, Any]:
        """Get progress summary for a specific goal."""
        try:
            user_uuid = uuid.UUID(user_id)
            goal_uuid = uuid.UUID(goal_id)
        except ValueError:
            return {"error": "Invalid user ID or goal ID format"}

        async for session in get_db():
            user = await session.get(User, user_uuid)
            if not user:
                return {"error": USER_NOT_FOUND_ERROR}

            goal = await session.get(Goal, goal_uuid)
            if not goal:
                return {"error": GOAL_NOT_FOUND_ERROR}

            # Get all progress entries for this goal
            result = await session.execute(
                session.query(ProgressEntry)
                .filter(ProgressEntry.goal_id == goal_uuid)
                .order_by(ProgressEntry.date.desc())
            )
            entries = result.scalars().all()

            if not entries:
                return {
                    "goal_id": str(goal.id),
                    "goal_title": goal.title,
                    "total_entries": 0,
                    "latest_entry": None,
                    "progress_summary": "No progress entries found"
                }

            # Calculate summary statistics
            total_entries = len(entries)
            latest_entry = entries[0]
            total_value = sum(entry.value for entry in entries)
            avg_value = total_value / total_entries

            return {
                "goal_id": str(goal.id),
                "goal_title": goal.title,
                "total_entries": total_entries,
                "total_value": total_value,
                "average_value": avg_value,
                "latest_entry": {
                    "date": latest_entry.date.isoformat(),
                    "description": latest_entry.description,
                    "value": latest_entry.value,
                    "unit": latest_entry.unit,
                    "notes": latest_entry.notes
                },
                "progress_entries": [
                    {
                        "id": str(entry.id),
                        "date": entry.date.isoformat(),
                        "description": entry.description,
                        "value": entry.value,
                        "unit": entry.unit
                    }
                    for entry in entries[:10]  # Last 10 entries
                ]
            }

    @mcp.server.tool()
    async def get_user_achievements(
        self,
        user_id: str,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get user's achievements and milestones reached."""
        user_uuid = self._validate_user_id(user_id)
        if not user_uuid:
            return {"error": INVALID_USER_ID_ERROR}

        async for session in get_db():
            user = await session.get(User, user_uuid)
            if not user:
                return {"error": USER_NOT_FOUND_ERROR}

            goals = await self._get_user_goals(session, user_uuid)
            achievements = []

            for goal in goals:
                goal_achievements = await self._calculate_goal_achievements(
                    session, goal, date_from, date_to
                )
                achievements.extend(goal_achievements)

            return {
                "achievements": achievements,
                "total_achievements": len(achievements)
            }

    async def _get_user_goals(self, session, user_uuid):
        """Get all goals for a user."""
        result = await session.execute(
            session.query(Goal).filter(Goal.user_id == user_uuid)
        )
        return result.scalars().all()

    async def _calculate_goal_achievements(
        self, session, goal, date_from, date_to
    ):
        """Calculate achievements for a specific goal."""
        query = session.query(ProgressEntry).filter(
            ProgressEntry.goal_id == goal.id
        )

        if date_from:
            from_date = self._parse_date(date_from)
            if not from_date:
                return []
            query = query.filter(ProgressEntry.date >= from_date.date())

        if date_to:
            to_date = self._parse_date(date_to)
            if not to_date:
                return []
            query = query.filter(ProgressEntry.date <= to_date.date())

        result = await session.execute(
            query.order_by(ProgressEntry.date.desc())
        )
        entries = result.scalars().all()

        if not entries:
            return []

        total_progress = sum(entry.value for entry in entries)
        # Simple achievement detection - can be enhanced with goal targets
        if total_progress > 0:
            return [{
                "goal_id": str(goal.id),
                "goal_title": goal.title,
                "total_progress": total_progress,
                "entries_count": len(entries),
                "latest_date": entries[0].date.isoformat()
            }]
        return []


# Global server instance
progress_tracking_server = ProgressTrackingServer()


async def run_progress_tracking_server():
    """Run the progress tracking MCP server."""
    from mcp.server.stdio import stdio_server

    async with stdio_server() as (read_stream, write_stream):
        await progress_tracking_server.server.run(
            read_stream,
            write_stream,
            progress_tracking_server.server.create_initialization_options()
        )
