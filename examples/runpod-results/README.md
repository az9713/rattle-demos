# RunPod results: P6, P7, P8, P9 and the backend recheck

These are the logs, scripts, Rattle and AnTT code, and hashes from one RunPod CPU Pod (8 vCPUs of an AMD EPYC 9655), 2026-12-20 23:02 to 2026-12-21 02:07 UTC. Upstream Rattle commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`.

Read the results page: <https://az9713.github.io/rattle-demos/guides/runpod-results.html>

| Folder or file | Contents |
|---|---|
| `scripts/` | `setup.sh` (the Pod setup), and `inline-commands.md` (the commands that ran without a script file) |
| `p6/` | The compiler build: script, log, time, memory log, hashes, stage 4 against stage 5 |
| `p7/` | The `p7_transfer` crate (`src/`), the correct and buggy bodies, `bug.diff`, the open goals, all logs |
| `p8/` | The zlib build and timing scripts, the C drivers for zlib and libdeflate, `bench.log`, hyperfine JSON |
| `p9/` | The `lab` scene, the render script, times, and the refusal of `lab_fight`. The pictures are in `docs/guides/images/p9/` |
| `recheck/` | The backend recheck script, the patched `caches.sh`, logs and time |
| `changes.diff` | All changes to the upstream tree |
| `hashes.txt`, `hashes2.txt` | SHA-256 of each file on the Pod |

The compiled programs and the pictures are not in this folder, so their lines in `hashes.txt` and `hashes2.txt` fail in `sha256sum -c`.
