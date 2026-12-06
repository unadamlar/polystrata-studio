"""Installing PolyStrata and its models: the install screen of a PC without PolyStrata, and the Download models page.

Both run PolyStrata's own tools: git clone, setup.sh (--check, and --output jsonl for installs) and the model list of
its MCP server (terminal/tools/strata_mcp.py, standard library only)."""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

from PyQt6.QtCore import QProcess, Qt, pyqtSignal
from PyQt6.QtGui import QBrush, QColor
from PyQt6.QtWidgets import (QApplication, QComboBox, QFileDialog, QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                             QListWidgetItem, QMessageBox, QPlainTextEdit, QProgressBar, QPushButton, QSplitter,
                             QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)

REPO = "https://github.com/simplexai-labs/PolyStrata.git"
POLY_SETTINGS = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "polystrata" / "settings.json"
FIT_COLOUR = {"fits": "#6ee7a8"}                         # anything else ("may run slower", ...) is amber


def free_gb(path):
    p = Path(path)
    while not p.exists():
        p = p.parent
    return shutil.disk_usage(p).free / 1e9


def install_command(*packages):
    """The distro's command that installs packages named the Debian way (git, python3-venv)."""
    os_release = Path("/etc/os-release").read_text() if Path("/etc/os-release").exists() else ""
    ids = " ".join(re.findall(r"^(?:ID|ID_LIKE)=\"?([^\"\n]+)", os_release, re.M))
    for key, cmd, names in (("debian ubuntu", "sudo apt install", {}),
                            ("fedora rhel", "sudo dnf install", {"python3-venv": "python3"}),
                            ("arch", "sudo pacman -S", {"python3-venv": "python"}),
                            ("suse", "sudo zypper install", {"python3-venv": "python3"})):
        if any(k in ids.split() or k in ids for k in key.split()):
            return f"{cmd} " + " ".join(names.get(p, p) for p in packages)
    return "install " + " and ".join(packages) + " with your package manager"


def missing_tools():
    """What the PC lacks for an install, as (problem, command) pairs."""
    need = []
    if not shutil.which("git"):
        need.append(("git", "git"))
    ok = subprocess.run(["python3", "-c", "import sys, venv, ensurepip; sys.exit(sys.version_info < (3, 10))"],
                        capture_output=True).returncode == 0 if shutil.which("python3") else False
    if not ok:
        need.append(("Python 3.10 or newer with venv", "python3-venv"))
    return [(f"{', '.join(n for n, _ in need)} {'is' if len(need) == 1 else 'are'} missing.",
             install_command(*(p for _, p in need)))] if need else []


def graphics_cards():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=10).stdout
        cards = [f"{n.strip()}, {int(m) / 1024:.0f} GB" for n, m in (l.rsplit(",", 1) for l in out.splitlines() if "," in l)]
        if cards:
            return cards
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    cards = []
    for v in Path("/sys/class/drm").glob("card[0-9]/device/mem_info_vram_total"):
        gb = int(v.read_text()) / 2**30
        if gb >= 2:                                     # leaves out integrated graphics
            cards.append(f"AMD Radeon, {gb:.0f} GB")
    return cards


def ram_gb():
    return next(int(l.split()[1]) for l in open("/proc/meminfo") if l.startswith("MemTotal")) / 2**20


def data_dir(root):
    """Where setup puts model files: the folder PolyStrata remembers, else PolyStrata-data next to the install."""
    try:
        return Path(json.loads(POLY_SETTINGS.read_text())["data_dir"])
    except (OSError, ValueError, KeyError, TypeError):
        return Path(root).parent / "PolyStrata-data"


