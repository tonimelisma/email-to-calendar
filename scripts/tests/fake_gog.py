#!/usr/bin/env python3
"""A stand-in `gog` for the provider-layer tests.

`gog_sandbox.GogSandbox` installs this file as `gog` on a temporary PATH. Each invocation
appends its argv (without the program name) to $FAKE_GOG_LOG as one JSON array per line, so
arguments holding spaces, quotes or newlines are recorded exactly. `calendar create --help`
lists `--send-updates` only when $FAKE_GOG_SEND_UPDATES is "1", like a gog build with and
without that flag. Other commands answer with a small JSON object.
"""

import json
import os
import sys


def main() -> int:
    argv = sys.argv[1:]
    with open(os.environ["FAKE_GOG_LOG"], "a", encoding="utf-8") as log:
        log.write(json.dumps(argv) + "\n")

    if "--help" in argv:
        flags = ["--summary", "--from", "--to", "--description", "--attendees"]
        if os.environ.get("FAKE_GOG_SEND_UPDATES") == "1":
            flags.append("--send-updates")
        print("Usage: gog calendar create <calendarId> [flags]\n  " + "\n  ".join(flags))
        return 0

    if argv[:2] in (["calendar", "create"], ["calendar", "update"]):
        print(json.dumps({"id": "evt-stand-in-1"}))
    elif argv[:2] == ["calendar", "events"]:
        print(json.dumps({"events": []}))
    else:
        print(json.dumps({}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
