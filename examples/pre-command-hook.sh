#!/bin/sh
# Example agent hook: judge a command before the agent runs it.
# Usage: pre-command-hook.sh "<command the agent wants to run>"
# Exit 0 = let it run, 1 = medium (ask a human), 2 = high/critical (block).
# agent-undo check only reads the text; it never executes the command.
#
# Before a risky session, also snapshot the project:
#   agent-undo snapshot . --label before-agent --keep 10
exec agent-undo check --lang "${AGENT_UNDO_LANG:-en}" -- "$1"