def mcp_call(script, tool, args=None):
    """One tool call to PolyStrata's MCP server over stdin/stdout."""
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "polystrata-studio", "version": "1"}}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": tool, "arguments": args or {}}}]
    out = subprocess.run([sys.executable, str(script)], input="".join(json.dumps(m) + "\n" for m in msgs),
                         capture_output=True, text=True, timeout=120).stdout
    for line in out.splitlines():
        m = json.loads(line)
        if m.get("id") == 2:
            r = m.get("result") or {}
            if r.get("isError") or "error" in m:
                raise RuntimeError(json.dumps(m.get("error") or r)[:300])
            return r.get("structuredContent") or json.loads(r["content"][0]["text"])
    raise RuntimeError("PolyStrata's model list didn't answer")


# setup.py families the MCP server doesn't list yet (Qwen4); read from setup's own table
EXTRA_FAMILIES = """
import json, setup as S
print(json.dumps({f: {"title": d["title"], "about": d.get("about", ""), "by": d.get("by"), "vision": d.get("vision"),
                      "file": d.get("file", ""), "models": {m: {k: v.get(k) for k in ("about", "download_gb", "ram_gb")}
                                                             for m, v in d["models"].items()}}
                  for f, d in getattr(S, "QWEN4_FAMILIES", {}).items()}))
"""


def catalog(root, installed_files):
    """Every family and size setup offers, with what fits this PC, and setup's recommendation."""
    term = Path(root) / "terminal"
    cat = mcp_call(term / "tools" / "strata_mcp.py", "strata_models")
    known = {f["family"] for f in cat["families"]}
    ram = (cat.get("this_pc") or {}).get("ram_gb") or ram_gb()
    try:
        out = subprocess.run([sys.executable, "-c", EXTRA_FAMILIES], cwd=term, capture_output=True, text=True, timeout=60).stdout
        extra = json.loads(out or "{}")
    except (OSError, ValueError, subprocess.SubprocessError):
        extra = {}
    for f, d in extra.items():
        if f in known:
            continue
        cat["families"].append({
            "family": f, "title": d["title"], "about": d["about"], "by": d["by"], "experimental": True,
            "images": bool(d["vision"]),
            "sizes": [{"model": m, "about": v["about"], "download_gb": v["download_gb"], "ram_needed_gb": v["ram_gb"],
                       "on_this_pc": "fits" if (v["ram_gb"] or 0) <= ram else "may run slower",
                       "installed": d["file"].format(q=m, i=1) in installed_files} for m, v in d["models"].items()]})
    return cat


def stop_process(proc):
    """Ctrl+C for setup and everything it runs (compilers, downloads): it says "stopped" and a rerun continues."""
    if proc and proc.state() != QProcess.ProcessState.NotRunning:
        try:
            os.killpg(proc.processId(), signal.SIGINT)      # setup runs in its own group (setsid, below)
        except OSError:
            proc.kill()


