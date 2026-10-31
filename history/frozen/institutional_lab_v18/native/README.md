# Native PufferLib 5 prototype

This is an **actual native environment API integration**, not a Gym wrapper.
It deliberately ports only the mine-only two-jurisdiction subspace of the Python
accounting reference. It does not yet port harvesting, construction, demographics,
institutional mutation or the full simulation.

## Verified dependency pin

PufferAI/PufferLib commit `ea7f989371270d2948f96728bda8aec5e7634a4c`:
https://github.com/PufferAI/PufferLib/tree/ea7f989371270d2948f96728bda8aec5e7634a4c

Unmodified `src/pufferenv.h`, `src/ini.h`, `src/puffercpu.c` and
`config/default.ini` are vendored with the upstream MIT license. Raylib's
unmodified 5.5 public header and license are vendored from its official release:
https://github.com/raysan5/raylib/tree/5.5

`vendor-sha256.txt` records exact header/backend hashes. Upstream's `build.sh`
at this pin references a missing `src/puffercpu.h` in its CPU branch; the provided
backend check compiles the existing upstream `src/puffercpu.c` directly.

## Model and interfaces

One `Env` contains two interacting jurisdictions, represented by two agent slots.
Independent environment instances are independent worlds, not isolated societies.
Each agent selects 0–12 mineral units to mine. Site A needs three energy units per
unit, B one; they compete for the same 40-unit solar budget. Each starts with 100
ore, 10 solar generators (20 embodied mineral units), 50 biomass and 100 labor.
The native subspace has no food, harvest or capital changes, so its conserved
mineral total is 240 including generators. Growth is the same integer rule as the
Python reference. A jointly infeasible batch is rejected atomically, without growth
or elapsed physical time. There is no positional first-mover allocation advantage.

Observations are own ore/material/biomass, last shared energy use, and a rejection
flag, normalized to roughly 0–1. They are not a claim of validated information
structure. Rewards are produced material divided by 12, an economic return, not a
bonus for failure of any political system or a biological fitness proxy.

`puf_init`, `puf_reset`, `puf_step`, `puf_log`, `puf_render`, and `puf_close` use the
pinned upstream types. Rendering is intentionally a no-op. Episodes reset after
eight **successful** physical ticks and emit terminal flags while returning reset
observations. Repeated infeasible proposals can stall an episode indefinitely;
this matches atomic reference rejection but needs an explicit decision-time limit
before large training runs. The 100-ore default cannot exhaust within one episode;
the smoke harness additionally tests depleted ore by constructing a valid state
with three ore and 97 material.

## Reproduce verification

From the project root:

```
./native/check.sh
```

Requires a C compiler and Python 3, no external Python dependencies. Compiles
against actual vendored PufferLib headers, runs AddressSanitizer/UBSan smoke tests,
169 exhaustive one-tick differential cases and 500 seeded multi-step cases with
rejections and resets. LeakSanitizer is disabled because this execution runtime
uses ptrace, which LeakSanitizer does not support. That is not a leak-free claim.
C `assert` checks are diagnostics and can be disabled by `NDEBUG`; these tests run
with assertions enabled. Python accounting and Lean proofs remain separate.

For the actual pinned upstream CPU evaluation backend, download and extract the
official raylib 5.5 Linux archive, then run:

```
RAYLIB_DIR=/path/to/raylib-5.5_linux_amd64 ./native/check_backend.sh
```

Official archive:
https://github.com/raysan5/raylib/releases/download/5.5/raylib-5.5_linux_amd64.tar.gz

This links against the system X11 runtime and the official raylib static library.
The recorded run completed 16 episodes / 128 steps / two agents, with **no trained
weights** (zero actions, zero reward). This verifies real backend execution, not
learning quality. `backend-verification.txt` and `verification.txt` contain output.
No CUDA compiler or NVIDIA GPU was available; GPU training was not run.

## Integration into an upstream checkout

Copy `institutional.h` to `ocean/institutional/institutional.h`, and
`config/institutional.ini` to the upstream config directory. The normal trainer
uses this native CPU environment from parallel rollout workers. GPU training and
full trainer build remain unverified; use the pinned revision and run its build
and training checks on an equipped machine before claiming training support.
