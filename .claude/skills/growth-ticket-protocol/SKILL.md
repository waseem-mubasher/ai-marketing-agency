---
name: growth-ticket-protocol
description: How heads and agents use the board: states, history entries, gates. Load at the start of any /*-run command.
---
# Ticket protocol
States: inbox, research, brief, draft, edit, qa, ready, pr-open, merged, indexing, monitoring, done (+ rejected with reason). Only `qa -> draft` may go backwards (max 2). Use `scripts/board.py` with `BOARD_ROLE` = your department; only heads write tickets. Every step appends a history entry with the model that ACTUALLY served. `ready` needs: history complete, claims coverage 100%, QA verdict file + pass x3, persuasion pass when required. WIP limits are in `config/limits.yaml`.
