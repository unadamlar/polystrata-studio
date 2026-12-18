"""Shared desktop theme, model artwork and list rows."""
import os
from functools import lru_cache
from pathlib import Path

from PyQt6.QtCore import QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QFont, QFontDatabase, QFontMetrics, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PyQt6.QtWidgets import QStyle, QStyledItemDelegate, QWidget

ACCENT = "#ff783e"
GREEN, AMBER, RED, GREY = "#86d9b2", "#efbd70", "#ff8e83", "#a4a7a9"


@lru_cache(maxsize=None)
def icon(name, colour="#c4c6c7"):
    paths = {
        "library": "M3 4h4v16H3z M10 4h3v16h-3z M16 5l3-1 3 15-3 1z",
        "download": "M12 3v12m-5-5 5 5 5-5M3 15v5h18v-5",
        "benchmark": "M3 19a10 10 0 1 1 18 0M12 14l5-6M5 14h1M12 6v1M18 14h1",
        "refresh": "M20 10a8 8 0 1 0-1 7M20 4v6h-6",
        "update": "M12 21V8m-5 5 5-5 5 5M4 3h16",
        "remove": "M4 12h16",
        "start": "M6 4v16l13-8z",
        "stop": "M5 5h14v14H5z",
        "chat": "M3 4h18v13H9l-6 4z",
        "folder": "M2 6V4h7l3 3h10v13H2z M2 10h20",
        "search": "M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0zM15 15l6 6",
        "reset": "M4 10a8 8 0 1 1 1 7M4 4v6h6",
        "right": "M9 6l6 6-6 6",
        "down": "M6 9l6 6 6-6",
        "up": "M6 15l6-6 6 6",
    }
    fill = colour if name in ("start", "stop") else "none"
    pix = QPixmap()
    pix.loadFromData(f'<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24">'
                     f'<path d="{paths[name]}" stroke="{colour}" fill="{fill}" stroke-width="1.8" '
                     'stroke-linecap="round" stroke-linejoin="round"/></svg>'.encode())
    pix.setDevicePixelRatio(2)
    return QIcon(pix)


