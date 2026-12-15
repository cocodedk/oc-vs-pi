# oc-vs-pi

A small benchmark harness that runs `opencode` and `pi` on the same coding task. Each agent works in its own sandbox (`boxes/opencode-box`, `boxes/pi-box`) on a fresh git repository copied from `seed/`, and `report.py` reads their JSON event streams to print the model, seconds, pi's price estimate, token counts and how many of the 46 hidden checks (`hidden/check.py`) pass.

## Website
- [English](https://oc-vs-pi.cocode.dk/)
- [فارسی (Persian)](https://oc-vs-pi.cocode.dk/fa/)

## Features
- One task (`prompt.md`), one model, one seed repository for both agents.
- Sandbox wrappers built on `srt`, so each agent sees only its repository and its own config.
- `report.py` reads both JSON event streams and reports seconds, model calls, tokens and pi's price estimate.
- 46 hidden checks cover known conversions, round-trip 1 to 3999 and `ValueError` on invalid input.
- Bilingual project page with WebMCP tools and a site `llms.txt`.

## Build from Source

### Requirements
- `opencode` CLI, logged in.
- `pi` CLI, logged in.
- `srt` sandbox plus the `agent-box.sh` script sourced by both files in `boxes/`.
- `bash`, `python3`, `bc`, `git`, `timeout` (GNU coreutils) and `gio` (GLib, for `gio trash`): Linux.
- `agent-box.sh` from the agent-sandboxing skill: both files in `boxes/` source it from an absolute path near the top; change that line to where your copy is.
- The same model in both agents: `run.sh` passes opencode the model of its latest session and pi uses the model picked in pi, so pick the same model and thinking level in each first. `opencode.model` in the output folder records what opencode got; `report.py` prints both.

### Run
```sh
git clone https://github.com/cocodedk/oc-vs-pi.git
cd oc-vs-pi
./run.sh            # writes runs/
python3 report.py   # reads runs/, prints one bullet per agent
```
`./run.sh rounds` writes into `rounds/` instead of `runs/`. Check one solution directly with `python3 -I hidden/check.py runs/opencode`.

### Checks
```sh
shellcheck .githooks/* scripts/install-hooks.sh
shellcheck -S error run.sh boxes/opencode-box boxes/pi-box
ruff check --select F,E9 report.py hidden/check.py
python3 -m py_compile report.py hidden/check.py
```

`runs/` and `rounds/` are git-ignored on purpose: the logs hold private configuration, so they stay local. CI runs only the static checks above because the agents need logins.

## Results
Five rounds, one task, one model (`opencode-go/deepseek-v4.1-flash`, max thinking):

| round | opencode s | pi s | opencode calls | pi calls | hidden checks |
|---|---|---|---|---|---|
| 1 | 43 | 30 | 4 | 2 | 46/46 both |
| 2 | 16 | 20 | 3 | 3 | 46/46 both |
| 3 | 43 | 23 | 4 | 3 | 46/46 both |
| 4 | 17 | 31 | 3 | 4 | 46/46 both |
| 5 | 26 | 20 | 3 | 3 | 46/46 both |

- Input tokens per run: opencode about 4k to 5k, pi about 8.5k to 9.7k.
- Cost: both ran on the same opencode-go subscription, so nothing was paid per run; opencode records $0.0000 and pi computes its own list-price estimate of about $0.002 per run (not money spent).
- Five rounds, one task and one model show both agents solved the task every time. They do not crown a winner.

## Architecture
```
run.sh            runs both agents, fresh repo per run
boxes/            sandbox wrappers: opencode-box, pi-box
prompt.md         the task both agents receive
seed/             starting repository copied for each run
hidden/check.py   46 hidden checks on the produced roman.py
report.py         summarizes runs/ event streams
runs/             git-ignored local output
rounds/           git-ignored recorded rounds
website/          bilingual project page, WebMCP module and fonts
```

| Part | Stack |
|---|---|
| Harness | Bash, Python 3 standard library |
| Sandbox | `srt`, `agent-box.sh` |
| CI | GitHub Actions |
| Website | Static HTML, CSS, JS |

The site's WebMCP tools live in `website/webmcp.js`: `describe` returns the page outline and `get_results` returns the rounds table as JSON. WebMCP is a browser draft, so the module is a no-op without `document.modelContext`.

## Author

**Babak Bandpey**. [Cocode](https://cocode.dk) | [LinkedIn](https://linkedin.com/in/babakbandpey) | [GitHub](https://github.com/cocodedk)

## License

Apache-2.0 | © 2026 [Cocode](https://cocode.dk) | Created by [Babak Bandpey](https://linkedin.com/in/babakbandpey)
