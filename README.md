# Cyphal CAN Topic ID Extraction

This repository contains `can_id_to_topic_id.py`, a small utility that reads `can_frames` from the SQLite database `nestor.db` and prints the Cyphal message topic ID for every stored CAN frame.

## How It Works

`can_frames.can_id_with_flags` stores a SocketCAN `canid_t` value, not just the raw 29-bit Cyphal CAN identifier.

The script does the same thing `pycyphal` does when decoding message frames:

1. Strip the SocketCAN flag bits from `can_id_with_flags`.
2. Parse the remaining 29-bit identifier with `pycyphal.transport.can._identifier.CANID.parse()`.
3. If the frame is a Cyphal message frame, print its `subject_id` as the topic ID.
4. If the frame is not a Cyphal message frame, print `None`.

For Cyphal message frames, `pycyphal` extracts the subject/topic ID from bits 8..20 of the raw 29-bit CAN ID.

## Requirements

- Run the script from the repository root.
- The local `pycyphal/` checkout must be present.
- The SQLite database file must exist, defaulting to `./nestor.db`.

## Usage

Print one topic ID per frame:

```bash
python can_id_to_topic_id.py
```

Print the database row ID together with the topic ID:

```bash
python can_id_to_topic_id.py --include-row-id
```

Use a different SQLite file:

```bash
python can_id_to_topic_id.py /path/to/other.db
```

## Output

Default output is one line per row from `can_frames`, ordered by `id`:

```text
7510
7510
1001
7509
...
```

With `--include-row-id`, the output format is:

```text
1    7510
2    7510
3    1001
4    7509
...
```