class SetupRun(QWidget):
    """A setup.sh run with --output jsonl: its step, download progress, last message and a Stop button."""
    finished = pyqtSignal(int, object)                  # exit code, the run config setup wrote (or None)

    def __init__(self, log):
        super().__init__()
        self.log, self.proc, self.last = log, None, None
        self.step = QLabel(objectName="status")
        self.bar = QProgressBar(maximum=1000, textVisible=False)
        self.bar.setFixedHeight(6)
        self.detail = QLabel(objectName="muted", wordWrap=True)
        self.stop_btn = QPushButton("Stop")
        self.stop_btn.clicked.connect(lambda: stop_process(self.proc))
        top = QHBoxLayout()
        top.addWidget(self.step, 1)
        top.addWidget(self.stop_btn)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addLayout(top)
        lay.addWidget(self.bar)
        lay.addWidget(self.detail)

    def running(self):
        return self.proc is not None

    def start(self, root, args):
        self.result, self.buf = None, b""
        self.step.setText("Starting setup…")
        self.detail.setText("")
        self.bar.setRange(0, 0)                         # busy until the first download reports its size
        self.log.appendPlainText(f"$ ./setup.sh {' '.join(args)}\n")
        self.proc = QProcess(self)
        self.proc.setWorkingDirectory(str(root))
        self.proc.readyReadStandardOutput.connect(self.events)
        self.proc.readyReadStandardError.connect(
            lambda: self.log.appendPlainText(bytes(self.proc.readAllStandardError()).decode(errors="replace")
                                             .replace("\r", "\n").rstrip("\n")))
        self.proc.finished.connect(self.ended)
        self.proc.start("setsid", [str(Path(root) / "setup.sh"), *args, "--output", "jsonl"])
        self.proc.closeWriteChannel()
        self.show()

    def events(self):
        self.buf += bytes(self.proc.readAllStandardOutput())
        *lines, self.buf = self.buf.split(b"\n")
        for line in lines:
            try:
                e = json.loads(line)
            except ValueError:
                continue
            kind = e.get("event")
            if kind == "step":
                self.step.setText(f"Step {e.get('n')}: {e.get('title', '')}")
                self.bar.setRange(0, 0)
            elif kind == "progress" and e.get("total_bytes"):
                done, total = e["done_bytes"], e["total_bytes"]
                now = time.time()
                if not self.last or self.last[0] != e.get("label"):
                    self.last = (e.get("label"), now, done)
                label, t0, d0 = self.last
                speed = (done - d0) / max(now - t0, 1e-3)
                eta = f", {int((total - done) / speed // 60)} min left" if speed > 1e5 and done < total else ""
                self.bar.setRange(0, 1000)
                self.bar.setValue(int(1000 * done / total))
                self.detail.setText(f"{label}: {done / 1e9:.1f} of {total / 1e9:.1f} GB"
                                    + (f" · {speed / 1e6:.0f} MB/s{eta}" if speed > 1e5 else ""))
            elif kind in ("ok", "warning"):
                self.detail.setText(("Note: " if kind == "warning" else "") + e.get("message", ""))
            elif kind == "error":
                self.result = e
            elif kind == "done":
                self.config = e.get("run_config")

    def ended(self, code, _status):
        self.events()
        self.proc = None
        self.bar.setRange(0, 1000)
        e = self.result or {}
        if code == 0:
            self.bar.setValue(1000)
            self.step.setText("Done")
        elif e.get("kind") == "interrupted":
            self.step.setText("Stopped. Start it again to continue where it left off.")
        else:
            self.step.setText("Setup failed")
            self.detail.setText(e.get("message", f"exit code {code}; the setup output tab has the details")
                                + (f"\n{e['hint']}" if e.get("hint") else ""))
        self.stop_btn.hide() if code == 0 else None
        self.finished.emit(code, getattr(self, "config", None) if code == 0 else None)


