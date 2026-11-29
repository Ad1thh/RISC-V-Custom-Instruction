#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

BUILD_DIR="${BUILD_DIR:-build}"
mkdir -p "$BUILD_DIR"

iverilog -Wall -o "$BUILD_DIR/sim.vvp" rtl/picorv32.v tb/testbench.v

SIM_OUT="$(vvp "$BUILD_DIR/sim.vvp" +noerror)"
echo "$SIM_OUT"

if ! echo "$SIM_OUT" | grep -q "ALL TESTS PASSED\."; then
    echo "ERROR: Verification failed (missing 'ALL TESTS PASSED.')." >&2
    exit 1
fi
