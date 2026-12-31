#!/usr/bin/env python3
"""Gate for release.py, on throwaway repositories: a file new in a release reaches the Codex copy wherever it
stands, `check` fails while one is missing, and only what LEFT_OUT names stays out.

  python3 scripts/test_release.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RELEASE = Path(__file__).resolve().parent / "release.py"
PLUGIN = "demo"
MARKET_JSON = ".claude-plugin/marketplace.json"


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="release-test-"))
        self.addCleanup(shutil.rmtree, self.root)
        self.env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "PATH": f"{self.root / 'bin'}:{os.environ['PATH']}"}
        for who in ("AUTHOR", "COMMITTER"):
            self.env |= {f"GIT_{who}_NAME": "t", f"GIT_{who}_EMAIL": "t@example.com"}
        self.source = self.repository("source")
        self.market = self.repository("market")
        gh = self.root / "bin" / "gh"
        gh.parent.mkdir()
        gh.write_text("#!/bin/sh\necho v2.0.0\n")
        gh.chmod(0o755)

        self.release("1.0.0", {"README.md": "1", "skills/a/SKILL.md": "a", "hooks/run.sh": "1", "hooks/old.sh": "x",
                               "packaging/antigravity/plugin.json": "{}", ".github/ISSUE.md": "i"})
        self.write(self.market, {
            "scripts/release.py": RELEASE.read_text(),
            MARKET_JSON: json.dumps({"plugins": [{"name": PLUGIN, "version": "1.0.0"}]}, indent=2),
            **{f"plugins/{PLUGIN}/{f}": (self.source / f).read_text()
               for f in (".claude-plugin/plugin.json", ".codex-plugin/plugin.json", "README.md", "skills/a/SKILL.md", "hooks/run.sh", "hooks/old.sh")},
        })
        self.push(self.market, "Publish 1.0.0")

    def git(self, repo, *args):
        return subprocess.run(["git", "-C", str(repo), *args], env=self.env, check=True, capture_output=True, text=True).stdout

    def repository(self, name):
        origin, repo = self.root / f"{name}.git", self.root / name
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(origin)], env=self.env, check=True)
        subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], env=self.env, check=True)
        self.git(repo, "remote", "add", "origin", str(origin))
        return repo

    def write(self, repo, files):
        for name, text in files.items():
            path = repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)

    def push(self, repo, message):
        self.git(repo, "add", "-A", "-f")
        self.git(repo, "commit", "-q", "-m", message)
        self.git(repo, "push", "-q", "origin", "main", "--follow-tags")

    def release(self, version, files, dropped=()):
        manifest = json.dumps({"name": PLUGIN, "version": version})
        self.write(self.source, {**files, ".claude-plugin/plugin.json": manifest, ".codex-plugin/plugin.json": manifest})
        for name in dropped:
            (self.source / name).unlink()
        self.git(self.source, "add", "-A", "-f")
        self.git(self.source, "commit", "-q", "-m", f"Release {version}")
        self.git(self.source, "tag", "-a", f"v{version}", "-m", version)
        self.git(self.source, "push", "-q", "origin", "main", "--follow-tags")

    def run_release(self, command, *args):
        return subprocess.run([sys.executable, "-B", str(self.market / "scripts" / "release.py"), command, PLUGIN, str(self.source), *args],
                              env=self.env, capture_output=True, text=True)

    def copy(self):
        prefix = f"plugins/{PLUGIN}/"
        return {f[len(prefix):] for f in self.git(self.market, "ls-files", "--", prefix).splitlines()}

    NEW = {"scripts/lib/rules.js", "hooks/lib/part.sh", "hooks/new.sh", "skills/b/SKILL.md", "NOTICE", "locales/ko.json"}

    def second_release(self):
        self.release("2.0.0", {"README.md": "2", ".github/PULL.md": "p", "packaging/other.json": "{}", **{f: f for f in self.NEW}}, dropped=["hooks/old.sh"])
        done = self.run_release("sync", "--version", "2.0.0")
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_new_files_reach_the_copy_wherever_they_stand(self):
        self.second_release()
        self.assertEqual(self.copy(), {".claude-plugin/plugin.json", ".codex-plugin/plugin.json", "README.md", "skills/a/SKILL.md", "hooks/run.sh"} | self.NEW)
        self.push(self.market, "Publish 2.0.0")
        done = self.run_release("check")
        self.assertIn("RELEASED: every step is done.", done.stdout, done.stderr)

    def test_check_fails_while_a_new_file_is_missing(self):
        self.second_release()
        for name in ("hooks/lib/part.sh", "NOTICE"):
            self.git(self.market, "rm", "-q", "-f", "--", f"plugins/{PLUGIN}/{name}")
        self.push(self.market, "Publish 2.0.0 without two files")
        done = self.run_release("check")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("2 files differ or are missing", done.stdout)
        self.assertIn("hooks/lib/part.sh", done.stdout)

    def test_a_file_the_copy_holds_stays_even_under_a_name_left_out(self):
        self.write(self.market, {f"plugins/{PLUGIN}/.github/ISSUE.md": "old"})
        self.push(self.market, "The copy holds one")
        self.second_release()
        self.assertIn(".github/ISSUE.md", self.copy())
        self.assertNotIn(".github/PULL.md", self.copy())


if __name__ == "__main__":
    unittest.main()