class Strata(QWidget):
    """A cross-section drawn at the width of the model pane."""

    def __init__(self):
        super().__init__()
        self.setFixedHeight(104)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.scale(self.width() / 460, self.height() / 104)
        lines = min(22, self.height() // 4)
        for i in range(lines + 1):
            t = i / lines
            path = QPainterPath()
            path.moveTo(-2, 55 + 31 * t)
            path.cubicTo(64, 54 + 42 * t, 89, 8 + 85 * t, 158, 36 + 32 * t)
            path.cubicTo(249, 73 - 17 * t, 258, 59 - 26 * t, 333, 21 + 40 * t)
            path.cubicTo(394, -10 + 109 * t, 413, 44 + 17 * t, 462, 22 + 60 * t)
            colour = QColor(ACCENT)
            colour.setAlpha(int(245 - 176 * t))
            p.setPen(QPen(colour, 0))
            p.drawPath(path)


def style():
    cache = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "polystrata-studio"
    cache.mkdir(parents=True, exist_ok=True)
    for name, fill, x, knob in (("on", ACCENT, 22, "#191a1b"), ("off", "#474a4d", 9, "#c2c5c6")):
        (cache / f"switch-{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="31" height="18">'
            f'<rect width="31" height="18" rx="9" fill="{fill}"/>'
            f'<circle cx="{x}" cy="9" r="6" fill="{knob}"/></svg>')
    (cache / "tick.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12">'
                                    '<path d="M2 6l3 3 5-6" fill="none" stroke="#181a1b" stroke-width="2"/></svg>')
    (cache / "arrow.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12">'
                                     '<path d="M2 4l4 4 4-4" fill="none" stroke="#b6b9b9" stroke-width="1.5"/></svg>')
    for direction, points in (("down", "1 1.5 6 6.5 11 1.5"), ("up", "1 6.5 6 1.5 11 6.5")):
        (cache / f"chevron-{direction}.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="12" height="8" viewBox="0 0 12 8">'
            f'<path d="M{points}" stroke="#b8b8c4" stroke-width="1.6" fill="none"/></svg>')
    return """
QWidget { background: transparent; color: #edece7; font-size: 10pt; }
QWidget#root, QFrame#center { background: #1b1d1e; }
QFrame#sidebar, QFrame#top { background: #141617; }
QFrame#sidebar { border-right: 1px solid #343638; }
QFrame#top { border-bottom: 1px solid #343638; }
QFrame#panel { background: #202223; }
QFrame#rule { background: #37393a; max-height: 1px; min-height: 1px; }
QDialog, QMessageBox, QFileDialog, QMenu { background: #242627; }
QMenu { border: 1px solid #444649; padding: 4px; }
QMenu::item { padding: 7px 14px; }
QMenu::item:selected { background: #3a3d3f; }
QLabel#brand { font-size: 13pt; font-weight: 700; }
QLabel#caption { color: #a4a7a9; font-size: 8pt; font-weight: 650; letter-spacing: 1px; }
QLabel#title { font-size: 17pt; font-weight: 650; color: #faf8f2; }
QLabel#muted, QLabel#help, QLabel#flag, QLabel#file { color: #aeb1b2; }
QLabel#flag, QLabel#file, QLabel#meter { font-family: "MONO"; font-size: 8.5pt; }
QLabel#meter { color: #d3d5d3; }
QLabel#modelTitle { font-size: 15pt; font-weight: 650; color: #faf8f2; }
QLabel#updateNote { color: #aeb1b2; font-size: 9pt; }
QLabel#rec { color: GREEN; }
QLabel#badge { color: #ed996e; font-size: 8.5pt; padding-right: 10px; }
QLabel#chip { background: #8c9093; border-radius: 4px; }
QLabel#chip[state="ready"] { background: GREEN; }
QLabel#chip[state="busy"] { background: ACCENT; }
QLabel#chip[state="loading"] { background: AMBER; }
QLabel#chip[state="failed"] { background: RED; }
QLabel#rowtitle[changed="true"] { color: #ffab80; }
QFrame#row { border-left: 2px solid transparent; }
QFrame#row:hover { background: #292c2d; }
QFrame#row[changed="true"] { background: #302924; border-left: 2px solid ACCENT; }
QLineEdit, QComboBox, QSpinBox, QPlainTextEdit {
    background: #17191a; border: 1px solid #393c3e; border-radius: 4px; padding: 5px 8px;
    selection-background-color: #88432a; selection-color: white; }
QLineEdit:hover, QComboBox:hover, QSpinBox:hover { border-color: #56595b; }
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QPlainTextEdit:focus { border-color: ACCENT; }
QComboBox { padding-right: 26px; }
QComboBox::drop-down { border: none; width: 26px; }
QComboBox::down-arrow { image: url(ASSETS/arrow.svg); }
QWidget#benchmark QComboBox::drop-down { width: 28px; }
QWidget#benchmark QComboBox::down-arrow, QComboBox#profile::down-arrow { image: url(ASSETS/chevron-down.svg); width: 12px; height: 8px; }
QWidget#benchmark QSpinBox::up-button, QWidget#benchmark QSpinBox::down-button { width: 26px; border: none; }
QWidget#benchmark QSpinBox::up-arrow { image: url(ASSETS/chevron-up.svg); width: 10px; height: 6px; }
QWidget#benchmark QSpinBox::down-arrow { image: url(ASSETS/chevron-down.svg); width: 10px; height: 6px; }
QWidget#benchmark QComboBox, QWidget#benchmark QSpinBox { min-height: 23px; padding-left: 10px; }
QPushButton#contextMode { border-radius: 0; border: 1px solid #414445; color: #c0c3c4; }
QPushButton#contextMode[edge="first"] { border-top-left-radius: 8px; border-bottom-left-radius: 8px; }
QPushButton#contextMode[edge="last"] { border-top-right-radius: 8px; border-bottom-right-radius: 8px; }
QPushButton#contextMode:checked { background: #493126; border-color: ACCENT; color: white; font-weight: 600; }
QComboBox QAbstractItemView { background: #242627; border: 1px solid #515455; selection-background-color: #73402b; }
QPlainTextEdit { font-size: 9pt; background: #141617; padding: 10px; }
QTextBrowser { background: #17191a; border: 1px solid #393c3e; selection-background-color: #88432a; }
QListWidget { padding: 0; border: none; outline: none; }
QPushButton { background: #303234; border: 1px solid #414445; border-radius: 5px; padding: 7px 14px; }
QPushButton:hover { background: #3e4142; border-color: #55595b; }
QPushButton:pressed { background: #242729; }
QPushButton:disabled { color: #818487; background: #252728; border-color: #323435; }
QPushButton#primary { border-color: ACCENT; color: #17191a; font-weight: 700; background: ACCENT; }
QPushButton#primary:hover { background: #ff955d; }
QPushButton#primary:pressed { background: #eb652a; }
QPushButton#primary:disabled { background: #463229; border-color: #51382c; color: #bc907a; }
QPushButton#flat, QPushButton#nav { background: transparent; border: none; text-align: left;
    padding: 9px 10px; color: #c0c3c4; }
QPushButton#flat:hover, QPushButton#nav:hover { background: #252728; color: white; }
QPushButton#flat:disabled { color: #747779; }
QPushButton#nav { font-weight: 600; }
QPushButton#nav:checked { background: #303234; color: #ffab80; }
QPushButton#small { padding: 4px 9px; font-size: 9pt; }
QPushButton#userec { background: transparent; border: none; color: GREEN; padding: 2px 0; font-size: 8.5pt; }
QPushButton#userec:hover { background: #294239; }
QPushButton#linkbtn { background: transparent; border: none; color: #ff9a68; padding: 5px 6px; font-size: 9pt; }
QPushButton#linkbtn:hover, QPushButton#linkbtn:checked { background: #422f25; }
QToolButton { background: transparent; border: none; color: #a4a7a9; }
QToolButton:hover { color: white; }
QToolButton#info, QToolButton#reset { padding: 3px; border-radius: 3px; }
QToolButton#info:hover, QToolButton#reset:hover, QToolButton#info:focus, QToolButton#reset:focus { background: #464849; }
QToolButton#section { color: #f3f1ec; font-weight: 650; font-size: 10.5pt; padding: 6px 0; }
QPushButton:focus { border-color: ACCENT; }
QToolButton:focus, QPushButton#flat:focus, QPushButton#nav:focus { color: #ffab80; }
QCheckBox#filter::indicator:focus { border-color: ACCENT; }
QCheckBox { spacing: 7px; }
QCheckBox::indicator { width: 31px; height: 18px; }
QCheckBox::indicator:unchecked { image: url(ASSETS/switch-off.svg); }
QCheckBox::indicator:checked { image: url(ASSETS/switch-on.svg); }
QCheckBox#filter { font-size: 9pt; color: #c6c8c9; }
QCheckBox#filter:checked { color: #ffab80; }
QCheckBox#filter::indicator { width: 12px; height: 12px; border: 1px solid #65696c; border-radius: 3px; image: none; }
QCheckBox#filter::indicator:checked { background: ACCENT; border-color: ACCENT; image: url(ASSETS/tick.svg); }
QSlider::groove:horizontal { height: 3px; background: #45494a; }
QSlider::sub-page:horizontal { background: ACCENT; }
QSlider::handle:horizontal { background: #eeece6; width: 14px; margin: -6px 0; border-radius: 7px; }
QProgressBar { background: #393c3e; border: none; }
QProgressBar::chunk { background: ACCENT; }
QProgressBar#meter::chunk { width: 4px; margin-right: 2px; background: #ff915c; }
QTabWidget::pane { border: none; }
QTabBar::tab { background: transparent; color: #a4a7a9; padding: 9px 12px; border: none; }
QTabBar::tab:selected { color: #f4f2ee; border-bottom: 2px solid ACCENT; }
QTabBar::tab:hover:!selected { color: white; }
QFrame#problem, QLabel#problemtext { background: #412424; border-left: 3px solid RED; padding: 9px; }
QFrame#recbox { border-left: 3px solid ACCENT; background: #2b2826; }
QFrame#restartbox { background: #382f22; border-left: 3px solid AMBER; }
QTreeWidget { background: #17191a; border: 1px solid #343638; outline: none; }
QTreeWidget::item { padding: 4px 5px; border: none; }
QTreeWidget::item:hover { background: #27292a; }
QTreeWidget::item:selected { background: #493126; color: white; }
QHeaderView::section { background: #252728; color: #c0c3c4; border: none; border-bottom: 1px solid #37393a;
    padding: 7px 8px; font-size: 9pt; font-weight: 600; }
QScrollArea { border: none; background: transparent; }
QScrollArea#why { border-left: 3px solid ACCENT; background: #2b2826; }
QLabel#whyText { color: #d3d1cb; padding: 6px 10px; font-size: 9pt; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle { background: #505456; border-radius: 3px; min-height: 30px; min-width: 30px; }
QScrollBar::handle:hover { background: #727679; }
QScrollBar:horizontal { background: transparent; height: 10px; margin: 2px; }
QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page { height: 0; width: 0; background: none; }
QSplitter::handle:horizontal { background: #383a3c; width: 1px; margin: 0 1px; }
QSplitter#logsplit::handle { background: #1b1d1e; }
QSplitter::handle:hover { background: ACCENT; }
QToolTip { background: #2c2e30; color: #eeece7; border: 1px solid #595c5e; padding: 7px; }
""".replace("ACCENT", ACCENT).replace("GREEN", GREEN).replace("AMBER", AMBER).replace("RED", RED) \
        .replace("MONO", QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont).family()) \
        .replace("ASSETS", cache.as_posix())


