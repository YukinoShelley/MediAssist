"""
共享 UI 组件 v1 — 「医境」设计组件库
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
组件清单：
  PageHeader     — 页面标题（装饰性下划线 + 副标题）
  SectionTitle   — 区块标题
  InfoCard       — 信息展示卡片
  StatsCard      — 统计数字卡片
  NavCard        — 首页导航大卡片
  ResultCard     — 结果展示卡片
  btn            — 按钮工厂
  label          — 标签工厂
  hbox / vbox    — 布局快捷函数
  divider        — 装饰分隔线
  urgency_badge  — 紧急度标签
  json_editor_dialog / confirm_delete — 对话框工具
"""

from PyQt6.QtWidgets import (
    QFrame, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QWidget,
    QDialog, QTextEdit, QMessageBox
)
from PyQt6.QtCore import Qt
from ui.styles import Color, URGENCY_COLORS


# ═══════════════════════════════════════════════════════════
#  页面标题
# ═══════════════════════════════════════════════════════════
class PageHeader(QWidget):
    """统一页面标题组——装饰性图标 + 标题 + 副标题 + 细线"""
    def __init__(self, icon: str, title: str, subtitle: str = "",
                 parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 2, 0, 10)
        layout.setSpacing(3)

        title_row = QHBoxLayout()
        title_row.setSpacing(8)

        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet(
            f"font-size:22px;background:transparent;color:{Color.PRI};"
        )
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft)
        icon_lbl.setFixedWidth(28)
        title_row.addWidget(icon_lbl)

        text_col = QVBoxLayout()
        text_col.setSpacing(1)
        t = QLabel(title)
        t.setObjectName("pageTitle")
        text_col.addWidget(t)

        if subtitle:
            s = QLabel(subtitle)
            s.setObjectName("pageSubtitle")
            text_col.addWidget(s)
        title_row.addLayout(text_col, 1)
        layout.addLayout(title_row)

        # 装饰细线
        line = QFrame()
        line.setStyleSheet(
            f"background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {Color.PRI}, stop:0.3 {Color.GOLD}, "
            f"stop:0.7 transparent, stop:1 transparent);"
            f"max-height:1px;min-height:1px;border:none;"
        )
        layout.addWidget(line)


# ═══════════════════════════════════════════════════════════
#  区块标题
# ═══════════════════════════════════════════════════════════
class SectionTitle(QWidget):
    """区块小标题"""
    def __init__(self, text: str, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 4)
        layout.setSpacing(6)

        dot = QLabel("◆")
        dot.setStyleSheet(f"font-size:6px;color:{Color.GOLD};background:transparent;")
        layout.addWidget(dot)

        t = QLabel(text)
        t.setStyleSheet(
            f"font-size:13px;font-weight:bold;color:{Color.TXT};background:transparent;"
        )
        layout.addWidget(t)
        layout.addStretch()


# ═══════════════════════════════════════════════════════════
#  信息卡片
# ═══════════════════════════════════════════════════════════
class InfoCard(QFrame):
    """信息展示卡片"""
    def __init__(self, title: str, content: str,
                 title_color: str = None, parent=None):
        super().__init__(parent)
        title_color = title_color or Color.PRI
        self.setObjectName("card")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(6)

        t = QLabel(title)
        t.setStyleSheet(
            f"font-size:14px;font-weight:bold;color:{title_color};"
            f"background:transparent;"
        )
        lay.addWidget(t)

        self.text = QLabel(content)
        self.text.setWordWrap(True)
        self.text.setStyleSheet(
            f"font-size:12px;color:{Color.TXT_S};"
            f"background:transparent;line-height:1.6;"
        )
        lay.addWidget(self.text)


