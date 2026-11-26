# Reproduce the evaluation evidence

Run from the repository root with the intended Python interpreter and installed
lint tools. These commands check the current checkout; record its revision and
working-tree changes. They do not certify the official remote or a future edit.

## Baseline checks

```sh
git status --short
git rev-parse HEAD
git remote -v
python3 -m unittest discover -s tests -v
python3 -m flake8 .
python3 -m mypy .
make lint
make lint-strict
make benchmark
```

`make benchmark` uses older subject targets. Run the comparison below to answer
the supplied sheet's separate performance questions. Speed is non-failing in
that sheet; a missing performance checkbox is not an invalid schedule.

## Compare against the sheet and independently replay

```sh
python3 - <<'PY'
from math import ceil
from pathlib import Path
from parse import InputParser
from graph import Graph
from route_finder import RouteFinder
from fleet_planner import FleetPlanner
from schedule_validator import ScheduleValidator

optima = {
    'easy/01_linear_path.txt': 4,
    'easy/02_simple_fork.txt': 4,
    'easy/03_basic_capacity.txt': 4,
    'medium/01_dead_end_trap.txt': 8,
    'medium/02_circular_loop.txt': 10,
    'medium/03_priority_puzzle.txt': 6,
    'hard/01_maze_nightmare.txt': 13,
    'hard/02_capacity_hell.txt': 16,
    'hard/03_ultimate_challenge.txt': 26,
}
all_margin = True
all_exact = True
for name, optimum in optima.items():
    data = InputParser(Path('maps') / name).parse()
    graph = Graph(data)
    lines = FleetPlanner(data, graph).choose_schedule(
        RouteFinder(graph).find_candidate_paths()
    )
    ScheduleValidator(data).validate(lines)
    actual = len(lines)
    ceiling = ceil(1.25 * optimum)
    all_margin &= actual <= ceiling
    all_exact &= actual == optimum
    print(name, 'valid', 'turns=', actual, 'optimum=', optimum,
          'ceiling=', ceiling, 'margin=', actual <= ceiling,
          'exact=', actual == optimum)
print('All nine within margin:', all_margin)
print('All nine exact:', all_exact)
name = Path('maps/challenger/01_the_impossible_dream.txt')
data = InputParser(name).parse()
graph = Graph(data)
lines = FleetPlanner(data, graph).choose_schedule(
    RouteFinder(graph).find_candidate_paths()
)
ScheduleValidator(data).validate(lines)
print('Challenger valid, turns=', len(lines),
      'sheet optimum=43, exact=', len(lines) == 43)
PY
```

At the audited baseline: required validity passes; all-margin False because
circular loop is 15 versus 13; all-exact False because loop is 15 versus10 and
priority puzzle7 versus6; challenger55 versus43.

## Explicit high-capacity and default-value probes

```sh
python3 - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
from parse import InputParser, ZoneKind
from graph import Graph
from route_finder import RouteFinder
from fleet_planner import FleetPlanner
from schedule_validator import ScheduleValidator

base = '''nb_drones: 1
start_hub: start 0 0
hub: middle 1 0
end_hub: end 2 0
connection: start-middle
connection: middle-end
'''
with TemporaryDirectory() as directory:
    path = Path(directory) / 'map.txt'
    path.write_text('# comment\n\n' + base, encoding='utf-8')
    data = InputParser(path).parse()
    assert data.hubs[0].metadata.zone is ZoneKind.NORMAL
    assert data.hubs[0].metadata.color is None
    assert data.hubs[0].metadata.max_drones == 1
    assert all(c.metadata.max_link_capacity == 1 for c in data.connections)
    assert data.start_hub.metadata.max_drones is None
    assert data.end_hub.metadata.max_drones is None
    wide = base.replace('nb_drones: 1', 'nb_drones: 200')
    wide = wide.replace('middle 1 0', 'middle 1 0 [max_drones=1000000]')
    wide = wide.replace('connection: start-middle',
                        'connection: start-middle [max_link_capacity=1000000]')
    wide = wide.replace('connection: middle-end',
                        'connection: middle-end [max_link_capacity=1000000]')
    path.write_text(wide, encoding='utf-8')
    data = InputParser(path).parse()
    graph = Graph(data)
    lines = FleetPlanner(data, graph).choose_schedule(
        RouteFinder(graph).find_candidate_paths()
    )
    ScheduleValidator(data).validate(lines)
    assert len(lines) == 2
    assert all(len(line.split()) == 200 for line in lines)
    for value in ('0', '-1', 'bad'):
        variants = [
            base.replace('middle 1 0', f'middle 1 0 [max_drones={value}]'),
            base.replace('connection: start-middle',
                         f'connection: start-middle [max_link_capacity={value}]'),
        ]
        for text in variants:
            path.write_text(text, encoding='utf-8')
            result = subprocess.run(
                [sys.executable, 'main.py', str(path)],
                capture_output=True, text=True, timeout=5,
            )
            assert result.returncode == 1 and not result.stdout
            assert result.stderr.startswith('Error:')
            assert 'Traceback' not in result.stderr
print('Defaults, high capacities, and invalid capacities passed.')
PY
```

## Manual demonstration and Makefile inspection

```sh
python3 main.py examples/one_drone_linear.txt
python3 main.py examples/one_drone_restricted.txt
make visualize MAP=maps/easy/02_simple_fork.txt
make -n install run debug clean lint
```

The last command prints recipes, not evidence that they executed. The audit
also executed run/debug/clean in a disposable **local** clone. To reproduce
that safely, make a fresh temporary clone of the local repository, inspect
its scripts, and run those targets there. Do not run cleanup against someone
else's work or claim a local clone verified the Vogsphere repository.

In a real terminal, ensure NO_COLOR is unset and TERM is not dumb for the
color demonstration. Observe waits, restricted transit, delivery, and Ctrl-C
cursor restoration. In redirected output, plain frames and no delay are expected.

## Human checks that commands cannot replace

Confirm learner identity/presence, official repository contents and permitted
file scope, explain the class/helper boundaries, and perform the timed usage
feature modification. For practice, use the examiner pack and record only what
was actually demonstrated. A green shell command is not a substitute for these
parts of the evaluation.
