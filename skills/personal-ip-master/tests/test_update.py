#!/usr/bin/env python3
"""Tests for the official-copy-only v2 updater."""

import importlib.util
import json
import ntpath
import os
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock


SCRIPT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts", "ip-update.py"))
spec = importlib.util.spec_from_file_location("ip_update", SCRIPT)
ip_update = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ip_update)


class FakeRunner:
    def __init__(self, install_dir, remote=ip_update.OFFICIAL_REMOTE, dirty="", counts="0 1"):
        self.install_dir = os.path.abspath(install_dir)
        self.remote = remote
        self.dirty = dirty
        self.counts = counts
        self.calls = []

    def __call__(self, command, cwd=None, **kwargs):
        command = list(command)
        self.calls.append((command, cwd))
        key = tuple(command)
        stdout = ""
        if key == ("git", "rev-parse", "--show-toplevel"):
            stdout = self.install_dir
        elif key == ("git", "remote", "get-url", "origin"):
            stdout = self.remote
        elif key == ("git", "status", "--porcelain", "--untracked-files=all"):
            stdout = self.dirty
        elif key == ("git", "symbolic-ref", "--quiet", "--short", "HEAD"):
            stdout = "main"
        elif key[:3] == ("git", "rev-list", "--left-right"):
            stdout = self.counts
        return subprocess.CompletedProcess(command, 0, stdout=stdout + ("\n" if stdout else ""), stderr="")


