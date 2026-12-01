---
description: Start the SlopLang playground on the requested port
---

Start the SlopLang playground on port $ARGUMENTS. If no port was provided, use 8080.

Before starting anything, inspect the current TCP listeners:

!`lsof -nP -iTCP -sTCP:LISTEN`

Read the listener output above. If a Sloperator playground server is already listening on the requested port, reuse it and do not start another copy. Otherwise, start the server in the background with `uv run playground/server.py <port>`, using the port argument.

Once the server is up, confirm it serves the editor at `http://localhost:<port>/` and report the URL. If you reused an existing server, say so explicitly.