class Welcome(QWidget):
    """Shown when no PolyStrata is found: checks the PC, clones PolyStrata and runs setup's check."""
    installed = pyqtSignal(Path)
    picked = pyqtSignal(Path)

    def __init__(self):
        super().__init__(objectName="root")
        self.setWindowTitle("Install PolyStrata")
        self.resize(760, 640)
        self.proc, self.checks = None, []
        title = QLabel("Install PolyStrata", objectName="title")
        intro = QLabel("PolyStrata runs large AI models on this PC with one graphics card and the system RAM, and "
                       "serves them to your apps. This installs it in a folder of your own (no root needed); "
                       "the next page picks a model to download.", wordWrap=True)
        cards = graphics_cards()
        pc = QLabel(f"Graphics card: {', '.join(cards) or 'no NVIDIA or AMD card found'}<br>"
                    f"RAM: {ram_gb():.0f} GB", objectName="muted")
        self.problems = QLabel(wordWrap=True, objectName="problemtext")
        self.problems.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.folder = QLineEdit(str(Path.home() / "PolyStrata"))
        self.folder.textChanged.connect(self.refresh)
        change = QPushButton("Change…")
        change.clicked.connect(self.choose)
        row = QHBoxLayout()
        row.addWidget(self.folder, 1)
        row.addWidget(change)
        self.space = QLabel(objectName="muted", wordWrap=True)
        self.go = QPushButton("Install PolyStrata", objectName="primary")
        self.go.clicked.connect(self.install)
        self.retry = QPushButton("Check again")
        self.retry.clicked.connect(self.refresh)
        have = QPushButton("It's already installed: choose its folder…", objectName="flat")
        have.clicked.connect(self.pick)
        buttons = QHBoxLayout()
        buttons.addWidget(self.go)
        buttons.addWidget(self.retry)
        buttons.addStretch()
        buttons.addWidget(have)
        self.state = QLabel(objectName="status", wordWrap=True)
        self.bar = QProgressBar(maximum=100, textVisible=False)
        self.bar.setFixedHeight(6)
        self.log = QPlainTextEdit(readOnly=True)
        self.log.setFont(QApplication.font("QPlainTextEdit"))
        for w in (self.state, self.bar, self.log):
            w.hide()
        box = QFrame(objectName="center")
        lay = QVBoxLayout(box)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(10)
        for w in (title, intro, pc, self.problems, QLabel("INSTALL TO", objectName="caption")):
            lay.addWidget(w)
        lay.addLayout(row)
        lay.addWidget(self.space)
        lay.addLayout(buttons)
        for w in (self.state, self.bar, self.log):
            lay.addWidget(w)
        lay.addStretch()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(10, 10, 10, 10)
        outer.addWidget(box)
        self.refresh()

    def refresh(self):
        problems = missing_tools()
        d = Path(self.folder.text()).expanduser()
        if d.exists() and any(d.iterdir()):
            problems.append((f"{d} already has files in it. Pick an empty or new folder.", None))
        self.problems.setText("<br>".join(f"<b>{p}</b>" + (f" Run this in a terminal, then press Check again:"
                                                            f"<br><code>{c}</code>" if c else "") for p, c in problems))
        self.problems.setVisible(bool(problems))
        self.space.setText(f"{free_gb(d):.0f} GB free there. PolyStrata itself takes about 2 GB; a model takes 10 to "
                           f"190 GB more (you choose one next, and can put its files on another drive).")
        self.go.setEnabled(not problems and self.proc is None)
        self.retry.setVisible(bool(problems))

    def choose(self):
        d = QFileDialog.getExistingDirectory(self, "Folder to install PolyStrata in", str(Path.home()))
        if d:
            self.folder.setText(str(Path(d) / "PolyStrata"))

    def pick(self):
        d = QFileDialog.getExistingDirectory(self, "PolyStrata folder (the one with setup.sh)", str(Path.home()))
        if d and (Path(d) / "terminal" / "serve" / "server.py").is_file():
            self.picked.emit(Path(d))
        elif d:
            QMessageBox.warning(self, "PolyStrata", f"{d} isn't a PolyStrata folder (it has no terminal/serve/server.py).")

    def install(self):
        self.target = Path(self.folder.text()).expanduser()
        self.go.setEnabled(False)
        for w in (self.state, self.bar, self.log):
            w.show()
        self.state.setText("Downloading PolyStrata from GitHub…")
        self.run(["git", "clone", "--progress", REPO, str(self.target)], self.cloned)

    def run(self, cmd, then):
        self.log.appendPlainText("$ " + " ".join(cmd))
        self.proc = QProcess(self)
        self.proc.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.proc.readyReadStandardOutput.connect(self.output)
        self.proc.finished.connect(lambda code, _s: then(code))
        self.proc.start(cmd[0], cmd[1:])
        self.proc.closeWriteChannel()

    def output(self):
        text = bytes(self.proc.readAllStandardOutput()).decode(errors="replace").replace("\r", "\n")
        for line in text.splitlines():
            if (m := re.search(r"Receiving objects:\s+(\d+)%", line)):
                self.bar.setValue(int(m.group(1)))
            elif line.startswith("{"):                   # setup's JSON lines
                try:
                    e = json.loads(line)
                except ValueError:
                    e = {}
                if e.get("event") in ("ok", "warning", "error"):
                    mark = {"ok": "✓", "warning": "!", "error": "✗"}[e["event"]]
                    self.checks.append(f"{mark} {e.get('message', '')}" + (f"\n   {e['hint']}" if e.get("hint") else ""))
                continue
            elif "objects:" in line:                     # git's other counters: one line each, not a hundred
                continue
            self.log.appendPlainText(line)

    def cloned(self, code):
        if code:
            return self.failed("Downloading PolyStrata failed. Check the internet connection and the output below.")
        self.state.setText("Checking this PC and preparing PolyStrata's Python environment…")
        self.bar.setRange(0, 0)
        self.checks = []
        self.run([str(self.target / "setup.sh"), "--check", "--output", "jsonl"], self.checked)

    def checked(self, code):
        self.proc = None
        self.bar.setRange(0, 100)
        self.log.appendPlainText("\n".join(self.checks))
        if code:
            return self.failed("PolyStrata's check found a problem:\n" + "\n".join(c for c in self.checks if c[0] != "✓"))
        self.bar.setValue(100)
        self.state.setText("PolyStrata is installed.")
        self.installed.emit(self.target)

    def failed(self, why):
        self.proc = None
        self.state.setText(why)
        self.go.setText("Try again")
        self.go.clicked.disconnect()
        self.go.clicked.connect(self.again)
        self.go.setEnabled(True)

    def again(self):
        if self.target.exists() and (self.target / "setup.sh").exists():
            self.cloned(0)                               # the clone worked; only the check is repeated
        else:
            shutil.rmtree(self.target, ignore_errors=True) if self.target.exists() and not any(
                p.name != ".git" for p in self.target.iterdir()) else None
            self.install()


