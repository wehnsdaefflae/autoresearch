#!/usr/bin/env bash
# run_autoresearch.sh — Autonomous research loop
#
# Runs Claude Code in a loop, each iteration performing one experiment:
#   read docs/program.md → hypothesize → modify → run → evaluate → keep/revert
#
# Usage:
#   ./run_autoresearch.sh              # run until manually stopped (Ctrl+C)
#   ./run_autoresearch.sh 20           # run 20 experiments
#   ./run_autoresearch.sh 50 5.00      # run 50 experiments, max $5 per experiment
#
# Configuration: edit autoresearch.conf for project-specific settings.

set -uo pipefail
PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_DIR"

# Load project configuration
source "$PROJECT_DIR/autoresearch.conf"

MAX_EXPERIMENTS="${1:-0}"       # 0 = unlimited
BUDGET_PER_RUN="${2:-0}"       # max USD per experiment (0 = unlimited)
EXPERIMENT_NUM=0

# Ctrl+C kills everything cleanly (the whole process group)
trap 'echo ""; echo "Interrupted. Reverting model files..."; git checkout $MODEL_FILES 2>/dev/null; kill 0' INT

# Build disallowed tools list
DISALLOWED_TOOLS="Bash(sudo *),Bash(rm -rf *),Bash(pip install *),Bash(apt *),Bash(git push *),Bash(git config *)"
IFS=',' read -ra PROTECTED <<< "$PROTECTED_FILES"
for f in "${PROTECTED[@]}"; do
    DISALLOWED_TOOLS="$DISALLOWED_TOOLS,Edit($f)"
done

# Pre-compute baselines if not present
if [ ! -f output/baselines.json ]; then
    echo "=== Computing baselines (first run only) ==="
    $BASELINE_CMD
    echo ""
fi

# Launch agent from a sibling directory for separate project memory scope
AGENT_CWD="${PROJECT_DIR}_autoresearch_cwd"
mkdir -p "$AGENT_CWD"

echo "=== Autoresearch: $PROJECT_NAME ==="
echo "Budget per experiment: \$${BUDGET_PER_RUN}"
echo "Max turns per experiment: ${MAX_TURNS}"
echo "Max experiments: $([ "$MAX_EXPERIMENTS" -eq 0 ] && echo 'unlimited' || echo "$MAX_EXPERIMENTS")"
echo "Press Ctrl+C to stop."
echo ""

while true; do
    EXPERIMENT_NUM=$((EXPERIMENT_NUM + 1))

    if [ "$MAX_EXPERIMENTS" -gt 0 ] && [ "$EXPERIMENT_NUM" -gt "$MAX_EXPERIMENTS" ]; then
        echo "=== Reached max experiments ($MAX_EXPERIMENTS). Stopping. ==="
        break
    fi

    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  Experiment #${EXPERIMENT_NUM}  $(date '+%Y-%m-%d %H:%M:%S')"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

    # Summarize experiment history
    .venv/bin/python scripts/summarize_experiments.py 2>/dev/null

    LOG_LINES_BEFORE=$(wc -l < output/autoresearch.log 2>/dev/null || echo 0)

    cd "$AGENT_CWD"
    timeout "$CLAUDE_TIMEOUT" claude --add-dir "$PROJECT_DIR" \
        --append-system-prompt "IMPORTANT: Your working directory is NOT the project. First run: cd $PROJECT_DIR" \
        -p "$(cat "$PROJECT_DIR/docs/agent_prompt.md")" \
        --dangerously-skip-permissions \
        --disallowedTools "$DISALLOWED_TOOLS" \
        --max-turns "$MAX_TURNS" \
        $([ "$BUDGET_PER_RUN" != "0" ] && echo "--max-budget-usd $BUDGET_PER_RUN") \
        --no-session-persistence \
        2>&1 | tee -a "$PROJECT_DIR/output/autoresearch.log"

    EXIT_CODE=$?
    cd "$PROJECT_DIR"

    if [ "$EXIT_CODE" -eq 124 ]; then
        echo ""
        echo "  TIMEOUT: Experiment #${EXPERIMENT_NUM} killed after ${CLAUDE_TIMEOUT}s"
        echo "  Reverting model files to last committed state..."
        git checkout $MODEL_FILES 2>/dev/null
        echo "  timeout: experiment killed after ${CLAUDE_TIMEOUT}s" >> output/autoresearch.log
    fi

    LAST_LOG=$(tail -n +"$((LOG_LINES_BEFORE + 1))" output/autoresearch.log 2>/dev/null)

    if echo "$LAST_LOG" | grep -qi "out of.*usage\|resets.*Europe\|rate.limit\|token.limit"; then
        echo ""
        echo "  RATE LIMITED — waiting for reset..."
        git checkout $MODEL_FILES 2>/dev/null
        CURRENT_MIN=$(date +%M)
        REMAINING_MIN=$(( 60 - CURRENT_MIN + 5 ))
        echo "  $(date '+%H:%M') — sleeping ${REMAINING_MIN} minutes until past the next hour..."
        sleep $(( REMAINING_MIN * 60 ))
        echo "  Resuming at $(date '+%Y-%m-%d %H:%M:%S')"
    elif echo "$LAST_LOG" | grep -qi "Exceeded USD budget"; then
        echo ""
        echo "  BUDGET EXCEEDED — reverting and continuing..."
        git checkout $MODEL_FILES 2>/dev/null
    elif echo "$LAST_LOG" | grep -qi "API Error\|Internal server error\|502\|503\|529"; then
        echo ""
        echo "  API ERROR — retrying in 60 seconds..."
        git checkout $MODEL_FILES 2>/dev/null
        sleep 60
        EXPERIMENT_NUM=$((EXPERIMENT_NUM - 1))
    fi

    echo ""
    echo "Experiment #${EXPERIMENT_NUM} complete."
    echo ""

    sleep 2
done
