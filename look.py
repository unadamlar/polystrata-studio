"""The look shared by every window: the dark theme and list rows drawn as cards."""
import os
from pathlib import Path

from PyQt6.QtCore import QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QFont, QFontDatabase, QFontMetrics, QPainter
from PyQt6.QtWidgets import QStyle, QStyledItemDelegate

ACCENT = "#7c6cf6"
GREEN, AMBER, RED, GREY = "#6ee7a8", "#fbbf24", "#f87171", "#8b8b94"


def style():
    """The dark theme (after LM Studio). Writes the toggle-switch pictures it uses to the cache folder."""
    cache = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "polystrata-studio"
    cache.mkdir(parents=True, exist_ok=True)
    for name, fill, x, knob in (("on", ACCENT, 21, "#ffffff"), ("off", "#34343c", 11, "#a1a1aa")):
        (cache / f"switch-{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="18"><rect width="32" height="18" rx="9" '
            f'fill="{fill}"/><circle cx="{x}" cy="9" r="6.5" fill="{knob}"/></svg>')
    for direction, points in (("down", "1 1.5 6 6.5 11 1.5"), ("up", "1 6.5 6 1.5 11 6.5")):
        (cache / f"chevron-{direction}.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="12" height="8" viewBox="0 0 12 8">'
            f'<path d="M{points}" stroke="#b8b8c4" stroke-width="1.6" fill="none"/></svg>')
    return """
QWidget { background: transparent; color: #e7e7ea; font-size: 9.5pt; }
QWidget#root { background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #0f0f13, stop:1 #121019); }
QFrame#sidebar, QFrame#center, QFrame#panel {
    background: #17171c; border: 1px solid #24242b; border-radius: 12px; }
QDialog, QMessageBox, QFileDialog, QMenu { background: #17171c; }
QLabel#brand { font-size: 11.5pt; font-weight: 700; color: #f2f2f5; }
QLabel#caption { color: #7d7d88; font-size: 7.5pt; font-weight: 700; }
QLabel#title { font-size: 15pt; font-weight: 650; color: #f4f4f6; }
QLabel#status { font-size: 10.5pt; }
QLabel#muted, QLabel#help, QLabel#flag { color: #8b8b96; }
QLabel#flag { font-family: "MONO"; font-size: 8pt; }
QLabel#rec { color: #6ee7a8; }
QLabel#link { color: #a99ffb; }
QLabel#badge { background: rgba(124, 108, 246, 46); color: #cbc4ff; border: 1px solid rgba(124, 108, 246, 90);
    border-radius: 8px; padding: 0 7px; font-size: 7.5pt; font-weight: 700; }
QLabel#chip { border-radius: 9px; padding: 2px 9px; font-size: 7.5pt; font-weight: 700;
    background: rgba(139, 139, 148, 40); color: #b4b4bd; }
QLabel#chip[state="ready"] { background: rgba(110, 231, 168, 36); color: #6ee7a8; }
QLabel#chip[state="busy"] { background: rgba(124, 108, 246, 50); color: #cbc4ff; }
QLabel#chip[state="loading"] { background: rgba(251, 191, 36, 36); color: #fbbf24; }
QLabel#chip[state="failed"] { background: rgba(248, 113, 113, 40); color: #f87171; }
QLabel#rowtitle[changed="true"] { color: #cbc4ff; font-weight: 600; }
QFrame#row { border-left: 2px solid transparent; border-radius: 7px; }
QFrame#row:hover { background: #1f1f25; }
QFrame#row[changed="true"] { background: rgba(124, 108, 246, 26); border-left: 2px solid ACCENT; }
QLineEdit, QComboBox, QSpinBox, QPlainTextEdit, QListWidget {
    background: #1d1d22; border: 1px solid #2a2a32; border-radius: 8px; padding: 4px 7px;
    selection-background-color: #5b4ee6; }
QLineEdit:hover, QComboBox:hover, QSpinBox:hover { border-color: #3a3a44; }
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QPlainTextEdit:focus { border-color: ACCENT; }
QComboBox::drop-down { border: none; width: 18px; }
QWidget#benchmark QComboBox::drop-down { width: 28px; }
QWidget#benchmark QComboBox::down-arrow, QComboBox#profile::down-arrow { image: url(CHEVRON_DOWN); width: 12px; height: 8px; }
QWidget#benchmark QSpinBox::up-button, QWidget#benchmark QSpinBox::down-button { width: 26px; border: none; }
QWidget#benchmark QSpinBox::up-arrow { image: url(CHEVRON_UP); width: 10px; height: 6px; }
QWidget#benchmark QSpinBox::down-arrow { image: url(CHEVRON_DOWN); width: 10px; height: 6px; }
QWidget#benchmark QComboBox, QWidget#benchmark QSpinBox { min-height: 23px; padding-left: 10px; }
QPushButton#contextMode { border-radius: 0; border: 1px solid #34343c; color: #b8b8c4; }
QPushButton#contextMode[edge="first"] { border-top-left-radius: 8px; border-bottom-left-radius: 8px; }
QPushButton#contextMode[edge="last"] { border-top-right-radius: 8px; border-bottom-right-radius: 8px; }
QPushButton#contextMode:checked { background: #393265; border-color: ACCENT; color: white; font-weight: 600; }
QComboBox QAbstractItemView { background: #1d1d22; border: 1px solid #2a2a32; selection-background-color: #3a3270; }
QPlainTextEdit { font-size: 8.5pt; background: #121216; }
QListWidget { padding: 4px; background: #131317; outline: none; }
QTextBrowser { background: #131317; border: 1px solid #24242b; border-radius: 10px;
    selection-background-color: #5b4ee6; }
QPushButton { background: #24242b; border: 1px solid #31313a; border-radius: 8px; padding: 6px 14px; color: #e7e7ea; }
QPushButton:hover { background: #2c2c34; border-color: #3c3c46; }
QPushButton:pressed { background: #202026; }
QPushButton:disabled { color: #5a5a64; background: #1b1b20; border-color: #26262c; }
QPushButton#primary { border: 1px solid #8576ff; color: white; font-weight: 650;
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #8070fa, stop:1 #5f50ea); }
QPushButton#primary:hover { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #8d7ffb, stop:1 #6a5cf0); }
QPushButton#primary:disabled { background: #2a2650; border-color: #2f2b5c; color: #8f89c4; }
QPushButton#flat { background: transparent; border: none; text-align: left; padding: 6px 8px; color: #c8c8d2;
    border-radius: 7px; }
QPushButton#flat:hover { background: #22222a; color: #f2f2f5; }
QPushButton#flat:disabled { color: #55555f; }
QPushButton#nav { background: transparent; border: none; border-radius: 8px; text-align: left; padding: 7px 10px;
    color: #b8b8c4; font-weight: 600; }
QPushButton#nav:hover { background: #1f1f27; color: #f2f2f5; }
QPushButton#nav:checked { background: rgba(124, 108, 246, 40); color: #ffffff; border-left: 3px solid ACCENT;
    padding-left: 7px; }
QPushButton#small { padding: 3px 10px; font-size: 8pt; border-radius: 7px; }
QPushButton#userec { background: transparent; border: 1px solid rgba(110, 231, 168, 70); color: #6ee7a8;
    padding: 2px 8px; font-size: 7.5pt; border-radius: 9px; }
QPushButton#userec:hover { background: rgba(110, 231, 168, 30); }
QPushButton#linkbtn { background: transparent; border: 1px solid #2f2b52; color: #b3aaff; padding: 3px 10px;
    font-size: 8pt; border-radius: 10px; }
QPushButton#linkbtn:hover { background: rgba(124, 108, 246, 30); border-color: ACCENT; }
QToolButton { background: transparent; border: none; color: #8b8b96; }
QToolButton:hover { color: #e7e7ea; }
QToolButton#info { font-size: 11pt; min-width: 14px; }
QToolButton#reset { font-size: 11pt; color: ACCENT; min-width: 16px; }
QToolButton#section { color: #a1a1ab; font-weight: 700; font-size: 7.5pt; padding: 5px 0; }
QCheckBox { spacing: 6px; }
QCheckBox::indicator { width: 32px; height: 18px; }
QCheckBox::indicator:unchecked { image: url(SWITCH_OFF); }
QCheckBox::indicator:checked { image: url(SWITCH_ON); }
QSlider::groove:horizontal { height: 4px; background: #2e2e36; border-radius: 2px; }
QSlider::sub-page:horizontal { background: ACCENT; border-radius: 2px; }
QSlider::handle:horizontal { background: #f2f2f5; width: 14px; height: 14px; margin: -5px 0; border-radius: 7px; }
QProgressBar { background: #24242b; border: none; border-radius: 3px; }
QProgressBar::chunk { border-radius: 3px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6a5cf0, stop:1 #a08cff); }
QTabWidget::pane { border: none; }
QTabBar::tab { background: transparent; color: #8b8b96; padding: 6px 12px; border: none; }
QTabBar::tab:selected { color: #f2f2f5; border-bottom: 2px solid ACCENT; }
QTabBar::tab:hover:!selected { color: #c8c8d2; }
QFrame#problem { background: rgba(239, 68, 68, 24); border: 1px solid #6f2626; border-radius: 10px; }
QLabel#problemtext { background: rgba(239, 68, 68, 24); border: 1px solid #6f2626; border-radius: 10px; padding: 9px; }
QFrame#recbox { border: 1px solid #3d3490; border-radius: 10px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgba(124, 108, 246, 46), stop:1 rgba(124, 108, 246, 12)); }
QFrame#restartbox { background: rgba(251, 191, 36, 22); border: 1px solid #6b5216; border-radius: 10px; }
QFrame#infobox { background: #131317; border: 1px solid #24242b; border-radius: 10px; }
QTreeWidget { background: #131317; border: 1px solid #24242b; border-radius: 10px; outline: none; }
QTreeWidget::item { padding: 6px 2px; border: none; }
QTreeWidget::item:hover { background: #1d1d23; }
QTreeWidget::item:selected { background: #2b2656; color: white; }
QHeaderView::section { background: #131317; color: #7d7d88; border: none; border-bottom: 1px solid #24242b;
    padding: 6px 4px; font-size: 7.5pt; font-weight: 700; }
QScrollArea { border: none; background: transparent; }
QScrollBar:vertical { background: transparent; width: 8px; margin: 2px; }
QScrollBar::handle:vertical { background: #34343c; border-radius: 3px; min-height: 30px; }
QScrollBar::handle:vertical:hover { background: #44444e; }
QScrollBar:horizontal { background: transparent; height: 8px; margin: 2px; }
QScrollBar::handle:horizontal { background: #34343c; border-radius: 3px; min-width: 30px; }
QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page { height: 0; width: 0; background: none; }
QSplitter::handle:horizontal { background: transparent; width: 10px; }
QSplitter#logsplit::handle { background: transparent; }
QSplitter#logsplit::handle:hover { background: rgba(124, 108, 246, 60); border-radius: 3px; }
QToolTip { background: #24242b; color: #e7e7ea; border: 1px solid #383842; padding: 6px; border-radius: 6px; }
""".replace("ACCENT", ACCENT).replace("MONO", QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont).family()) \
        .replace("CHEVRON_DOWN", (cache / "chevron-down.svg").as_posix()) \
        .replace("CHEVRON_UP", (cache / "chevron-up.svg").as_posix()) \
        .replace("SWITCH_OFF", (cache / "switch-off.svg").as_posix()).replace("SWITCH_ON", (cache / "switch-on.svg").as_posix())


