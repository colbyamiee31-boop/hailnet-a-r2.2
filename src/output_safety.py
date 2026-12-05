"""Standard-library output reservation. No scientific imports or calculations."""
from pathlib import Path

def reserve_new_output(output, protected_roots=()):
    target = Path(output).resolve()
    for root in protected_roots:
        root = Path(root).resolve()
        if target == root or root in target.parents or target in root.parents:
            raise ValueError(f'Output overlaps a protected input/source tree: {target}')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.mkdir(exist_ok=False)
    return target
