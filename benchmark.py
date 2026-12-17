"""Speed tests against the local PolyStrata server."""
import json
import math
import random
import secrets
import time
from statistics import median

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QColor
from PyQt6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from look import GREEN

HEADERS = ["Context", "Prefill\ntok/s", "Generation\ntok/s", "Overall\ntok/s", "Prompt", "Cached", "Output", "Total", "Time"]


def prompt(records):
    # Change the prefix before any shared text so repeats do fresh prefill.
    rng = random.Random(42)
    sites = ("Oakfield", "Riverside", "Hillcrest", "Southgate", "Lakeside")
    actions = ("inspected the route", "moved the equipment", "revised the schedule", "reviewed the budget")
    lines = [f"Project {secrets.randbelow(10**12):012d}. Field notes:"]
    for i in range(records):
        lines.append(f"Day {i + 1}. At {rng.choice(sites)} the team {rng.choice(actions)} "
                     f"and logged {rng.randrange(10, 99)} hours of work.")
    lines.append("Write a detailed report of at least 1,000 words comparing progress at each site. "
                 "Use examples from the notes and recommend next steps for each team.")
    return "\n".join(lines)


def measurement(data, elapsed):
    usage, timing = data.get("usage") or {}, data.get("timings") or {}
    if not isinstance(usage, dict) or not isinstance(timing, dict):
        raise TypeError("Unexpected token counts or timings.")
    prefill, generation = timing.get("prompt_per_second"), timing.get("predicted_per_second")
    if not all(isinstance(v, (int, float)) and math.isfinite(v) and v > 0 for v in (prefill, generation)):
        raise ValueError("No usable prefill or generation timing. Check the server log and engine version.")
    inputs, outputs, cached = usage.get("prompt_tokens"), usage.get("completion_tokens"), timing.get("cache_n")
    if not all(isinstance(v, int) for v in (inputs, outputs, cached)) or not (0 <= cached < inputs and outputs > 0):
        raise ValueError("The server did not report valid token counts.")
    total = inputs + outputs
    return prefill, generation, (total - cached) / elapsed, inputs, cached, outputs, total, elapsed


