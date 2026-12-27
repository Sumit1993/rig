#!/bin/bash
# mage:rig/context/card
# UserPromptSubmit and SessionStart hook: puts the board cards a message names into the session. It only ever adds,
# so every failure ends quietly.
python3 -I "${0%/*}/lib/card_context.py" 2>/dev/null
exit 0
