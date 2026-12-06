import os
import shutil
import unittest

from common import EMAIL, REPO, SETUP, Case, run


def git(path, *args):
    r = run(["git", "-c", "user.name=t", "-c", "user.email=" + EMAIL, "-c", "commit.gpgsign=false",
             "-C", path, *args], env={"PATH": os.environ["PATH"], "GIT_CONFIG_GLOBAL": os.devnull,
                                      "GIT_CONFIG_SYSTEM": os.devnull})
    assert r.returncode == 0, r.stdout + r.stderr
    return r


class SourceRepo(Case):
    def make_repo(self, *parts):
        """A local repository that holds a copy of this working tree."""
        dst = self.path(*parts)
        shutil.copytree(REPO, dst, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        git(dst, "init", "-q", "-b", "main")
        git(dst, "add", "-A")
        git(dst, "commit", "-q", "-m", "x")
        return dst

    def update(self, github, starter, **extra):
        env = self.env(XEWE_USER="alice", XEWE_GITHUB=github, XEWE_STARTER=starter, **extra)
        r = run(["sh", SETUP, "--none", "--quiet"], env=env, input="")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return run(["sh", SETUP, "--update"], env=env, input="")

    def cache(self):
        return os.path.join(self.path("home"), ".cache", "xewe", "dot-agents")

    def origin(self):
        return git(self.cache(), "remote", "get-url", "origin").stdout.strip()

    def test_the_name_rule(self):
        for login, want in (("alice", "alice/dot-agents"), ("bob-2", "bob-2/dot-agents")):
            r = run(["sh", SETUP, "--source-repo", login], env=self.env())
            self.assertEqual(r.stdout.strip(), want)

    def test_the_own_repository_is_used_when_it_exists(self):
        github = self.path("gh")
        self.make_repo("gh", "alice", "dot-agents")
        starter = self.make_repo("starter")
        r = self.update(github, starter)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout, "")
        self.assertEqual(self.origin(), os.path.join(github, "alice", "dot-agents"))

    def test_the_starter_is_the_fallback_with_one_note(self):
        starter = self.make_repo("starter")
        r = self.update(self.path("gh"), starter)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(r.stdout.strip().splitlines()), 1, r.stdout)
        self.assertIn("installed the public starter", r.stdout)
        self.assertIn("<your login>/dot-agents", r.stdout)
        self.assertEqual(self.origin(), starter)

    def test_an_existing_cache_keeps_its_origin(self):
        starter = self.make_repo("starter")
        github = self.path("gh")
        self.update(github, starter)
        self.make_repo("gh", "alice", "dot-agents")
        r = self.update(github, starter)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.origin(), starter)

    def test_nothing_to_clone_is_a_note_and_exit_zero(self):
        r = self.update(self.path("gh"), self.path("no-starter"))
        self.assertEqual(r.returncode, 0)
        self.assertIn("cannot clone", r.stdout)
        self.assertFalse(os.path.exists(self.cache()))

    def test_xewe_repo_overrides_everything_and_never_falls_back(self):
        starter = self.make_repo("starter")
        r = self.update(self.path("gh"), starter, XEWE_REPO=self.path("missing"))
        self.assertEqual(r.returncode, 0)
        self.assertIn("cannot clone", r.stdout)
        self.assertFalse(os.path.exists(self.cache()))
        own = self.make_repo("own")
        r = self.update(self.path("gh"), starter, XEWE_REPO=own)
        self.assertEqual(self.origin(), own)

    def test_the_session_hook_accepts_the_own_checkout(self):
        sync = os.path.join(REPO, ".agents", "harnesses", ".claude", "sync.sh")
        for remote in ("https://github.com/bob/dot-agents", "git@github.com:carol/dot-agents.git"):
            project = self.path("p-" + str(abs(hash(remote))))
            os.makedirs(project)
            git(project, "init", "-q", "-b", "main")
            git(project, "remote", "add", "origin", remote)
            r = run(["sh", sync], env=self.env(), cwd=project, input="")
            self.assertEqual((r.returncode, r.stdout), (0, ""), remote)


if __name__ == "__main__":
    unittest.main()
