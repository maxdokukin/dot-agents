"""Runs every test of dot-agents: python3 tests/run.py. The suites run in parallel."""
import concurrent.futures
import os
import subprocess
import sys
import time

here = os.path.dirname(os.path.abspath(__file__))
suites = sorted(f[:-3] for f in os.listdir(here) if f.startswith("test_") and f.endswith(".py"))


def run_suite(name):
    start = time.time()
    r = subprocess.run([sys.executable, "-W", "error::ResourceWarning", "-m", "unittest", name],
                       cwd=here, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return name, r.returncode, r.stdout, time.time() - start


start = time.time()
failed = []
with concurrent.futures.ThreadPoolExecutor(max_workers=len(suites)) as pool:
    for name, code, out, took in pool.map(run_suite, suites):
        last = out.strip().splitlines()[-1] if out.strip() else ""
        print("%-20s %-6s %5.1fs  %s" % (name, "ok" if code == 0 else "FAILED", took, last))
        if code:
            failed.append(name)
            print(out)
total = time.time() - start
print("%d suites, %d failed, %.1fs" % (len(suites), len(failed), total))
sys.exit(1 if failed else 0)