class Benchmarks(QWidget):
    def __init__(self, host):
        super().__init__()
        self.host = host
        self.network = QNetworkAccessManager(self)
        self.reply = None
        self.message = ""
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.addWidget(QLabel("Benchmarks", objectName="title"))
        self.model = QLabel(objectName="status", textFormat=Qt.TextFormat.PlainText, wordWrap=True)
        layout.addWidget(self.model)
        self.setup = QWidget()
        grid = QGridLayout(self.setup)
        grid.setContentsMargins(0, 6, 0, 6)
        grid.setHorizontalSpacing(18)
        self.lengths = []
        for i, (name, sizes) in enumerate((("Short", (256, 512, 1024, 2048)),
                                           ("Long", (4096, 8192, 16384, 32768, 65536, 120000)))):
            check = QCheckBox(f"{name} context", checked=i == 0)
            size = QComboBox()
            for n in sizes:
                size.addItem(f"≈ {n:,} tokens", n)
            size.setCurrentIndex(1)
            size.setEnabled(check.isChecked())
            check.toggled.connect(size.setEnabled)
            check.toggled.connect(self.changed)
            size.currentIndexChanged.connect(self.changed)
            grid.addWidget(check, 0, i)
            grid.addWidget(size, 1, i)
            self.lengths.append((name, check, size))
        self.output = QSpinBox(minimum=16, maximum=4096, value=128, singleStep=16)
        self.runs = QSpinBox(minimum=1, maximum=10, value=3)
        self.output.valueChanged.connect(self.changed)
        self.runs.valueChanged.connect(self.changed)
        for i, (title, control) in enumerate((("Max output tokens", self.output), ("Runs per context", self.runs)), 2):
            grid.addWidget(QLabel(title), 0, i)
            grid.addWidget(control, 1, i)
        layout.addWidget(self.setup)
        self.run = QPushButton("Run benchmark", objectName="primary")
        self.run.clicked.connect(self.start)
        self.stop = QPushButton("Cancel", visible=False)
        self.stop.clicked.connect(lambda: self.cancel())
        self.status = QLabel(wordWrap=True, textFormat=Qt.TextFormat.PlainText)
        controls = QHBoxLayout()
        controls.addWidget(self.run)
        controls.addWidget(self.stop)
        controls.addWidget(self.status, 1)
        layout.addLayout(controls)
        self.progress = QProgressBar(textVisible=False, value=0)
        self.progress.setFixedHeight(5)
        layout.addWidget(self.progress)
        heading = QHBoxLayout()
        heading.addWidget(QLabel("RESULTS", objectName="caption"), 1)
        self.copy = QPushButton("Copy results", objectName="small", enabled=False)
        self.copy.clicked.connect(self.copy_results)
        heading.addWidget(self.copy)
        layout.addLayout(heading)
        self.results = QTreeWidget(indentation=14, uniformRowHeights=True)
        self.results.setHeaderLabels(HEADERS)
        header = self.results.header()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Interactive)
        header.resizeSection(0, 185)
        header.setMinimumSectionSize(76)
        for i in range(1, len(HEADERS)):
            self.results.headerItem().setTextAlignment(i, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(self.results, 1)
        layout.addWidget(QLabel("Expand a context for individual runs. The summary shows the median of each column.\n"
                                "Prefill and generation use engine timings. Overall counts uncached prompt and output "
                                "tokens per second over the full request. Total includes cached tokens.",
                                objectName="muted", wordWrap=True))

    def selected(self):
        return [(name, size.currentData()) for name, check, size in self.lengths if check.isChecked()]

    def changed(self):
        self.message = ""
        self.progress.setValue(0)
        self.refresh()

    def refresh(self):
        srv = self.host.srv
        health = srv.get("health") or {}
        limit = health.get("max_context") or 0
        label = srv["label"] if health else "No model ready"
        if limit:
            label += f"  ·  {limit:,} token window"
        if self.host.needs_restart():
            label += "  ·  Restart to include your settings changes."
        self.model.setText(label)
        if self.reply:
            if srv.get("running") and srv["running"] != self.identity:
                self.cancel("The running model changed. Start a new benchmark.")
            else:
                self.status.setText(f"{self.step}  ·  {time.monotonic() - self.started:.0f} s")
            return
        selected = self.selected()
        problem = ""
        if self.host.busy():
            problem = "Wait for Studio to finish its current task."
        elif not health:
            problem = "Start a model from the sidebar to benchmark it."
        elif srv.get("answering"):
            problem = "Wait for the current reply to finish."
        elif not selected:
            problem = "Choose short context, long context or both."
        elif limit and max(n for _, n in selected) + self.output.value() > limit:
            problem = f"Prompt and output need to fit the {limit:,} token window. Choose a smaller size."
        self.run.setEnabled(not problem)
        self.status.setText(problem or self.message or
                            "One warm-up, then a fresh prompt for each run. Keep other chats idle.")

    def start(self):
        self.host.poll()
        if not self.run.isEnabled():
            return
        self.server = self.host.srv
        self.identity = (self.server["since"], self.server["port"], self.server["health"]["model"])
        self.pending = self.selected()
        self.progress.setRange(0, len(self.pending) * self.runs.value())
        self.progress.setValue(0)
        self.setup.setEnabled(False)
        self.run.hide()
        self.stop.show()
        self.group = None
        self.step = "Warming up…"
        self.chat("Describe how a river forms.", 8, self.next_context)
        self.host.update_buttons()

    def cancel(self, message="Cancelled. Completed runs are still listed."):
        if self.reply:
            reply = self.reply
            self.finish(message)
            reply.abort()

    def finish(self, message):
        self.reply = None
        self.message = message
        self.setup.setEnabled(True)
        self.run.show()
        self.stop.hide()
        self.host.update_buttons()

    def post(self, path, body, then):
        req = QNetworkRequest(QUrl(f"http://127.0.0.1:{self.server['port']}/v1/{path}"))
        req.setAttribute(QNetworkRequest.Attribute.RedirectPolicyAttribute, QNetworkRequest.RedirectPolicy.ManualRedirectPolicy)
        req.setRawHeader(b"Content-Type", b"application/json")
        if self.server.get("key"):
            req.setRawHeader(b"Authorization", f"Bearer {self.server['key']}".encode())
        req.setTransferTimeout(30 * 60 * 1000)
        self.status.setText(self.step)
        self.started = time.monotonic()
        self.reply = reply = self.network.post(req, json.dumps(body).encode())

        def done():
            elapsed = time.monotonic() - self.started
            reply.deleteLater()
            if self.reply is not reply:
                return
            try:
                raw = bytes(reply.readAll())
                data = json.loads(raw) if raw else {}
                if not isinstance(data, dict):
                    raise TypeError("Unexpected server response.")
                if reply.error() != QNetworkReply.NetworkError.NoError or data.get("error"):
                    error = data.get("error")
                    raise ValueError(error.get("message") if isinstance(error, dict) else error or reply.errorString())
                if data.get("model") and data["model"] != self.identity[2]:
                    raise ValueError("The running model changed.")
                then(data, elapsed)
            except (TypeError, ValueError) as e:
                self.finish(f"Benchmark stopped. {e}")

        reply.finished.connect(done)

    def chat(self, text, tokens, then):
        # Omitting model keeps switch-on-request servers on the current model.
        self.post("chat/completions", {"messages": [{"role": "user", "content": text}], "max_tokens": tokens,
                                      "temperature": 0, "stream": False, "chat_template_kwargs": {"enable_thinking": False}}, then)

    def next_context(self, *_):
        if not self.pending:
            self.finish("Benchmark complete.")
            self.host.poll()
            return
        self.name, self.target = self.pending.pop(0)
        self.samples = []
        self.step = f"Sizing the {self.name.lower()} prompt…"
        self.records = self.target // 22
        self.attempts = 0
        self.count()

    def count(self):
        self.attempts += 1
        self.post("messages/count_tokens", {"messages": [{"role": "user", "content": prompt(self.records)}],
                                            "thinking": {"type": "disabled"}}, self.sized)

    def sized(self, data, _elapsed):
        n = data.get("input_tokens")
        if not isinstance(n, int) or n <= 0:
            raise ValueError("The server could not count prompt tokens.")
        if abs(n - self.target) > max(16, self.target * .01) and self.attempts < 4:
            self.records = min(self.target, max(1, round(self.records * self.target / n)))
            self.count()
            return
        limit = self.server["health"].get("max_context") or 0
        if limit and n + self.output.value() > limit:
            raise ValueError("The measured prompt and output exceed the context window. Choose a smaller size.")
        self.run_sample()

    def run_sample(self):
        self.step = f"{self.name} context  ·  Run {len(self.samples) + 1} of {self.runs.value()}"
        self.chat(prompt(self.records), self.output.value(), self.record)

    def record(self, data, elapsed):
        sample = measurement(data, elapsed)
        if self.group is None:
            title = f"{self.server['label']}  ·  {time.strftime('%H:%M:%S')}  ·  up to {self.output.value()} output tokens"
            self.group = QTreeWidgetItem([title])
            self.results.insertTopLevelItem(0, self.group)
            self.group.setFirstColumnSpanned(True)
            self.group.setExpanded(True)
            self.results.scrollToTop()
            self.copy.setEnabled(True)
        if not self.samples:
            self.summary = QTreeWidgetItem(self.group)
        self.samples.append(sample)
        n = len(self.samples)
        self.row(QTreeWidgetItem(self.summary), f"Run {n}", sample)
        self.row(self.summary, f"{self.name} · {self.target:,} ({n})", [median(col) for col in zip(*self.samples)])
        self.progress.setValue(self.progress.value() + 1)
        if n < self.runs.value():
            self.run_sample()
        else:
            self.next_context()

    @staticmethod
    def row(item, name, values):
        item.setText(0, name)
        for i, v in enumerate(values, 1):
            item.setText(i, f"{v:,.1f}" if i <= 3 else f"{v:.2f} s" if i == 8 else f"{v:,}")
            item.setTextAlignment(i, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            if i <= 3:
                item.setForeground(i, QColor(GREEN))

    def copy_results(self):
        rows = ["\t".join(HEADERS).replace("\n", " ")]
        for i in range(self.results.topLevelItemCount()):
            group = self.results.topLevelItem(i)
            rows.append(group.text(0))
            for j in range(group.childCount()):
                context = group.child(j)
                for item in [context, *(context.child(k) for k in range(context.childCount()))]:
                    rows.append("\t".join(item.text(c) for c in range(len(HEADERS))))
        QApplication.clipboard().setText("\n".join(rows))
