"""Database repository for pain points storage."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import aiosqlite

from app.config import settings


@dataclass
class PainPoint:
    """Pain point data model."""

    description: str
    id: Optional[int] = None
    name: str = ""
    email: str = ""
    role: str = ""
    area: str = "general"
    severity: int = 3
    created_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "area": self.area,
            "severity": self.severity,
            "description": self.description,
            "created_at": self.created_at,
        }


# Stop words for keyword extraction
STOP_WORDS = frozenset({
    "the", "and", "for", "with", "that", "this", "have", "from",
    "about", "you", "they", "their", "your", "are", "was", "were",
    "what", "when", "where", "which",
})


def tokenize(text: str) -> Counter:
    """Extract keywords from text, filtering stop words."""
    tokens = re.findall(r"[a-zA-Z]{4,}", text.lower())
    return Counter(word for word in tokens if word not in STOP_WORDS)


class Repository:
    """Async SQLite repository for pain points."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or settings.database_path
        self._connection: Optional[aiosqlite.Connection] = None

    async def connect(self) -> None:
        """Initialize database connection and schema."""
        # Ensure data directory exists
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self._connection = await aiosqlite.connect(self.db_path)
        self._connection.row_factory = aiosqlite.Row

        await self._connection.execute("""
            CREATE TABLE IF NOT EXISTS painpoints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                email TEXT,
                role TEXT,
                area TEXT,
                severity INTEGER CHECK(severity BETWEEN 1 AND 5),
                description TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await self._connection.commit()

    async def close(self) -> None:
        """Close database connection."""
        if self._connection:
            await self._connection.close()
            self._connection = None

    async def create(self, painpoint: PainPoint) -> int:
        """Create a new pain point entry."""
        if not self._connection:
            raise RuntimeError("Database not connected")

        cursor = await self._connection.execute(
            """
            INSERT INTO painpoints (name, email, role, area, severity, description)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                painpoint.name,
                painpoint.email,
                painpoint.role,
                painpoint.area,
                painpoint.severity,
                painpoint.description,
            ),
        )
        await self._connection.commit()
        return cursor.lastrowid

    async def list_recent(self, limit: int = 200) -> List[PainPoint]:
        """List most recent pain points."""
        if not self._connection:
            raise RuntimeError("Database not connected")

        cursor = await self._connection.execute(
            """
            SELECT id, name, email, role, area, severity, description, created_at
            FROM painpoints
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,),
        )
        rows = await cursor.fetchall()
        return [PainPoint(**dict(row)) for row in rows]

    async def get_insights(self) -> Dict[str, Any]:
        """Get aggregated insights from all pain points."""
        if not self._connection:
            raise RuntimeError("Database not connected")

        # Area counts and average severity
        cursor = await self._connection.execute("""
            SELECT area, COUNT(*) AS count, ROUND(AVG(severity), 2) AS avg_severity
            FROM painpoints
            GROUP BY area
            ORDER BY count DESC
            LIMIT 10
        """)
        by_area = [dict(row) for row in await cursor.fetchall()]

        # Extract keywords from descriptions
        cursor = await self._connection.execute("SELECT description FROM painpoints")
        descriptions = await cursor.fetchall()

        words: Counter = Counter()
        for row in descriptions:
            words.update(tokenize(row["description"]))

        top_keywords = [
            {"keyword": k, "mentions": v}
            for k, v in words.most_common(8)
        ]

        return {
            "by_area": by_area,
            "top_keywords": top_keywords,
            "total_reports": sum(a["count"] for a in by_area),
        }


# Global repository instance
_repository: Optional[Repository] = None


async def get_repository() -> Repository:
    """Get the global repository instance."""
    global _repository
    if _repository is None:
        _repository = Repository()
        await _repository.connect()
    return _repository


async def close_repository() -> None:
    """Close the global repository."""
    global _repository
    if _repository:
        await _repository.close()
        _repository = None
