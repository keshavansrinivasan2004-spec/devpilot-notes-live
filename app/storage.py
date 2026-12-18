    def get_stats(self) -> dict[str, int]:
        """Compute summary counts for the dashboard header."""
        with self._connect() as conn:
            cursor = conn.cursor()
            # Total count
            cursor.execute("SELECT COUNT(*) FROM notes")
            total = cursor.fetchone()[0]

            # Completed count
            cursor.execute("SELECT COUNT(*) FROM notes WHERE done = 1")
            completed = cursor.fetchone()[0]

            # High priority pending count (priority='high' AND done=0)
            cursor.execute("SELECT COUNT(*) FROM notes WHERE priority = 'high' AND done = 0")
            high_priority_pending = cursor.fetchone()[0]

        return {
            "total": total,
            "completed": completed,
            "pending": total - completed,
            "high_priority_pending": high_priority_pending,
        }