class Discover(QWidget):
    """Download models: every family and size setup offers, what fits this PC, and the install of one."""
    back = pyqtSignal()
    added = pyqtSignal(object)                           # the run config setup wrote

    def __init__(self, host):
        super().__init__()
        self.host, self.cat = host, None
        back = QPushButton("‹  My models", objectName="flat")
        back.clicked.connect(self.back.emit)
        self.pc = QLabel(objectName="muted")
        own = QPushButton("Use model files I already have…")
        own.clicked.connect(host.add_model)
        head = QHBoxLayout()
        head.addWidget(back)
        head.addWidget(QLabel("DOWNLOAD MODELS", objectName="caption"))
        head.addSpacing(12)
        head.addWidget(self.pc, 1)
        head.addWidget(own)

        self.rec = QLabel(wordWrap=True)
        self.rec_why = QLabel(wordWrap=True, objectName="muted")
        self.rec_btn = QPushButton("Show it", objectName="small")
        self.rec_btn.clicked.connect(lambda: self.show_family(self.cat["recommendation"]["family"],
                                                              self.cat["recommendation"]["model"]))
        rec_top = QHBoxLayout()
        rec_top.addWidget(self.rec, 1)
        rec_top.addWidget(self.rec_btn)
        rec_box = QFrame(objectName="recbox")
        rl = QVBoxLayout(rec_box)
        rl.addLayout(rec_top)
        rl.addWidget(self.rec_why)

        self.families = QListWidget()
        self.families.currentRowChanged.connect(self.family_changed)
        self.title = QLabel(objectName="title")
        self.about = QLabel(wordWrap=True, objectName="muted")
        self.sizes = QTreeWidget(rootIsDecorated=False, uniformRowHeights=True)
        self.sizes.setHeaderLabels(["Size", "Download", "RAM it wants", "On this PC", ""])
        self.sizes.currentItemChanged.connect(self.size_changed)
        self.size_about = QLabel(wordWrap=True)
        self.context = QComboBox()
        self.vision = QComboBox()
        self.vision.addItems(["Setup decides", "Yes", "No"])
        for c in (self.context, self.vision):
            c.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        self.where = QLabel(objectName="muted", wordWrap=True)
        move = QPushButton("Change…", objectName="small")
        move.clicked.connect(self.choose_dir)
        self.download = QPushButton("Download and install", objectName="primary")
        self.download.clicked.connect(self.install)
        opts = QHBoxLayout()
        for label, w in (("Context", self.context), ("Reads pictures", self.vision)):
            opts.addWidget(QLabel(label, objectName="muted"))
            opts.addWidget(w)
            opts.addSpacing(12)
        opts.addStretch()
        where = QHBoxLayout()
        where.addWidget(self.where, 1)
        where.addWidget(move)
        go = QHBoxLayout()
        go.addStretch()
        go.addWidget(self.download)
        self.run = SetupRun(host.setup_log)
        self.run.hide()
        self.run.finished.connect(self.ended)
        right = QWidget()
        r = QVBoxLayout(right)
        r.setContentsMargins(8, 0, 0, 0)
        for x in (self.title, self.about, self.sizes, self.size_about, opts, where, go, self.run):
            (r.addLayout if isinstance(x, QHBoxLayout) else r.addWidget)(x)
        split = QSplitter(childrenCollapsible=False)
        split.addWidget(self.families)
        split.addWidget(right)
        split.setSizes([300, 700])
        self.error = QLabel(wordWrap=True, objectName="problemtext")
        self.error.hide()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addLayout(head)
        lay.addWidget(rec_box)
        lay.addWidget(self.error)
        lay.addWidget(split, 1)
        self.target = None

    def load(self):
        """Reads the catalog (half a second: setup's tables and the PC check) and fills the page."""
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            self.cat = catalog(self.host.root(), self.host.installed_files())
            self.error.hide()
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as e:
            self.error.setText(f"Couldn't read PolyStrata's model list: {e}")
            self.error.show()
            return
        finally:
            QApplication.restoreOverrideCursor()
        pc = self.cat.get("this_pc") or {}
        gpus = ", ".join(f"{g['name']} {g['vram_gb']:.0f} GB" for g in pc.get("gpus", []) if g.get("usable")) or "no usable graphics card"
        self.pc.setText(f"This PC: {gpus} · {pc.get('ram_gb', ram_gb()):.0f} GB RAM")
        rec = self.cat.get("recommendation") or {}
        self.rec.setText(f"<b>Recommended for this PC:</b> {rec.get('title', '?')} · {rec.get('download_gb', '?')} GB download"
                         if rec else "<b>No recommendation for this PC.</b>")
        self.rec_why.setText(" ".join(t.strip().rstrip(".") + "." for t in [rec.get("why", ""), *rec.get("notes", [])] if t.strip()))
        self.rec_btn.setVisible(bool(rec))
        rank = lambda f: (f["family"] != rec.get("family"), f["experimental"], not any(s["on_this_pc"] == "fits" for s in f["sizes"]))
        self.fams = sorted(self.cat["families"], key=rank)
        self.families.clear()
        for f in self.fams:
            tags = [t for t, on in (("installed", any(s["installed"] for s in f["sizes"])),
                                    ("experimental", f["experimental"]), ("reads pictures", f.get("images"))) if on]
            item = QListWidgetItem(f"{f['title']}\n{' · '.join(tags) or 'text'}")
            if f["family"] == rec.get("family"):
                item.setText(f"★ {f['title']}\nrecommended · {' · '.join(tags)}")
            self.families.addItem(item)
        self.context.clear()
        self.context.addItem("Setup decides", None)
        for n in self.cat.get("contexts", []):
            self.context.addItem(f"{n // 1024}K tokens", n)
        self.update_where()
        self.show_family(rec.get("family"), rec.get("model"))

    def show_family(self, family, model=None):
        for i, f in enumerate(self.fams):
            if f["family"] == family:
                self.families.setCurrentRow(i)
                for j in range(self.sizes.topLevelItemCount()):
                    if self.sizes.topLevelItem(j).data(0, Qt.ItemDataRole.UserRole)["model"] == model:
                        self.sizes.setCurrentItem(self.sizes.topLevelItem(j))
                return
        self.families.setCurrentRow(0)

    def family_changed(self, i):
        if i < 0:
            return
        f = self.fams[i]
        rec = self.cat.get("recommendation") or {}
        self.title.setText(f["title"])
        self.about.setText(" · ".join(x for x in (f.get("by"), f.get("about"),
                                                    "experimental" if f["experimental"] else "") if x))
        self.sizes.clear()
        best = None
        for s in f["sizes"]:
            fit = s.get("on_this_pc") or "?"
            ram = s.get("ram_needed_gb")
            item = QTreeWidgetItem([s["model"], f"{s['download_gb']:.1f} GB", f"{ram} GB" if ram else "",
                                    fit, "installed" if s["installed"] else
                                    ("recommended" if (f["family"], s["model"]) == (rec.get("family"), rec.get("model")) else "")])
            item.setForeground(3, QBrush(QColor(FIT_COLOUR.get(fit, "#fbbf24"))))
            item.setData(0, Qt.ItemDataRole.UserRole, {"family": f["family"], **s})
            self.sizes.addTopLevelItem(item)
            if best is None and fit == "fits":
                best = item
        for c in range(4):
            self.sizes.resizeColumnToContents(c)
        self.vision.setEnabled(bool(f.get("images")))
        self.sizes.setCurrentItem(best or self.sizes.topLevelItem(0))

    def size_changed(self, item, _prev=None):
        s = item.data(0, Qt.ItemDataRole.UserRole) if item else None
        self.size_about.setText(s.get("about", "") if s else "")
        self.update_where()

    def selected(self):
        item = self.sizes.currentItem()
        return item.data(0, Qt.ItemDataRole.UserRole) if item else None

    def update_where(self):
        d = self.target or data_dir(self.host.root())
        s = self.selected()
        need = (s["download_gb"] + 8) if s else 0           # setup's own margin for what it unpacks beside the download
        free = free_gb(d)
        short = s and free < need
        shown = str(d).replace(str(Path.home()), "~", 1)
        self.where.setText(f"Model files go to {shown} · {free:.0f} GB free"
                           + (f" · <span style='color:#f87171'>about {need:.0f} GB needed</span>" if short else ""))
        busy = self.run.running()
        self.download.setEnabled(bool(s) and not short and not busy)
        self.download.setText("Installed: install again" if s and s["installed"] else "Download and install")

    def choose_dir(self):
        d = QFileDialog.getExistingDirectory(self, "Folder for model files (setup remembers it)", str(Path.home()))
        if d:
            self.target = Path(d)
            self.update_where()

    def install(self):
        s = self.selected()
        if not s or not self.host.before_setup(f"Download and install {s['family']} {s['model']} "
                                               f"({s['download_gb']:.0f} GB)?"):
            return
        args = ["--yes", "--no-start", "--family", s["family"], "--model", s["model"]]
        if self.context.currentData():
            args += ["--context", str(self.context.currentData())]
        if self.vision.isEnabled() and self.vision.currentIndex():
            args += ["--vision", "yes" if self.vision.currentIndex() == 1 else "no"]
        if s["family"] in ("qwen", "coder"):                 # as PolyStrata's own MCP installer does
            args += ["--experimental-speed-projection", "off"]
        if self.target:
            args += ["--data-dir", str(self.target)]
        self.run.start(self.host.root(), args)
        self.update_where()

    def ended(self, code, config):
        self.update_where()
        if code == 0:
            self.added.emit(config)
            self.load()
