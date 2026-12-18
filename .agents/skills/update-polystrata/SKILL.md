---
name: update-polystrata
description: Update the PolyStrata installation selected in Studio and align Studio with its features, defaults and recommendations. Use for “do an update” in the Studio repo, “update PolyStrata”, or a Studio compatibility review. Keep check-only requests read-only and respect explicit limits on scope.
---

# Update PolyStrata and Studio

A general update covers the installed engine first, then Studio. Review Studio even when upstream has no new commits. Preserve the user's model choices. A change to a recommendation belongs in Studio unless the user asks to retune a model.

## Establish the baseline

- Check which Studio checkout the app launcher starts. From there run `python3 -c 'import manager as m, installer as i; r=m.find_root(); print("selected", r, "managed", i.managed_root(), "data", r and i.data_dir(r))'`. Check for a launcher or shell `POLYSTRATA_DIR` override. It takes precedence over the saved selection. Target only the selected engine unless the user names another. If no engine is found, report that before attempting setup.
- Check the host, worktrees, branches, tracking remotes, local changes and repo instructions for Studio and the target engine.
- Record both starting revisions. Fetch both tracking remotes and inspect incoming commits and diffs. For a check-only request, report availability without installing or editing. Protect local commits and untracked work. Keep unrelated branches separate.
- Before running setup, take private temporary copies of `terminal/strata-*.json`, capture the current engine help and build metadata, and record server state. Check Studio's user service and outside servers. Use the live model identity from `/health` because the server can switch models. Avoid interrupting active requests.

## Update the installation

- Announce the command and expected stages before a long build. When an update is needed, stop the affected idle server. Setup pulls code, updates dependencies, refreshes the engine and checks model configs. Keep the existing backend and build method.
- Run setup through Studio's `installer.start_setup`. It selects the platform launcher, passes the shared data folder and isolates managed installs with `STRATA_SETTINGS_FILE`. Running setup directly can move files or rewrite another install's configs. Keep GGUFs in place and preserve each installation's own settings. For the selected engine run this from Studio with its Python interpreter.

```python
from PyQt6.QtCore import QCoreApplication, QProcess
from installer import start_setup
from manager import find_root

app = QCoreApplication([])
root = find_root()
if root is None:
    raise SystemExit("No PolyStrata installation found")
proc = QProcess()
proc.setProcessChannelMode(QProcess.ProcessChannelMode.ForwardedChannels)
start_setup(proc, root, "--update")
if not proc.waitForFinished(-1) or proc.exitStatus() != QProcess.ExitStatus.NormalExit:
    raise SystemExit(proc.errorString())
raise SystemExit(proc.exitCode())
```

- Check the exit code **and** setup output. Setup can succeed while retaining an older binary. Read back the revision, installed executable's `--help` and adjacent `BUILD.json`. For a local strata-poly build compare its `src` with `setup.source_hash(setup.ENGINE_SOURCES)` using PolyStrata's Python from `terminal/`. The version string alone can stay unchanged.
- Compare parsed configs with the backups. Resolve unexpected changes to user settings without overwriting concurrent edits. Keep secrets out of logs and commits. Restore the original server state after verification, including the loaded model if one was running.
- Fast-forward Studio from its tracking branch when applicable. If histories diverge, preserve both. Don't reset local work or update a different checkout by accident.

## Review and implement Studio changes

Compare the actual before/after PolyStrata revisions, including engine, server, setup, model guides and settings register. Check for existing gaps beyond the diff. Implement relevant user-facing changes in Studio. Leave automatic engine improvements to the engine.

- Use `schema.py` for settings, defaults, help, model restrictions and choices. Use `manager.py` for capability detection, config round trips, validation, conditional recommendations and live actions. Check `installer.py` when setup, catalog or download behavior changes.
- Verify defaults and constraints against installed help and engine source. Check model, backend, hardware and interacting settings. Gate new actions on live capabilities when available. Explain when the engine ignores a setting or falls back to another mode.
- Check `terminal/serve/server.py` and `terminal/strata_control/user_args.py` for actual precedence. Compare Studio with `engine_args`, `child_env` and `sampling_defaults_from_config` as relevant. Include top-level options, aliases, repeated flags and edits since `args_written`. Preserve unrelated keys and preset exclusions.
- Keep engine defaults, last setup values, model-card advice, PolyStrata guidance and Studio suggestions distinct. Only concrete applicable values count towards “Not recommended”. Update README references to the reviewed upstream revision when guidance changes.

## Verify and finish

- Run `git diff --check` and the available Studio tests. If the local untracked suite exists, run `python3 -m unittest -q test_studio`. Run relevant upstream tests with PolyStrata's own Python.
- Isolate global Git settings for upstream tests that create temporary repositories. With `fetch.prune=true`, the updater test can fail while fetching unrelated history. From `terminal/` on Linux or macOS, run `GIT_CONFIG_GLOBAL=/dev/null .venv/bin/python -m unittest -q tools.test_setup_update_pull`. Keep the override local to the test command so real fetches and updates use the user's settings.
- Exercise changed controls offscreen with disposable config copies. Save, reopen and compare the resulting launch settings with PolyStrata. Check reset, invalid combinations, unsupported models and older engines where relevant. Keep temporary QA scripts untracked.
- For runtime changes, test the affected flow on an available model when practical. Isolate the config, profile, logs, port, cache directories and `POLYSTRATA_UNIT`. Studio can detect outside servers even with a separate unit. Verify the actual reply or side effect, then clean up only the test resources.
- Commit the Studio changes locally. Verify the intended checkout contains them. Report what changed, what ran on real hardware, simulated or untested cases, and any remaining build or restart issue. Leave pushes and releases to explicit requests.
