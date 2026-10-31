#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
LEAN=${LEAN:-lean}
"$LEAN" --version | grep -F 'version 4.19.0,'
sources=(StabilityLimits.lean LinearTail.lean GeometricCutoff.lean RationalTailDecay.lean)
audits=(Audit.lean)
regressions=(Regression.lean)
if grep -En '\b(sorry|admit|axiom|unsafe|native_decide)\b' "${sources[@]}" "${regressions[@]}" "${audits[@]}"; then
  echo 'Unexpected proof escape hatch or axiom declaration.' >&2
  exit 1
fi
# Every named theorem must be audited, with neither omissions nor extra entries.
diff -u <(awk '
  /^namespace / { depth++; ns[depth]=$2 }
  /^end([ ]|$)/ { depth-- }
  /^theorem / { name=$2; for (i=depth; i>0; i--) name=ns[i] "." name; print name }
' "${sources[@]}" | sort) \
  <(awk '/^#print axioms / { print $3 }' "${audits[@]}" | sort)
"$LEAN" -o StabilityLimits.olean StabilityLimits.lean
LEAN_PATH=. "$LEAN" -o LinearTail.olean LinearTail.lean
LEAN_PATH=. "$LEAN" -o GeometricCutoff.olean GeometricCutoff.lean
LEAN_PATH=. "$LEAN" -o RationalTailDecay.olean RationalTailDecay.lean
LEAN_PATH=. "$LEAN" Audit.lean | tee audit.log
if grep -Eq 'sorryAx|Lean.ofReduceBool|Lean.trustCompiler' audit.log; then
  echo 'Untrusted proof dependency in audit.' >&2
  exit 1
fi
# Reject all nonstandard dependencies, not only known proof escape hatches.
awk '/depends on axioms:/ {
  while (index($0, "]") == 0 && (getline nextline) > 0) $0=$0 " " nextline
  sub(/^.*\[/, ""); sub(/\].*$/, ""); n=split($0,a,/,[[:space:]]*/)
  for (i=1; i<=n; i++) if (a[i] != "propext" && a[i] != "Classical.choice" && a[i] != "Quot.sound") {
    print "Unexpected axiom dependency: " a[i] > "/dev/stderr"; bad=1
  }
} END { exit bad }' audit.log
for regression in "${regressions[@]}"; do LEAN_PATH=. "$LEAN" "$regression"; done
python3 -m unittest discover -s . -p 'test_*.py' -v