class TestIpUpdate(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="ip-update-test-")
        self.install = os.path.join(self.root, "personal-ip-master")
        os.makedirs(self.install)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _make_git(self):
        os.mkdir(os.path.join(self.install, ".git"))

    def _lock(self, source=ip_update.OFFICIAL_SOURCE):
        path = os.path.join(self.root, "skills-lock.json")
        with open(path, "w", encoding="utf-8") as handle:
            json.dump({"version": 1, "skills": {ip_update.SKILL_ID: {"source": source}}}, handle)
        return path

    def _global_lock(self, source=ip_update.OFFICIAL_SOURCE):
        path = os.path.join(self.root, ".agents", ".skill-lock.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            json.dump({"version": 1, "skills": {ip_update.SKILL_ID: {"source": source}}}, handle)
        return path

    def _commands(self, runner):
        return [call[0] for call in runner.calls]

    def _assert_installer_called(self, runner):
        command_tails = [command[1:] for command in self._commands(runner)]
        self.assertIn(list(ip_update.INSTALL_COMMAND[1:]), command_tails)

    def test_official_git_fast_forward(self):
        self._make_git()
        runner = FakeRunner(self.install, counts="0 2")
        result = ip_update.update_installation(self.install, runner=runner)
        self.assertEqual(result["status"], "updated")
        self.assertIn(["git", "merge", "--ff-only", "origin/main"], self._commands(runner))

    def test_official_git_current_does_not_merge(self):
        self._make_git()
        runner = FakeRunner(self.install, counts="0 0")
        result = ip_update.update_installation(self.install, runner=runner)
        self.assertEqual(result["status"], "current")
        self.assertFalse(any(command[:2] == ["git", "merge"] for command in self._commands(runner)))

    def test_remote_mismatch_stops_before_fetch(self):
        self._make_git()
        runner = FakeRunner(self.install, remote="https://github.com/attacker/great-skill-center.git")
        with self.assertRaisesRegex(ip_update.UpdateError, "不是官方"):
            ip_update.update_installation(self.install, runner=runner)
        self.assertFalse(any(command[:2] == ["git", "fetch"] for command in self._commands(runner)))

    def test_dirty_worktree_stops_before_fetch(self):
        self._make_git()
        runner = FakeRunner(self.install, dirty=" M SKILL.md")
        with self.assertRaisesRegex(ip_update.UpdateError, "本地修改"):
            ip_update.update_installation(self.install, runner=runner)
        self.assertFalse(any(command[:2] == ["git", "fetch"] for command in self._commands(runner)))

    def test_ahead_or_diverged_stops_without_merge(self):
        self._make_git()
        runner = FakeRunner(self.install, counts="1 1")
        with self.assertRaisesRegex(ip_update.UpdateError, "官方没有的提交"):
            ip_update.update_installation(self.install, runner=runner)
        self.assertFalse(any(command[:2] == ["git", "merge"] for command in self._commands(runner)))

    def test_non_git_official_installer_copy_uses_verified_command(self):
        lockfile = self._lock()
        runner = FakeRunner(self.install)
        result = ip_update.update_installation(self.install, runner=runner, lockfile=lockfile)
        self.assertEqual(result["install_type"], "skills-installer")
        self._assert_installer_called(runner)

    def test_non_git_unverified_copy_degrades_to_manual_instructions(self):
        lockfile = self._lock("someone-else/great-skill-center")
        runner = FakeRunner(self.install)
        result = ip_update.update_installation(self.install, runner=runner, lockfile=lockfile)
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "manual_replacement_required")
        self.assertIn("整体替换", result["message"])
        self.assertEqual(runner.calls, [])

    def test_unrelated_parent_lock_does_not_claim_manual_copy(self):
        self._lock()
        runner = FakeRunner(self.install)
        result = ip_update.update_installation(self.install, runner=runner)
        self.assertFalse(result["ok"])
        self.assertEqual(result["install_type"], "manual")
        self.assertEqual(runner.calls, [])

    def test_global_skills_cli_lock_is_discovered_for_agents_install(self):
        install = os.path.join(self.root, ".agents", "skills", "personal-ip-master")
        os.makedirs(install)
        lockfile = self._global_lock()
        runner = FakeRunner(install)
        result = ip_update.update_installation(install, runner=runner)
        self.assertEqual(result["install_type"], "skills-installer")
        self.assertEqual(result["lockfile"], lockfile)
        self._assert_installer_called(runner)

    def test_windows_managed_install_discovers_global_lock_candidate(self):
        install = r"C:\Users\lygit\.agents\skills\personal-ip-master"
        candidates = ip_update._lock_candidates(install, path_module=ntpath)
        expected = ntpath.normpath(r"C:\Users\lygit\.agents\.skill-lock.json")
        normalized = [ntpath.normpath(path) for path in candidates]
        self.assertIn(expected, normalized)

    def test_windows_installer_resolves_npx_cmd_before_running(self):
        lockfile = self._lock()
        runner = FakeRunner(self.install)
        npx_cmd = r"C:\Program Files\nodejs\npx.CMD"
        command = ip_update._installer_command(
            os_name="nt", which=lambda _name: npx_cmd
        )
        self.assertEqual(command[0], npx_cmd)
        with mock.patch.object(ip_update, "_installer_command", return_value=command):
            result = ip_update.update_installation(
                self.install, runner=runner, lockfile=lockfile
            )
        self.assertEqual(result["install_type"], "skills-installer")
        self.assertIn(list(command), self._commands(runner))

    def test_windows_installer_reports_missing_npx(self):
        with self.assertRaisesRegex(ip_update.UpdateError, "未找到 npx.cmd"):
            ip_update._installer_command(os_name="nt", which=lambda _name: None)

    @unittest.skipUnless(os.name == "nt", "requires Windows command resolution")
    def test_windows_resolved_npx_cmd_is_executable(self):
        command = ip_update._installer_command()
        completed = subprocess.run(
            [command[0], "--version"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr or completed.stdout)

    def test_private_state_in_install_dir_is_never_opened_or_updated(self):
        private = os.path.join(self.install, "ip-dossier.md")
        with open(private, "w", encoding="utf-8") as handle:
            handle.write("DO NOT TOUCH")
        before = os.stat(private)
        runner = FakeRunner(self.install)
        with self.assertRaisesRegex(ip_update.UpdateError, "私人状态"):
            ip_update.update_installation(self.install, runner=runner, lockfile=self._lock())
        after = os.stat(private)
        self.assertEqual((before.st_size, before.st_mtime_ns), (after.st_size, after.st_mtime_ns))
        self.assertEqual(runner.calls, [])
        with open(private, "r", encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "DO NOT TOUCH")

    def test_remote_normalization_supports_https_and_ssh_only_for_official(self):
        self.assertEqual(ip_update.normalize_remote(ip_update.OFFICIAL_REMOTE), ip_update.OFFICIAL_SOURCE)
        self.assertEqual(ip_update.normalize_remote("git@github.com:gyc567/great-skill-center.git"), ip_update.OFFICIAL_SOURCE)
        self.assertEqual(ip_update.normalize_remote("ssh://git@github.com/gyc567/great-skill-center.git"), ip_update.OFFICIAL_SOURCE)
        self.assertNotEqual(ip_update.normalize_remote("http://github.com/gyc567/great-skill-center.git"), ip_update.OFFICIAL_SOURCE)
        self.assertNotEqual(ip_update.normalize_remote("git://github.com/gyc567/great-skill-center.git"), ip_update.OFFICIAL_SOURCE)
        self.assertNotEqual(ip_update.normalize_remote("https://example.com/gyc567/great-skill-center.git"), ip_update.OFFICIAL_SOURCE)


    def test_install_command_targets_the_marketplace_repository_and_this_skill(self):
        self.assertEqual(ip_update.OFFICIAL_SOURCE, "gyc567/great-skill-center")
        self.assertEqual(ip_update.SKILL_ID, "personal-ip-master")
        self.assertEqual(ip_update.SKILL_SUBPATH, "skills/personal-ip-master")
        self.assertIn("--skill", ip_update.INSTALL_COMMAND)
        self.assertIn(ip_update.SKILL_ID, ip_update.INSTALL_COMMAND)
        self.assertNotIn("--all", ip_update.INSTALL_COMMAND)

    def test_skill_subdirectory_of_official_repo_fast_forwards_at_repo_root(self):
        repo = os.path.join(self.root, "great-skill-center")
        install = os.path.join(repo, "skills", ip_update.SKILL_ID)
        os.makedirs(install)
        os.mkdir(os.path.join(repo, ".git"))
        runner = FakeRunner(repo, counts="0 2")
        result = ip_update.update_installation(install, runner=runner)
        self.assertEqual(result["install_type"], "git")
        self.assertEqual(result["status"], "updated")
        self.assertIn(["git", "merge", "--ff-only", "origin/main"], self._commands(runner))
        merge_call = [call for call in runner.calls if call[0][:2] == ["git", "merge"]][0]
        self.assertEqual(os.path.realpath(merge_call[1]), os.path.realpath(repo))

    def test_directory_outside_official_subpath_is_not_updated_as_git(self):
        repo = os.path.join(self.root, "great-skill-center")
        install = os.path.join(repo, "skills", "some-other-skill")
        os.makedirs(install)
        os.mkdir(os.path.join(repo, ".git"))
        self.assertIsNone(ip_update._git_root(install))
        runner = FakeRunner(repo, counts="0 2")
        result = ip_update.update_installation(install, runner=runner, lockfile=self._lock())
        self.assertNotEqual(result["install_type"], "git")
        self.assertFalse(any(command[:2] == ["git", "merge"] for command in self._commands(runner)))
        self.assertFalse(any(command[:2] == ["git", "fetch"] for command in self._commands(runner)))

    def test_non_official_remote_in_marketplace_layout_stops_before_fetch(self):
        repo = os.path.join(self.root, "great-skill-center")
        install = os.path.join(repo, "skills", ip_update.SKILL_ID)
        os.makedirs(install)
        os.mkdir(os.path.join(repo, ".git"))
        runner = FakeRunner(repo, remote="https://github.com/attacker/great-skill-center.git")
        with self.assertRaisesRegex(ip_update.UpdateError, "不是官方"):
            ip_update.update_installation(install, runner=runner)
        self.assertFalse(any(command[:2] == ["git", "fetch"] for command in self._commands(runner)))


if __name__ == "__main__":
    unittest.main()
