"""
首页 v1 — 仪表盘导航
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
布局：功能卡片网格 + 快捷入口 + 免责声明
整个大卡片就是一个按钮，内部单一 Label 富文本排版
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QGridLayout, QPushButton
from PyQt6.QtCore import Qt
from ui.widgets import PageHeader, NavCard, btn, label, divider
from ui.styles import Color


class HomePage(QWidget):
    def __init__(self):
        super().__init__()
        self.navigate = None
        self._build_ui()

    def set_navigate_callback(self, callback):
        self.navigate = callback

    def _goto(self, key):
        if self.navigate:
            self.navigate(key)

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        # 页头
        layout.addWidget(PageHeader(
            "◈", "AI 医疗辅助系统",
            "智能导诊 · 症状分析 · 医疗知识库 · 健康自测"
        ))

        # ── 欢迎语（带框框） ──
        welcome = QFrame()
        welcome.setObjectName("cardWarm")
        wl = QHBoxLayout(welcome)
        wl.setContentsMargins(18, 12, 18, 12)

        greet = QLabel("您好，欢迎使用 AI 医疗辅助系统")
        greet.setStyleSheet(
            f"font-size:15px;font-weight:bold;color:{Color.TXT};"
            f"background:transparent;"
        )
        wl.addWidget(greet)

        tip = QLabel("本系统提供健康参考，不能替代专业医疗诊断")
        tip.setStyleSheet(
            f"font-size:11px;color:{Color.TXT_S};background:transparent;"
        )
        wl.addWidget(tip)
        wl.addStretch()

        emoji = QLabel("🫀")
        emoji.setStyleSheet("font-size:24px;background:transparent;")
        wl.addWidget(emoji)
        layout.addWidget(welcome)

        # ── 功能卡片网格（整个卡片就是一个按钮） ──
        grid = QWidget()
        grid.setStyleSheet("background:transparent;")
        gl = QGridLayout(grid)
        gl.setSpacing(12)

        features = [
            ("🧭", "智能导诊", "描述症状，AI 智能推荐就诊科室", Color.PRI, "triage"),
            ("🔍", "症状分析", "多症状综合分析，关联疾病推理", Color.SAGE, "symptom"),
            ("📚", "医疗知识库", "疾病百科 · 药品信息，一键查询", Color.GOLD, "knowledge"),
            ("📝", "健康自测", "感冒 · 睡眠 · 压力，专业评估", Color.CORAL, "assessment"),
        ]

        for (icon, title, desc, accent, key), (row, col) in zip(
            features, [(0, 0), (0, 1), (1, 0), (1, 1)]
        ):
            card = NavCard(icon, title, desc, accent)
            card.clicked.connect(lambda checked, k=key: self._goto(k))
            gl.addWidget(card, row, col)

        layout.addWidget(grid)

        # ── 快捷入口（也是按钮） ──
        quick_row = QHBoxLayout()
        quick_row.setSpacing(10)

        for icon, text, accent, key in [
            ("📊", "使用记录", Color.PRI, "history"),
            ("⚙", "管理后台", Color.GOLD, "admin"),
        ]:
            card = QPushButton(f" {icon}  {text}  →")
            card.setCursor(Qt.CursorShape.PointingHandCursor)
            card.setFixedHeight(48)
            card.setStyleSheet(
                f"QPushButton{{background:{Color.CARD};border-radius:10px;"
                f"border:1px solid {Color.BORDER};text-align:left;"
                f"padding:0 16px;font-size:13px;font-weight:600;color:{Color.TXT};}}"
                f"QPushButton:hover{{background:{Color.C_HVR};"
                f"border:1px solid {accent};}}"
                f"QPushButton:pressed{{background:{Color.BG};}}"
            )
            card.clicked.connect(lambda checked, k=key: self._goto(k))
            quick_row.addWidget(card)

        layout.addLayout(quick_row)

        # ── 免责声明 ──
        notice = QFrame()
        notice.setObjectName("card")
        nl = QVBoxLayout(notice)
        nl.setContentsMargins(16, 10, 16, 10)
        nl.addWidget(
            label("⚠ 本系统仅供健康参考，不能替代专业医疗诊断。紧急情况请拨打 120。",
                  11, "normal", Color.TXT_S, "center")
        )
        layout.addWidget(notice)

        layout.addStretch()

    def on_activate(self):
        pass
