"""
主窗口 v1 — 「医境」设计
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
签名元素：顶部脉冲条（琥珀金↔墨绿渐变动画）
侧边栏：午夜蓝→墨绿渐变 + 琥珀左边框指示器
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFrame, QStackedWidget
)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtProperty
from ui.styles import STYLESHEET, Color
from ui.pages.home_page import HomePage
from ui.pages.triage_page import TriagePage
from ui.pages.symptom_page import SymptomPage
from ui.pages.knowledge_page import KnowledgePage
from ui.pages.assessment_page import AssessmentPage
from ui.pages.history_page import HistoryPage
from ui.pages.admin_login import AdminLoginDialog
from ui.pages.admin_panel import AdminPanel


# ── 脉冲条（签名元素）─────────────────────────────────────
class PulseBar(QFrame):
    """顶部渐变动画脉冲条——模拟监护仪的柔和节律"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("pulseBar")
        self.setFixedHeight(2)
        self._opacity = 76  # int 0–255, 初始对应 0.3
        self._anim = QPropertyAnimation(self, b"pulseOpacity")
        self._anim.setDuration(2000)
        self._anim.setLoopCount(-1)
        self._anim.setStartValue(76)    # 0.3 * 255
        self._anim.setKeyValueAt(0.5, 255)  # 1.0 * 255
        self._anim.setEndValue(76)
        self._anim.setEasingCurve(QEasingCurve.Type.SineCurve)
        self._anim.start()

    def get_pulse_opacity(self):
        return self._opacity

    def set_pulse_opacity(self, val):
        """val: 0–255 整数透明度"""
        self._opacity = int(val)
        a = self._opacity
        self.setStyleSheet(
            f"#pulseBar{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 rgba(13,115,119,{a}),"
            f"stop:0.3 rgba(212,162,78,{a}),"
            f"stop:0.7 rgba(212,162,78,{a}),"
            f"stop:1 rgba(13,115,119,{a}));}}"
        )

    pulseOpacity = pyqtProperty(int, get_pulse_opacity, set_pulse_opacity)


# ── 主窗口 ─────────────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI 医疗辅助系统")
        self.resize(1200, 780)
        self.setMinimumSize(1000, 680)
        self.setStyleSheet(STYLESHEET)

        self._current_page = "home"
        self.nav_buttons = {}
        self.admin_authenticated = False
        self._build_ui()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        main_layout.addWidget(self._build_sidebar())

        # 内容区
        content_wrap = QWidget()
        content_wrap.setStyleSheet(f"background:{Color.BG};")
        content_layout = QVBoxLayout(content_wrap)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # 签名元素：脉冲条
        content_layout.addWidget(PulseBar())

        # 内容填充区
        inner = QWidget()
        inner.setStyleSheet(f"background:{Color.BG};")
        inner_layout = QVBoxLayout(inner)
        inner_layout.setContentsMargins(16, 14, 16, 14)

        self.stack = QStackedWidget()
        self._init_pages()
        inner_layout.addWidget(self.stack)
        content_layout.addWidget(inner, 1)
        main_layout.addWidget(content_wrap, 1)

    def _build_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(200)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ── 品牌区 ──
        brand = QFrame()
        brand.setStyleSheet("background:transparent;")
        bl = QVBoxLayout(brand)
        bl.setContentsMargins(0, 24, 0, 14)
        bl.setSpacing(4)

        # 装饰性图标（用字符组合）
        icon_lbl = QLabel("✦")
        icon_lbl.setStyleSheet(
            f"font-size:22px;color:{Color.GOLD};background:transparent;"
            f"letter-spacing:4px;"
        )
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bl.addWidget(icon_lbl)

        title = QLabel("AI 医疗辅助系统")
        title.setObjectName("brandLabel")
        bl.addWidget(title)

        # 副标题已移除（原：雏雁计划 · 北邮）

        divider = QFrame()
        divider.setObjectName("brandDivider")
        divider.setFixedHeight(1)
        bl.addSpacing(6)
        bl.addWidget(divider)

        layout.addWidget(brand)
        layout.addSpacing(8)

        # ── 导航 ──
        nav_items = [
            ("home",     "首页"),
            ("triage",   "智能导诊"),
            ("symptom",  "症状分析"),
            ("knowledge","知识库"),
            ("assessment","健康自测"),
            ("history",  "使用记录"),
        ]

        for key, text in nav_items:
            row = QWidget()
            row.setStyleSheet("background:transparent;")
            rl = QHBoxLayout(row)
            rl.setContentsMargins(0, 0, 0, 0)
            rl.setSpacing(0)

            btn = QPushButton(text)
            btn.setObjectName("navBtn")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, k=key: self._switch_page(k))
            btn.setFixedHeight(40)
            rl.addWidget(btn, 1)

            self.nav_buttons[key] = btn
            layout.addWidget(row)

        layout.addStretch()

        # ── 管理后台 ──
        admin_wrap = QFrame()
        admin_wrap.setObjectName("adminWrap")
        awl = QVBoxLayout(admin_wrap)
        awl.setContentsMargins(0, 0, 0, 0)

        self.admin_btn = QPushButton("⚙ 管理后台")
        self.admin_btn.setObjectName("adminBtn")
        self.admin_btn.setCheckable(True)
        self.admin_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.admin_btn.clicked.connect(self._toggle_admin)
        awl.addWidget(self.admin_btn)
        layout.addWidget(admin_wrap)

        # ── 版本 ──
        ver = QLabel("v1.0")
        ver.setObjectName("versionLabel")
        ver.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addSpacing(4)
        layout.addWidget(ver)

        return sidebar

    def _init_pages(self):
        pages = [
            ("home", HomePage()),
            ("triage", TriagePage()),
            ("symptom", SymptomPage()),
            ("knowledge", KnowledgePage()),
            ("assessment", AssessmentPage()),
            ("history", HistoryPage()),
            ("admin", AdminPanel()),
        ]
        self.pages = {k: v for k, v in pages}
        self.pages["home"].set_navigate_callback(self._navigate_from_home)
        for _, page in pages:
            self.stack.addWidget(page)
        self._switch_page("home")

    def _navigate_from_home(self, page_key):
        if page_key == "admin":
            self._admin_login()
        else:
            self._switch_page(page_key)

    def _switch_page(self, page_key):
        if page_key not in self.pages:
            return
        if page_key == "admin" and not self.admin_authenticated:
            self._admin_login()
            return
        for key, btn in self.nav_buttons.items():
            btn.setChecked(key == page_key)
        self.admin_btn.setChecked(page_key == "admin")
        self.stack.setCurrentWidget(self.pages[page_key])
        self._current_page = page_key
        page = self.pages[page_key]
        if hasattr(page, 'on_activate'):
            page.on_activate()

    def _toggle_admin(self):
        if self.admin_authenticated:
            self._switch_page("home" if self._current_page == "admin" else "admin")
        else:
            self._admin_login()

    def _admin_login(self):
        dlg = AdminLoginDialog(self, on_success=self._enter_admin)
        dlg.exec()

    def _enter_admin(self):
        self.admin_authenticated = True
        self._switch_page("admin")
