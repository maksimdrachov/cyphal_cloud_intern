#!/usr/bin/env python3

from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent
PYCYPHAL_ROOT = REPO_ROOT / "pycyphal"
SOCKETCAN_EFF_FLAG = 0x80000000
SOCKETCAN_RTR_FLAG = 0x40000000
SOCKETCAN_ERR_FLAG = 0x20000000
CAN_EXT_ID_MASK = 0x1FFFFFFF

sys.path.insert(0, str(PYCYPHAL_ROOT))

from pycyphal.transport.can._identifier import CANID, MessageCANID  # noqa: E402


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Print the Cyphal topic/subject ID for every row in nestor.db can_frames."
    )
    parser.add_argument(
        "db",
        nargs="?",
        default="nestor.db",
        help="Path to the SQLite database. Defaults to ./nestor.db",
    )
    parser.add_argument(
        "--include-row-id",
        action="store_true",
        help="Print '<row id>\\t<topic id>' instead of just the topic id.",
    )
    return parser.parse_args()


def _topic_id_from_can_id_with_flags(can_id_with_flags: int) -> int | None:
    # SocketCAN keeps EFF/RTR/ERR in the upper three bits; pycyphal expects the raw 29-bit identifier only.
    if can_id_with_flags & (SOCKETCAN_RTR_FLAG | SOCKETCAN_ERR_FLAG):
        return None

    raw_can_id = can_id_with_flags & CAN_EXT_ID_MASK
    parsed = CANID.parse(raw_can_id)
    if isinstance(parsed, MessageCANID):
        return parsed.subject_id
    return None


def main() -> int:
    args = _parse_args()
    db_path = Path(args.db)

    with sqlite3.connect(db_path) as connection:
        cursor = connection.execute("SELECT id, can_id_with_flags FROM can_frames ORDER BY id")
        for row_id, can_id_with_flags in cursor:
            topic_id = _topic_id_from_can_id_with_flags(can_id_with_flags)
            rendered = "None" if topic_id is None else str(topic_id)
            if args.include_row_id:
                print(f"{row_id}\t{rendered}")
            else:
                print(rendered)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
