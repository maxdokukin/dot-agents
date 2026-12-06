import unittest

from common import Case, guard

A, B = "allow", "block"

BASH = [
    ("cat .env", B),
    ("cat config/.env.production", B),
    ("cat .env.local", B),
    ("cat .env.example", A),
    ("cat .env.sample", A),
    ("ls ~/.ssh/id_ed25519", B),
    ("ssh-add ~/.ssh/id_rsa", B),
    ("cat id_rsa.pub", A),
    ("openssl x509 -in site.pem", B),
    ("cp server.key /tmp/x", B),
    ("unzip bundle.p12", B),
    ("cat cert.pfx", B),
    ("ls -la", A),
    ("echo environment", A),
    ("cat README.md", A),
    ("git status", A),
    ("git push origin main", A),
]

FILES = [
    ("Read", {"file_path": "/work/.env"}, B),
    ("Read", {"file_path": "/work/.env.staging"}, B),
    ("Read", {"file_path": "/work/.env.example"}, A),
    ("Read", {"file_path": "/work/server.key"}, B),
    ("Edit", {"file_path": "/work/id_rsa"}, B),
    ("Write", {"file_path": "/work/id_ed25519"}, B),
    ("Grep", {"path": "/work", "glob": "*.pem", "pattern": "x"}, B),
    ("Grep", {"path": "/work", "pattern": ".env"}, A),
    ("NotebookEdit", {"notebook_path": "/work/secrets.pfx"}, B),
    ("Read", {"file_path": "/work/README.md"}, A),
    ("Read", {"file_path": "/work/.git/config"}, A),
    ("Write", {"file_path": "/work/src/main.py"}, A),
]


class GuardTest(Case):
    def verdict(self, tool, **tool_input):
        r = guard(self.env(), tool, **tool_input)
        self.assertIn(r.returncode, (0, 2), r.stderr)
        if r.returncode == 2:
            self.assertTrue(r.stderr.startswith("Blocked by guardrail: "), r.stderr)
            return B
        self.assertEqual(r.stderr, "")
        return A

    def test_bash(self):
        for command, expected in BASH:
            with self.subTest(command=command):
                self.assertEqual(self.verdict("Bash", command=command), expected)

    def test_file_tools(self):
        for tool, args, expected in FILES:
            with self.subTest(tool=tool, args=args):
                self.assertEqual(self.verdict(tool, **args), expected)

    def test_messages(self):
        r = guard(self.env(), "Bash", command="cat .env")
        self.assertEqual(r.stderr.strip(),
                         "Blocked by guardrail: this command references a secret file (.env / key file).")
        r = guard(self.env(), "Read", file_path="/w/a.pem")
        self.assertEqual(r.stderr.strip(),
                         "Blocked by guardrail: access to secret files (.env / key files) is disabled.")

    def test_an_unknown_tool_or_empty_input_passes(self):
        self.assertEqual(self.verdict("WebFetch", url="https://example.org"), A)
        self.assertEqual(self.verdict("Bash"), A)


if __name__ == "__main__":
    unittest.main()
