import aiosqlite
import json
import os

DB_PATH = os.environ.get("DB_PATH", "poker.db")


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS players (
                id TEXT PRIMARY KEY,
                name TEXT UNIQUE NOT NULL,
                style_tags TEXT DEFAULT '[]',
                vpip REAL DEFAULT 0.0,
                pfr REAL DEFAULT 0.0,
                aggression_factor REAL DEFAULT 0.0,
                hands_observed INTEGER DEFAULT 0,
                notes TEXT DEFAULT '[]'
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS hand_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                phase TEXT NOT NULL,
                community_cards TEXT DEFAULT '[]',
                pot INTEGER DEFAULT 0,
                players TEXT DEFAULT '[]',
                action_log TEXT DEFAULT '[]',
                my_hand TEXT DEFAULT '[]',
                result TEXT DEFAULT ''
            )
        """)
        await db.commit()


async def get_all_players() -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM players")
        rows = await cursor.fetchall()
        return [
            {
                "id": row["id"],
                "name": row["name"],
                "style_tags": json.loads(row["style_tags"]),
                "vpip": row["vpip"],
                "pfr": row["pfr"],
                "aggression_factor": row["aggression_factor"],
                "hands_observed": row["hands_observed"],
                "notes": json.loads(row["notes"]),
            }
            for row in rows
        ]


async def upsert_player(player: dict):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO players (id, name, style_tags, vpip, pfr, aggression_factor, hands_observed, notes)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(id) DO UPDATE SET
                 name=excluded.name, style_tags=excluded.style_tags,
                 vpip=excluded.vpip, pfr=excluded.pfr,
                 aggression_factor=excluded.aggression_factor,
                 hands_observed=excluded.hands_observed, notes=excluded.notes""",
            (
                player["id"],
                player["name"],
                json.dumps(player.get("style_tags", [])),
                player.get("vpip", 0),
                player.get("pfr", 0),
                player.get("aggression_factor", 0),
                player.get("hands_observed", 0),
                json.dumps(player.get("notes", [])),
            ),
        )
        await db.commit()


async def save_hand(hand: dict):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO hand_history (timestamp, phase, community_cards, pot, players, action_log, my_hand, result)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                hand["timestamp"],
                hand["phase"],
                json.dumps(hand.get("community_cards", [])),
                hand.get("pot", 0),
                json.dumps(hand.get("players", [])),
                json.dumps(hand.get("action_log", [])),
                json.dumps(hand.get("my_hand", [])),
                hand.get("result", ""),
            ),
        )
        await db.commit()


async def get_hand_history(limit: int = 20) -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM hand_history ORDER BY timestamp DESC LIMIT ?", (limit,)
        )
        rows = await cursor.fetchall()
        return [
            {
                "id": row["id"],
                "timestamp": row["timestamp"],
                "phase": row["phase"],
                "community_cards": json.loads(row["community_cards"]),
                "pot": row["pot"],
                "players": json.loads(row["players"]),
                "action_log": json.loads(row["action_log"]),
                "my_hand": json.loads(row["my_hand"]),
                "result": row["result"],
            }
            for row in rows
        ]