class Cards(QStyledItemDelegate):
    """List rows drawn as cards: a title, a muted second line and coloured chips. Rows carry them as item data:
    SUB (text), CHIPS ([(text, colour)]); a row with HEADER set is a section caption."""
    SUB, CHIPS, HEADER = Qt.ItemDataRole.UserRole + 11, Qt.ItemDataRole.UserRole + 12, Qt.ItemDataRole.UserRole + 13
    SECTION = Qt.ItemDataRole.UserRole + 14
    WRAP = Qt.TextFlag.TextWordWrap

    def __init__(self, view):
        super().__init__(view)
        view.setResizeMode(view.ResizeMode.Adjust)          # re-measure wrapped titles when the list is resized

    @staticmethod
    def fonts(option):
        title_f = QFont(option.font)
        title_f.setWeight(QFont.Weight.DemiBold)
        sub_f = QFont(option.font)
        sub_f.setPointSizeF(max(7.0, option.font.pointSizeF() - 1.5))
        chip_f = QFont(sub_f)
        chip_f.setBold(True)
        chip_f.setPointSizeF(sub_f.pointSizeF() - 0.5)
        return title_f, sub_f, chip_f

    def title_extra(self, option, index, width):
        """Title width left of the chips, and the height its wrapped lines add beyond one line."""
        title_f, _, chip_f = self.fonts(option)
        fm = QFontMetrics(chip_f)
        w = int(width - 30 - sum(fm.horizontalAdvance(t) + 19 for t, _ in index.data(self.CHIPS) or []))
        fm = QFontMetrics(title_f)
        return w, fm.boundingRect(0, 0, max(w, 1), 10000, self.WRAP, index.data() or "").height() - fm.height()

    def sizeHint(self, option, index):
        if index.data(self.HEADER):
            return QSize(option.rect.width(), 30)
        width = self.parent().viewport().width()
        h = (50 if index.data(self.SUB) else 34) + self.title_extra(option, index, width)[1]
        return QSize(width, h + (26 if index.data(self.SECTION) else 0))

    def paint(self, p, option, index):
        p.save()
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(option.rect).adjusted(2, 2, -2, -2)
        if index.data(self.HEADER) or index.data(self.SECTION):
            f = QFont(option.font)
            f.setPointSizeF(7.5)
            f.setBold(True)
            p.setFont(f)
            p.setPen(QColor(GREY))
            p.drawText(QRectF(r.left() + 8, r.top() + 3, r.width() - 8, 22),
                       Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, index.data(self.SECTION) or index.data())
            if index.data(self.HEADER):
                p.restore()
                return
            r.adjust(0, 26, 0, 0)
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        if selected or option.state & QStyle.StateFlag.State_MouseOver:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#2b2656" if selected else "#1e1e24"))
            p.drawRoundedRect(r, 8, 8)
            if selected:
                p.setBrush(QColor(ACCENT))
                p.drawRoundedRect(QRectF(r.left(), r.top() + 8, 3, r.height() - 16), 1.5, 1.5)
        title_f, sub_f, chip_f = self.fonts(option)
        title_w, extra = self.title_extra(option, index, option.rect.width())
        sub = index.data(self.SUB)
        line1 = QRectF(r.left() + 12, r.top() + (7 if sub else 0), r.width() - 20, 20 + extra if sub else r.height())
        first_y = line1.center().y() - extra / 2               # middle of the title's first line
        # chips, right to left on the first line
        right = line1.right()
        fm = QFontMetrics(chip_f)
        p.setFont(chip_f)
        for text, colour in reversed(index.data(self.CHIPS) or []):
            w = fm.horizontalAdvance(text) + 14
            box = QRectF(right - w, first_y - 9, w, 18)
            c = QColor(colour)
            bg = QColor(c)
            bg.setAlpha(42)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(bg)
            p.drawRoundedRect(box, 9, 9)
            p.setPen(c)
            p.drawText(box, Qt.AlignmentFlag.AlignCenter, text)
            right -= w + 5
        p.setFont(title_f)
        p.setPen(QColor("#ffffff" if selected else "#e7e7ea"))
        p.drawText(QRectF(line1.left(), line1.top(), title_w, line1.height()),
                   Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter | self.WRAP, index.data() or "")
        if sub:
            p.setFont(sub_f)
            p.setPen(QColor("#9a9aa6"))
            line2 = QRectF(line1.left(), line1.bottom() + 1, r.width() - 20, 18)
            p.drawText(line2, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                       QFontMetrics(sub_f).elidedText(sub, Qt.TextElideMode.ElideRight, int(line2.width())))
        p.restore()
