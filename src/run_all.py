"""Run every model / task / seed combination through main.py.

Usage (from the src folder, with the virtual environment active):
    python run_all.py                         # full grid: 3 tasks x 3 seeds x 5 models = 45 runs
    python run_all.py --models medium         # just the medium CNN (9 runs)
    python run_all.py --tasks 19 --seeds 1    # just the 19-class task, seed 1
    python run_all.py --models small rf       # only some models
    python run_all.py --dry-run               # print the runs without starting them
    python run_all.py --tasks 2 -- --epochs 1 # anything after "--" is passed to main.py

Runs that already have a row in results/run_summary.csv are skipped, so if the
script is interrupted (crash, reboot, Ctrl+C) just run the same command again.
Use --rerun to run them anyway. All output is also appended to results/run_log.txt.
On macOS the computer is kept awake (caffeinate) until the script finishes.
"""
import argparse
import csv
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_RESULTS = os.path.normpath(os.path.join(SRC_DIR, "..", "results"))


def completed_runs(summary_path):
    """(model, class_config, seed) combinations already in run_summary.csv."""
    if not os.path.exists(summary_path):
        return set()
    with open(summary_path, newline="") as f:
        return {(r["model"], int(r["class_config"]), int(r["seed"])) for r in csv.DictReader(f)}


def fmt(seconds):
    h, rem = divmod(int(seconds), 3600)
    return f"{h}h {rem // 60:02d}m" if h else f"{rem // 60}m {rem % 60:02d}s"


def run_and_tee(cmd, log):
    """Run cmd, streaming its output to the terminal and the log file."""
    env = dict(os.environ, PYTHONUNBUFFERED="1")
    proc = subprocess.Popen(cmd, cwd=SRC_DIR, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    try:
        while True:
            chunk = os.read(proc.stdout.fileno(), 4096)
            if not chunk:
                break
            sys.stdout.buffer.write(chunk)
            sys.stdout.flush()
            log.write(chunk)
            log.flush()
        return proc.wait()
    except KeyboardInterrupt:
        proc.terminate()
        proc.wait()
        raise


def main():
    ap = argparse.ArgumentParser(description="Run main.py for every model/task/seed combination.",
                                 usage="python run_all.py [options] [-- extra main.py args]")
    ap.add_argument("--tasks", type=int, nargs="+", default=[2, 6, 19], choices=[2, 6, 19])
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3])
    ap.add_argument("--models", nargs="+", default=["small", "medium", "original", "rf", "rf_full"],
                    choices=["small", "medium", "original", "rf", "rf_full"])
    ap.add_argument("--results_dir", default=DEFAULT_RESULTS)
    ap.add_argument("--rerun", action="store_true", help="also run combinations that already have results")
    ap.add_argument("--dry-run", action="store_true", help="list the runs and exit")
    argv = sys.argv[1:]
    extra = argv[argv.index("--") + 1:] if "--" in argv else []
    args = ap.parse_args(argv[:argv.index("--")] if "--" in argv else argv)

    done = set() if args.rerun else completed_runs(os.path.join(args.results_dir, "run_summary.csv"))
    plan = [(m, t, s) for t in args.tasks for s in args.seeds for m in args.models]
    todo = [p for p in plan if p not in done]

    print(f"{len(plan)} runs planned, {len(plan) - len(todo)} already done, {len(todo)} to run.")
    for m, t, s in plan:
        print(f"  {'skip' if (m, t, s) not in todo else 'run '}  --model {m:<8} --class_config {t:<2} --seed {s}")
    if args.dry_run or not todo:
        return

    if sys.platform == "darwin" and shutil.which("caffeinate"):
        # keep the Mac awake for as long as this script is running
        subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])

    os.makedirs(args.results_dir, exist_ok=True)
    log_path = os.path.join(args.results_dir, "run_log.txt")
    results = []
    grid_start = time.time()
    with open(log_path, "ab") as log:
        for i, (m, t, s) in enumerate(todo, 1):
            cmd = [sys.executable, "main.py", "--model", m, "--class_config", str(t), "--seed", str(s),
                   "--results_dir", args.results_dir, *extra]
            header = (f"\n{'=' * 78}\n[{i}/{len(todo)}] {datetime.now():%Y-%m-%d %H:%M:%S}  "
                      f"{' '.join(cmd[1:])}\n{'=' * 78}\n")
            print(header, end="", flush=True)
            log.write(header.encode())
            start = time.time()
            try:
                code = run_and_tee(cmd, log)
            except KeyboardInterrupt:
                print("\nStopped by Ctrl+C. Re-run the same command to continue where it left off.")
                break
            elapsed = time.time() - start
            results.append((m, t, s, code, elapsed))
            status = "OK" if code == 0 else f"FAILED (exit code {code})"
            remaining = (time.time() - grid_start) / i * (len(todo) - i)
            msg = f"--> {status} in {fmt(elapsed)}.  Rough time left: {fmt(remaining)}\n"
            print(msg, end="", flush=True)
            log.write(msg.encode())

    print(f"\n{'=' * 78}\nFinished {len(results)} runs in {fmt(time.time() - grid_start)}")
    for m, t, s, code, elapsed in results:
        print(f"  {'OK    ' if code == 0 else 'FAILED'}  {m:<8} class_config={t:<2} seed={s}  {fmt(elapsed)}")
    failed = [r for r in results if r[3] != 0]
    if failed:
        print(f"{len(failed)} runs failed; see {log_path}. Re-running this command retries only the "
              f"runs without results.")
    print(f"Results: {args.results_dir}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
