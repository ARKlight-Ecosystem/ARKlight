"""
`arklight --upgrade-alpha` -- clones the separate ARKlight-Alpha repo
into an isolated `./ARKlight-Alpha` checkout + `./ARKlight-Alpha-venv`
virtualenv, after an explicit y/N confirmation, without touching the
currently-running install.
"""

import sys

import pytest

from arklight.cli import upgrade
from arklight.cli.upgrade import UpgradeError, _confirm, _find_repo_root, _update_gitignore


def _fake_run(responses, calls):
    """A stand-in for `upgrade._run` that records each command and, per
    call, either returns or raises the next scripted outcome."""

    def fake(args, *, cwd):
        calls.append(list(args))
        outcome = responses[len(calls) - 1]
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    return fake


# -- confirmation prompt ------------------------------------------------


def test_confirm_accepts_y_and_yes(monkeypatch):
    for answer in ("y", "Y", "yes", "YES", " y "):
        monkeypatch.setattr("builtins.input", lambda *_a, **_k: answer)
        assert _confirm("Proceed? [y/N] ") is True


def test_confirm_rejects_anything_else(monkeypatch):
    for answer in ("n", "no", "", "sure"):
        monkeypatch.setattr("builtins.input", lambda *_a, **_k: answer)
        assert _confirm("Proceed? [y/N] ") is False


def test_confirm_treats_closed_stdin_as_no(monkeypatch):
    def raise_eof(*_a, **_k):
        raise EOFError

    monkeypatch.setattr("builtins.input", raise_eof)
    assert _confirm("Proceed? [y/N] ") is False


def test_declining_does_nothing(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(upgrade, "_confirm", lambda *_a, **_k: False)
    monkeypatch.setattr("pathlib.Path.cwd", lambda: tmp_path)
    assert upgrade.upgrade_to_alpha() == 0
    assert list(tmp_path.iterdir()) == []
    assert "cancelled" in capsys.readouterr().out


# -- cloning --------------------------------------------------------------


def test_clone_refuses_to_overwrite_existing_dir(tmp_path):
    dest = tmp_path / upgrade._CLONE_DIRNAME
    dest.mkdir()
    with pytest.raises(UpgradeError, match="already exists"):
        upgrade._clone_alpha(dest)


def test_clone_runs_git_clone_with_repo_url(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(upgrade, "_run", _fake_run([""], calls))
    dest = tmp_path / upgrade._CLONE_DIRNAME
    upgrade._clone_alpha(dest)
    assert calls == [["git", "clone", upgrade._REPO_URL, str(dest)]]


# -- venv + install --------------------------------------------------------


def test_venv_python_path_is_platform_specific(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "platform", "win32")
    assert upgrade._venv_python(tmp_path) == tmp_path / "Scripts" / "python.exe"
    monkeypatch.setattr(sys, "platform", "linux")
    assert upgrade._venv_python(tmp_path) == tmp_path / "bin" / "python"


def test_create_venv_and_install_uses_the_venvs_own_python(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "platform", "linux")
    calls = []
    monkeypatch.setattr(upgrade, "_run", _fake_run(["", ""], calls))
    clone_dir = tmp_path / upgrade._CLONE_DIRNAME
    venv_dir = tmp_path / upgrade._VENV_DIRNAME
    upgrade._create_venv_and_install(clone_dir, venv_dir)
    assert calls[0] == [sys.executable, "-m", "venv", str(venv_dir)]
    assert calls[1][0] == str(venv_dir / "bin" / "python")
    assert calls[1][1:4] == ["-m", "pip", "install"]
    assert str(clone_dir) in calls[1]
    assert "--config-settings=yes-i-agree-to-arklight-license=1" in calls[1]


# -- .gitignore handling ----------------------------------------------------


def test_no_gitignore_created_outside_a_git_repo(tmp_path):
    plain_dir = tmp_path / "plain"
    plain_dir.mkdir()
    _update_gitignore(plain_dir)
    assert not (plain_dir / ".gitignore").exists()


def test_gitignore_created_with_both_entries_inside_a_git_repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / ".git").mkdir()
    _update_gitignore(repo)
    text = (repo / ".gitignore").read_text(encoding="utf-8")
    assert f"{upgrade._CLONE_DIRNAME}/" in text
    assert f"{upgrade._VENV_DIRNAME}/" in text


def test_existing_gitignore_content_is_preserved_and_not_duplicated(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / ".git").mkdir()
    (repo / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")

    _update_gitignore(repo)
    _update_gitignore(repo)  # run twice -- must not duplicate entries

    text = (repo / ".gitignore").read_text(encoding="utf-8")
    assert "__pycache__/" in text
    assert text.count(f"{upgrade._CLONE_DIRNAME}/") == 1
    assert text.count(f"{upgrade._VENV_DIRNAME}/") == 1


def test_gitignore_is_found_from_a_nested_cwd(tmp_path):
    repo = tmp_path / "repo"
    nested = repo / "a" / "b"
    nested.mkdir(parents=True)
    (repo / ".git").mkdir()
    assert _find_repo_root(nested) == repo
    _update_gitignore(nested)
    assert (repo / ".gitignore").exists()
    assert not (nested / ".gitignore").exists()


# -- full flow --------------------------------------------------------------


def test_full_flow_clones_installs_and_updates_gitignore(monkeypatch, tmp_path):
    repo = tmp_path / "project"
    repo.mkdir()
    (repo / ".git").mkdir()
    monkeypatch.setattr("pathlib.Path.cwd", lambda: repo)
    monkeypatch.setattr(upgrade, "_confirm", lambda *_a, **_k: True)

    cloned = []
    installed = []
    monkeypatch.setattr(upgrade, "_clone_alpha", cloned.append)
    monkeypatch.setattr(
        upgrade, "_create_venv_and_install", lambda c, v: installed.append((c, v))
    )
    monkeypatch.setattr(upgrade, "read_version", lambda *_a, **_k: "0.070.6")

    assert upgrade.upgrade_to_alpha() == 0
    assert cloned == [repo / upgrade._CLONE_DIRNAME]
    assert installed == [(repo / upgrade._CLONE_DIRNAME, repo / upgrade._VENV_DIRNAME)]
    assert (repo / ".gitignore").exists()


def test_a_failure_after_cloning_cleans_up_what_this_run_created(monkeypatch, tmp_path):
    repo = tmp_path / "project"
    repo.mkdir()
    monkeypatch.setattr("pathlib.Path.cwd", lambda: repo)
    monkeypatch.setattr(upgrade, "_confirm", lambda *_a, **_k: True)

    def fake_clone(dest):
        dest.mkdir(parents=True)

    def fake_install(_clone_dir, venv_dir):
        venv_dir.mkdir(parents=True)
        raise UpgradeError("boom")

    monkeypatch.setattr(upgrade, "_clone_alpha", fake_clone)
    monkeypatch.setattr(upgrade, "_create_venv_and_install", fake_install)

    assert upgrade.upgrade_to_alpha() == 1
    assert not (repo / upgrade._CLONE_DIRNAME).exists()
    assert not (repo / upgrade._VENV_DIRNAME).exists()


def test_run_wraps_subprocess_stderr_into_upgrade_error(tmp_path):
    script = "import sys; sys.stderr.write('boom'); sys.exit(1)"
    with pytest.raises(UpgradeError, match="boom"):
        upgrade._run([sys.executable, "-c", script], cwd=tmp_path)