class ModelList(QStyledItemDelegate):
    SUB, CHIPS, HEADER = Qt.ItemDataRole.UserRole + 11, Qt.ItemDataRole.UserRole + 12, Qt.ItemDataRole.UserRole + 13
    SECTION = Qt.ItemDataRole.UserRole + 14

    def __init__(self, view):
        super().__init__(view)
        view.setResizeMode(view.ResizeMode.Adjust)
        view.setVerticalScrollMode(view.ScrollMode.ScrollPerPixel)

    def title(self, option, index):
        font = QFont(option.font)
        font.setWeight(QFont.Weight.DemiBold)
        # Measure before and after the scrollbar appears with the same wrap width.
        view = self.parent()
        width = max(1, view.width() - view.verticalScrollBar().sizeHint().width() - 26)
        fm = QFontMetrics(font)
        wrap = Qt.TextFlag.TextWordWrap
        bounds = fm.boundingRect(0, 0, width, 10000, wrap, index.data() or "")
        if bounds.width() > width:
            wrap = Qt.TextFlag.TextWrapAnywhere
            bounds = fm.boundingRect(0, 0, width, 10000, wrap, index.data() or "")
        return font, QRectF(13, 10, width, bounds.height()), wrap

    def sizeHint(self, option, index):
        if index.data(self.HEADER):
            return QSize(1, 38)
        _, rect, _ = self.title(option, index)
        height = int(rect.bottom()) + 31 + (20 if index.data(self.CHIPS) else 0)
        return QSize(1, height + (26 if index.data(self.SECTION) else 0))

    def paint(self, p, option, index):
        p.save()
        p.translate(option.rect.topLeft())
        r = QRectF(0, 0, option.rect.width(), option.rect.height())
        small = QFont(option.font)
        small.setPointSizeF(8.5)
        if index.data(self.HEADER):
            small.setBold(True)
            p.setFont(small)
            p.setPen(QColor(GREY))
            p.drawText(r.adjusted(12, 6, 0, 0), Qt.AlignmentFlag.AlignVCenter, index.data())
            p.restore()
            return
        if section := index.data(self.SECTION):
            small.setBold(True)
            p.setFont(small)
            p.setPen(QColor(GREY))
            p.drawText(QRectF(12, 0, r.width() - 12, 26), Qt.AlignmentFlag.AlignVCenter, section)
            small.setBold(False)
            p.translate(0, 26)
            r.setHeight(r.height() - 26)
        selected = option.state & QStyle.StateFlag.State_Selected
        if selected:
            p.fillRect(r, QColor("#372a23"))
            p.fillRect(QRectF(0, 0, 3, r.height()), QColor(ACCENT))
        elif option.state & QStyle.StateFlag.State_MouseOver:
            p.fillRect(r, QColor("#27292a"))
        font, rect, wrap = self.title(option, index)
        p.setFont(font)
        p.setPen(QColor("#ffac82" if selected else "#e8e8e5"))
        p.drawText(rect, wrap, index.data() or "")
        p.setFont(small)
        p.setPen(QColor("#afb1b2"))
        sub = QRectF(rect.left(), rect.bottom() + 3, rect.width(), 18)
        p.drawText(sub, Qt.AlignmentFlag.AlignVCenter,
                   QFontMetrics(small).elidedText(index.data(self.SUB) or "", Qt.TextElideMode.ElideRight, int(rect.width())))
        small.setBold(True)
        p.setFont(small)
        line = sub.translated(0, 20)
        for text, colour in index.data(self.CHIPS) or []:
            p.setPen(QColor(colour))
            p.drawText(line, Qt.AlignmentFlag.AlignVCenter, text)
            line.setLeft(line.left() + QFontMetrics(small).horizontalAdvance(text) + 12)
        p.restore()