class ResultCard(QFrame):
    """标准结果卡片"""
    def __init__(self, title_text: str, content_text: str,
                 title_color: str = None):
        super().__init__()
        title_color = title_color or Color.PRI
        self.setObjectName("card")
        c = QVBoxLayout(self)
        c.setContentsMargins(16, 12, 16, 12)
        c.setSpacing(6)

        t = QLabel(title_text)
        t.setStyleSheet(
            f"font-size:14px;font-weight:bold;color:{title_color};"
            f"background:transparent;"
        )
        c.addWidget(t)

        info = QLabel(content_text)
        info.setWordWrap(True)
        info.setStyleSheet(
            f"font-size:12px;color:{Color.TXT_S};"
            f"padding:8px;background:{Color.BG};border-radius:6px;"
        )
        c.addWidget(info)


class StatsCard(QFrame):
    """统计数字卡片"""
    def __init__(self, icon: str, label_text: str, value: str,
                 accent_color: str = None, parent=None):
        super().__init__(parent)
        accent_color = accent_color or Color.PRI
        self.setObjectName("card")
        self.setMinimumHeight(80)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(4)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet("font-size:16px;background:transparent;")
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(icon_lbl)

        val = QLabel(value)
        val.setStyleSheet(
            f"font-size:22px;font-weight:bold;color:{accent_color};"
            f"background:transparent;"
        )
        val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(val)

        lbl = QLabel(label_text)
        lbl.setStyleSheet(
            f"font-size:10px;color:{Color.TXT_S};background:transparent;"
        )
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(lbl)


class NavCard(QPushButton):
    """首页导航大卡片——整个是一个按钮，内部单一 QLabel 排版"""
    def __init__(self, icon: str, title: str, desc: str,
                 accent_color: str, parent=None):
        super().__init__(parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(120)
        self.setObjectName("navCard")

        self.setStyleSheet(
            f"QPushButton#navCard{{background:{Color.CARD};border-radius:12px;"
            f"border:1px solid {Color.BORDER};text-align:left;padding:0;}}"
            f"QPushButton#navCard:hover{{background:{Color.C_HVR};"
            f"border:1.5px solid {accent_color};}}"
            f"QPushButton#navCard:pressed{{background:{Color.BG};}}"
        )

        # 单一 QLabel 承载全部内容
        content = QLabel(self)
        content.setTextFormat(Qt.TextFormat.RichText)
        content.setWordWrap(True)
        content.setStyleSheet(f"background:transparent;border:none;")
        content.setText(
            f'<table width="100%" cellpadding="0" cellspacing="0" border="0">'
            f'<tr>'
            f'<td width="32" valign="top" style="font-size:26px;">{icon}</td>'
            f'<td align="right" valign="top" style="font-size:15px;font-weight:bold;'
            f'color:{accent_color};">→</td>'
            f'</tr>'
            f'</table>'
            f'<div style="font-size:15px;font-weight:bold;color:{Color.TXT};'
            f'margin-top:4px;">{title}</div>'
            f'<div style="font-size:10px;color:{Color.TXT_S};margin-top:2px;">{desc}</div>'
        )

        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 14, 18, 14)
        lay.addWidget(content)


# ═══════════════════════════════════════════════════════════
#  按钮工厂
# ═══════════════════════════════════════════════════════════
_BTN_NAMES = {
    "primary": "primaryBtn",
    "gold": "goldBtn",
    "success": "successBtn",
    "ghost": "ghostBtn",
    "tag": "tagBtn",
    "danger": "dangerBtn",
    "tab": "tabBtn",
    "search_tab": "searchTabBtn",
}


def btn(text: str, style: str = "primary", fixed_height: int = 0,
        **kw) -> QPushButton:
    """按钮工厂 — primary / gold / success / ghost / tag / danger / tab / search_tab"""
    b = QPushButton(text)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    if fixed_height:
        b.setFixedHeight(fixed_height)
    b.setObjectName(_BTN_NAMES.get(style, "primaryBtn"))
    for k, v in kw.items():
        if k == "clicked":
            b.clicked.connect(v)
        elif hasattr(b, k):
            setattr(b, k, v)
    return b


