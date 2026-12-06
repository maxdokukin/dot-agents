import json
import os
import pty
import subprocess
import unittest

from common import HARNESS, SETUP, Case, run, slurp

POINTER = ("To personalise dot-agents, ask your agent to load the skill xewe_dot_agents "
           "(in Claude Code: /xewe_dot_agents) and tell it what you want.")


class SecretsChoice(Case):
    def home(self, *parts):
        return os.path.join(self.path("home"), *parts)

    def choices(self):
        path = self.home(".agents", ".choices")
        return slurp(path) if os.path.exists(path) else None

    def install(self, *args, env=None):
        r = run(["sh", SETUP, "--none", *args], env=env or self.env(), input="")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def install_on_terminal(self, answer, *args):
        master, slave = pty.openpty()
        proc = subprocess.Popen(["sh", SETUP, "--none", *args], env=self.env(), stdin=slave,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        os.close(slave)
        os.write(master, (answer + "\n").encode())
        out, _ = proc.communicate(timeout=60)
        os.close(master)
        self.assertEqual(proc.returncode, 0, out)
        return out

    def settings(self):
        return json.loads(slurp(self.home(".claude", "settings.json")))

    def apply_harness(self):
        r = run(["sh", HARNESS], env=self.env(), input="")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def guard_entries(self):
        pre = self.settings().get("hooks", {}).get("PreToolUse", [])
        return [e for e in pre if any("guardrails.sh" in h["command"] for h in e["hooks"])]

    def test_the_flag_records_the_choice(self):
        self.install("--secrets", "on", "--quiet")
        self.assertEqual(self.choices(), "secrets=on\n")
        self.install("--secrets", "off", "--quiet")
        self.assertEqual(self.choices(), "secrets=off\n")

    def test_a_bad_value_fails(self):
        for args in (["--secrets"], ["--secrets", "maybe"]):
            r = run(["sh", SETUP, *args], env=self.env(), input="")
            self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIsNone(self.choices())

    def test_no_terminal_means_no_question_and_no_record(self):
        r = self.install()
        self.assertNotIn("secret files", r.stdout)
        self.assertIsNone(self.choices())

    def test_a_terminal_is_asked_once(self):
        out = self.install_on_terminal("y")
        self.assertIn("Block agents from reading secret files", out)
        self.assertEqual(self.choices(), "secrets=on\n")
        out = self.install_on_terminal("n")
        self.assertNotIn("Block agents", out)
        self.assertEqual(self.choices(), "secrets=on\n")

    def test_any_answer_but_yes_means_off(self):
        self.install_on_terminal("")
        self.assertEqual(self.choices(), "secrets=off\n")

    def test_quiet_never_asks(self):
        out = self.install_on_terminal("y", "--quiet")
        self.assertEqual(out.strip(), "")
        self.assertIsNone(self.choices())

    def test_the_flag_wins_over_the_question(self):
        out = self.install_on_terminal("y", "--secrets", "off")
        self.assertNotIn("Block agents", out)
        self.assertEqual(self.choices(), "secrets=off\n")

    def test_the_record_is_not_in_the_manifest_and_survives_an_install(self):
        self.install("--secrets", "on", "--quiet")
        self.assertNotIn(".choices", slurp(self.home(".agents", ".manifest")))
        self.install("--quiet")
        self.assertEqual(self.choices(), "secrets=on\n")

    def test_update_never_asks_and_never_changes_the_record(self):
        env = self.env(XEWE_REPO=self.path("none"))
        self.install("--secrets", "on", "--quiet", env=env)
        r = run(["sh", SETUP, "--update"], env=env, input="")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.choices(), "secrets=on\n")
        os.unlink(self.home(".agents", ".choices"))
        master, slave = pty.openpty()
        proc = subprocess.Popen(["sh", SETUP, "--update"], env=env, stdin=slave,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        os.close(slave)
        out, _ = proc.communicate(timeout=60)
        os.close(master)
        self.assertEqual(proc.returncode, 0, out)
        self.assertNotIn("Block agents", out)
        self.assertIsNone(self.choices())
        r = run(["sh", SETUP, "--update", "--secrets", "on"], env=env, input="")
        self.assertEqual(r.returncode, 2)

    def test_the_pointer_line_ends_a_normal_install_only(self):
        r = self.install()
        self.assertEqual(r.stdout.strip().splitlines()[-1], POINTER)
        self.assertNotIn(POINTER, self.install("--quiet").stdout)
        env = self.env(XEWE_REPO=self.path("none"))
        r = run(["sh", SETUP, "--update"], env=env, input="")
        self.assertNotIn(POINTER, r.stdout)

    def test_the_harness_adds_the_hook_and_the_rules_when_on(self):
        self.install("--secrets", "on", "--quiet")
        r = self.apply_harness()
        self.assertIn("secrets  on", r.stdout)
        entries = self.guard_entries()
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["hooks"][0]["command"],
                         "bash " + self.home(".agents", "harnesses", ".claude", "guardrails.sh"))
        deny = self.settings()["permissions"]["deny"]
        self.assertIn("Read(**/.env)", deny)
        self.assertIn("Read(**/id_ed25519)", deny)
        self.assertFalse([d for d in deny if d.startswith("Bash(")])
        self.apply_harness()
        self.assertEqual(len(self.guard_entries()), 1)
        self.assertEqual(len(self.settings()["permissions"]["deny"]), len(deny))

    def test_the_harness_removes_exactly_its_own_entries_when_off(self):
        self.install("--secrets", "on", "--quiet")
        self.apply_harness()
        data = self.settings()
        data["permissions"]["deny"].append("Bash(rm -rf *)")
        data["hooks"]["PreToolUse"].append({"matcher": "Bash", "hooks": [{"type": "command", "command": "sh mine.sh"}]})
        with open(self.home(".claude", "settings.json"), "w") as f:
            json.dump(data, f)
        self.install("--secrets", "off", "--quiet")
        r = self.apply_harness()
        self.assertIn("secrets  off", r.stdout)
        self.assertEqual(self.guard_entries(), [])
        data = self.settings()
        self.assertEqual(data["permissions"]["deny"], ["Bash(rm -rf *)"])
        self.assertEqual([e["hooks"][0]["command"] for e in data["hooks"]["PreToolUse"]], ["sh mine.sh"])
        self.assertIn("SessionStart", data["hooks"])

    def test_no_record_means_no_hook_and_no_rules(self):
        self.install("--quiet")
        r = self.apply_harness()
        self.assertIn("secrets  off", r.stdout)
        data = self.settings()
        self.assertNotIn("PreToolUse", data["hooks"])
        self.assertNotIn("permissions", data)

    def test_the_harness_sets_nothing_else(self):
        self.install("--secrets", "on", "--quiet")
        self.apply_harness()
        data = self.settings()
        self.assertEqual(sorted(data), ["hooks", "permissions"])


if __name__ == "__main__":
    unittest.main()
