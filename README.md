# Ai Fuzzy Autocomplete (AFA)
CSci 4511 final project –Damani Stewart

Typo-tolerant command completion framed as A* search over an edit graph, comparing several algorithms.

## Usage
```
pip install -e .[dev]
afa gti -k 5 -a dijkstra --source path --stats
pytest

# benchmark all algorithms in csv file
python experiments/benchmark.py
```
Algorithms: `dijkstra`, `astar-length_diff`, `astar-seed`, `bruteforce`