# ═══════════════════════════════════════════════════════════
#  标签工厂
# ═══════════════════════════════════════════════════════════
def label(text: str, size: int = 12, weight: str = "normal",
          color: str = None, align: str = "left") -> QLabel:
    color = color or Color.TXT
    lbl = QLabel(text)
    wmap = {"normal": "", "bold": "bold", "600": "600"}
    lbl.setStyleSheet(
        f"font-size:{size}px;font-weight:{wmap.get(weight, weight)};"
        f"color:{color};background:transparent;"
    )
    amap = {
        "left": Qt.AlignmentFlag.AlignLeft,
        "center": Qt.AlignmentFlag.AlignCenter,
        "right": Qt.AlignmentFlag.AlignRight,
    }
    lbl.setAlignment(amap.get(align, Qt.AlignmentFlag.AlignLeft))
    return lbl


# ═══════════════════════════════════════════════════════════
#  布局快捷函数
# ═══════════════════════════════════════════════════════════
def hbox(widgets, spacing=8, margin=(0, 0, 0, 0)):
    w = QWidget()
    lay = QHBoxLayout(w)
    lay.setContentsMargins(*margin)
    lay.setSpacing(spacing)
    for child in widgets:
        if child is None:
            lay.addStretch()
        elif isinstance(child, int):
            lay.addSpacing(child)
        else:
            lay.addWidget(child)
    return w


def vbox(widgets, spacing=8, margin=(0, 0, 0, 0)):
    w = QWidget()
    lay = QVBoxLayout(w)
    lay.setContentsMargins(*margin)
    lay.setSpacing(spacing)
    for child in widgets:
        if child is None:
            lay.addStretch()
        elif isinstance(child, int):
            lay.addSpacing(child)
        else:
            lay.addWidget(child)
    return w


# ═══════════════════════════════════════════════════════════
#  装饰分隔线
# ═══════════════════════════════════════════════════════════
def divider(margin=(8, 0)):
    line = QFrame()
    line.setStyleSheet(
        f"background:{Color.BORDER};max-height:1px;min-height:1px;border:none;"
    )
    w = QWidget()
    lay = QVBoxLayout(w)
    lay.setContentsMargins(margin[0], margin[1], margin[0], margin[1])
    lay.addWidget(line)
    return w


# ═══════════════════════════════════════════════════════════
#  紧急度标签
# ═══════════════════════════════════════════════════════════
def urgency_badge(level: str, text: str = "") -> QLabel:
    """带颜色的紧急度标签"""
    fg, bg = URGENCY_COLORS.get(level, (Color.TXT_S, Color.BG))
    display = text or level
    lbl = QLabel(display)
    lbl.setStyleSheet(
        f"font-size:11px;font-weight:bold;color:{fg};"
        f"background:{bg};border-radius:4px;padding:2px 8px;"
    )
    lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    return lbl


# ═══════════════════════════════════════════════════════════
#  对话框工具
# ═══════════════════════════════════════════════════════════
def json_editor_dialog(title: str, initial: str = "{}",
                       parent=None) -> tuple:
    """
    JSON 编辑器弹窗。
    返回 (accepted: bool, text: str)
    """
    dlg = QDialog(parent)
    dlg.setWindowTitle(title)
    dlg.resize(520, 440)
    layout = QVBoxLayout(dlg)
    layout.setContentsMargins(16, 16, 16, 16)

    editor = QTextEdit()
    editor.setPlainText(initial)
    editor.setStyleSheet("font-family:Consolas,'JetBrains Mono',monospace;font-size:12px;")
    layout.addWidget(editor)

    btn_row = QHBoxLayout()
    cancel_btn = QPushButton("取消")
    cancel_btn.setObjectName("ghostBtn")
    cancel_btn.clicked.connect(dlg.reject)
    btn_row.addWidget(cancel_btn)

    save_btn = QPushButton("保存")
    save_btn.setObjectName("primaryBtn")
    save_btn.clicked.connect(dlg.accept)
    btn_row.addWidget(save_btn)
    layout.addLayout(btn_row)

    ok = dlg.exec() == QDialog.DialogCode.Accepted
    return ok, editor.toPlainText() if ok else ""


