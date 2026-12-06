import json
import os
import shutil
import subprocess
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETUP = os.path.join(REPO, "setup.sh")
GUARD = os.path.join(REPO, ".agents", "harnesses", ".claude", "guardrails.sh")
HARNESS = os.path.join(REPO, ".agents", "harnesses", ".claude", "setup.sh")
EMAIL = "owner@example.org"


def slurp(path):
    with open(path) as f:
        return f.read()


def run(cmd, env=None, cwd=None, input=None, timeout=60):
    return subprocess.run(cmd, env=env, cwd=cwd, input=input, text=True, timeout=timeout,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="dot-agents-test-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def path(self, *parts):
        return os.path.join(self.tmp, *parts)

    def env(self, **extra):
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("GIT_", "XEWE_", "GH_", "GITHUB_"))}
        home = self.path("home")
        os.makedirs(home, exist_ok=True)
        env.update(HOME=home, XDG_CACHE_HOME=os.path.join(home, ".cache"),
                   GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull,
                   GIT_TERMINAL_PROMPT="0", XEWE_USER="alice")
        env.update(extra)
        return env


def guard(env, tool, **tool_input):
    payload = json.dumps({"tool_name": tool, "tool_input": tool_input})
    return run(["bash", GUARD], env=env, input=payload)
