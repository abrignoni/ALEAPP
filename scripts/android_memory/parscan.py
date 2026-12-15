"""Run a scan function over a RAM dump in parallel, one slice per process.

A worker is a module-level function worker(m, start, end, *args) -> list that reports hits whose
anchor lies in [start, end). It may read past `end` (each worker maps the whole dump read-only),
so a structure that straddles a slice boundary is found by the slice its anchor is in, once.
Results come back in dump order. With one worker, or when processes cannot be started, the same
function runs in this process over the whole dump, so the output is identical either way.
"""
import importlib
import mmap
import os
import sys
from concurrent.futures import ProcessPoolExecutor

SLICE = 256 << 20


def _run(path, module, func, start, end, args):
    fn = getattr(importlib.import_module(module), func)
    with open(path, 'rb') as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        return fn(m, start, end, *args)


def workers():
    return max(1, min(8, (os.cpu_count() or 1)))


def scan(path, m, worker, args=(), nworkers=None):
    """path: the dump file (None to run in this process); m: its mmap; worker: a module-level function."""
    n = len(m)
    nworkers = nworkers or workers()
    if not path or nworkers == 1 or n <= SLICE:
        return worker(m, 0, n, *args)
    bounds = [(s, min(n, s + SLICE)) for s in range(0, n, SLICE)]
    out = []
    main = sys.modules.get('__main__')
    module = worker.__module__
    if module == '__main__':                     # a worker defined in the script that was run
        module = os.path.splitext(os.path.basename(main.__file__))[0]
    # A new process re-runs the main script of the parent unless the parent's main module has no
    # file. Hide it while the pool runs: in a GUI (ALEAPP) re-running the main script would open
    # another window per worker. Workers only need the module that holds the worker function.
    main_file = main.__dict__.pop('__file__', None) if main is not None else None
    try:
        with ProcessPoolExecutor(max_workers=nworkers) as ex:
            futs = [ex.submit(_run, path, module, worker.__name__, s, e, args) for s, e in bounds]
            for f in futs:
                out.extend(f.result())
    except (OSError, RuntimeError, ImportError) as err:         # no processes (e.g. a restricted host)
        print('    parallel scan unavailable (%s); scanning in one process' % err, flush=True)
        return worker(m, 0, n, *args)
    finally:
        if main_file is not None:
            main.__file__ = main_file
    return out