def confirm_delete(message: str, parent=None) -> bool:
    """确认删除对话框"""
    reply = QMessageBox.question(
        parent or None, "确认删除", message,
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
    )
    return reply == QMessageBox.StandardButton.Yes


# ═══════════════════════════════════════════════════════════
#  自定义弹窗
# ═══════════════════════════════════════════════════════════
def confirm_dialog(title: str, message: str, parent=None,
                   ok_text: str = "确定", cancel_text: str = "取消") -> bool:
    """
    精致确认弹窗 — 文字居中，自定义样式
    返回 True=确定 / False=取消
    """
    dlg = QDialog(parent)
    dlg.setWindowTitle(title)
    dlg.setFixedSize(380, 200)
    dlg.setModal(True)
    dlg.setStyleSheet(
        f"QDialog{{background:{Color.CARD};border-radius:12px;}}"
    )

    layout = QVBoxLayout(dlg)
    layout.setContentsMargins(28, 24, 28, 20)
    layout.setSpacing(10)

    # 装饰图标
    icon_lbl = QLabel("⚡")
    icon_lbl.setStyleSheet(
        f"font-size:28px;color:{Color.GOLD};background:transparent;"
    )
    icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(icon_lbl)

    # 标题
    title_lbl = QLabel(title)
    title_lbl.setStyleSheet(
        f"font-size:16px;font-weight:bold;color:{Color.TXT};"
        f"background:transparent;"
    )
    title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(title_lbl)

    # 消息
    msg_lbl = QLabel(message)
    msg_lbl.setWordWrap(True)
    msg_lbl.setStyleSheet(
        f"font-size:12px;color:{Color.TXT_S};"
        f"background:transparent;line-height:1.6;"
    )
    msg_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(msg_lbl)

    layout.addStretch()

    # 按钮行
    btn_row = QHBoxLayout()
    btn_row.setSpacing(10)
    btn_row.addStretch()

    cancel_btn = QPushButton(cancel_text)
    cancel_btn.setObjectName("ghostBtn")
    cancel_btn.setFixedWidth(90)
    cancel_btn.clicked.connect(dlg.reject)
    btn_row.addWidget(cancel_btn)

    ok_btn = QPushButton(ok_text)
    ok_btn.setObjectName("primaryBtn")
    ok_btn.setFixedWidth(90)
    ok_btn.clicked.connect(dlg.accept)
    btn_row.addWidget(ok_btn)

    btn_row.addStretch()
    layout.addLayout(btn_row)

    return dlg.exec() == QDialog.DialogCode.Accepted


def info_dialog(title: str, message: str, parent=None) -> None:
    """精致提示弹窗 — 只有一个确定按钮"""
    dlg = QDialog(parent)
    dlg.setWindowTitle(title)
    dlg.setFixedSize(340, 170)
    dlg.setModal(True)
    dlg.setStyleSheet(
        f"QDialog{{background:{Color.CARD};border-radius:12px;}}"
    )

    layout = QVBoxLayout(dlg)
    layout.setContentsMargins(28, 20, 28, 18)
    layout.setSpacing(8)

    icon_lbl = QLabel("💡")
    icon_lbl.setStyleSheet(
        f"font-size:26px;color:{Color.PRI};background:transparent;"
    )
    icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(icon_lbl)

    title_lbl = QLabel(title)
    title_lbl.setStyleSheet(
        f"font-size:15px;font-weight:bold;color:{Color.TXT};"
        f"background:transparent;"
    )
    title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(title_lbl)

    msg_lbl = QLabel(message)
    msg_lbl.setWordWrap(True)
    msg_lbl.setStyleSheet(
        f"font-size:12px;color:{Color.TXT_S};"
        f"background:transparent;"
    )
    msg_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(msg_lbl)

    layout.addStretch()

    ok_btn = QPushButton("知道了")
    ok_btn.setObjectName("primaryBtn")
    ok_btn.setFixedWidth(120)
    ok_btn.clicked.connect(dlg.accept)
    layout.addWidget(ok_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    dlg.exec()
