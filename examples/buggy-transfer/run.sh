#!/usr/bin/env bash
# Runs the tests, shows the bug, and checks the proofs. ANTT is the antt folder of the Rattle clone.
set -euo pipefail
ANTT=${ANTT:-$HOME/rattle/antt}
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1

echo "1. Unit tests, both versions:"
python3 -m unittest -q test_bank

echo "2. The buggy version, 50 from account 0 to account 0:"
python3 -c "
from bank import transfer_buggy
b = [100]; transfer_buggy(b, 0, 0, 50); print('   before 100, after', sum(b)); assert sum(b) == 150"

work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
cp -r src "$work"
cat > "$work/antt-project.json" <<J
{"name": "transfer", "mounts": {"std": "$ANTT/lib", "native": "$ANTT/lib/native"}, "native-extensions": ["nat"]}
J
cd "$work"

echo "3. Proofs for the corrected version, and the counterexample:"
"$ANTT/target/release/antt" check src/Bank.antt

echo "4. The same proof for the buggy version:"
status=0; "$ANTT/target/release/antt" check src/Refused.antt > out.txt 2>&1 || status=$?
cat out.txt
# The reason must be the arithmetic. A scope or syntax error also gives status 1.
[ "$status" = 1 ] && grep -q "omega" out.txt && ! grep -qE "Scope:|Parse|Layout" out.txt
echo "PASS: AnTT accepted the corrected version and refused the buggy version."
