"""Explore one replacement and two single-shot publications in an atomic store."""

import argparse
from collections import deque
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class State:
    generation: int = 1
    predecessor_done: bool = False
    successor_done: bool = False
    publication: tuple = ()  # Publishing ticket and generation at the time of the write.


def transitions(state, guarded):
    if state.generation == 1:
        yield "admit successor", replace(state, generation=2)
    if not state.predecessor_done:
        after_attempt = replace(state, predecessor_done=True)
        if not guarded or state.generation == 1:
            after_attempt = replace(after_attempt, publication=(1, state.generation))
        yield "publish predecessor", after_attempt
    if state.generation == 2 and not state.successor_done:
        yield "publish successor", replace(
            state, successor_done=True, publication=(2, state.generation)
        )


def explore(guarded):
    start = State()
    paths = deque([(start, ())])
    seen = {start}
    while paths:
        current, path = paths.popleft()
        if current.publication and current.publication[0] != current.publication[1]:
            return seen, path
        for action, successor in transitions(current, guarded):
            if successor not in seen:
                seen.add(successor)
                paths.append((successor, (*path, action)))
    return seen, None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--unguarded", action="store_true",
                        help="allow the predecessor to write after replacement")
    args = parser.parse_args()
    seen, violation = explore(guarded=not args.unguarded)
    if violation is not None:
        print("Stale write reachable:", " -> ".join(violation))
        return 1
    print(f"Checked all {len(seen)} reachable states. No stale write within the model.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
