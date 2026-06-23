"""
管理员登录弹窗 v1.2
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
简洁：文字合并为单一富文本，按钮加大字，无多余小框
"""

from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QFrame, QPushButton
from PyQt6.QtCore import Qt
from core.database import verify_admin
from ui.styles import Color


class AdminLoginDialog(QDialog):
    def __init__(self, parent=None, on_success=None):
        super().__init__(parent)
        self.on_success = on_success
        self.setWindowTitle("管理员登录")
        self.setFixedSize(400, 310)
        self.setModal(True)
        self.setStyleSheet(f"QDialog{{background:{Color.BG};}}")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)

        # 单个卡片，内部精简widget
        card = QFrame()
        card.setObjectName("card")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(28, 24, 28, 24)
        cl.setSpacing(12)

        # ── 合并 icon + title + subtitle 为单一富文本 ──
        header = QLabel()
        header.setTextFormat(Qt.TextFormat.RichText)
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet("background:transparent;border:none;")
        header.setText(
            f'<div style="font-size:36px;margin-bottom:4px;">⚙</div>'
            f'<div style="font-size:20px;font-weight:bold;color:{Color.TXT};'
            f'letter-spacing:1px;">管理员登录</div>'
            f'<div style="font-size:11px;color:{Color.TXT_S};'
            f'margin-top:4px;">请输入管理员密码以访问后台管理</div>'
        )
        cl.addWidget(header)

        cl.addSpacing(4)

        # ── 密码输入 ──
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("请输入密码")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setFixedHeight(42)
        self.password_input.returnPressed.connect(self._do_login)
        cl.addWidget(self.password_input)

        # ── 错误提示 ──
        self.error_label = QLabel("")
        self.error_label.setStyleSheet(
            f"font-size:11px;color:{Color.CORAL};background:transparent;"
        )
        self.error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cl.addWidget(self.error_label)

        # ── 登录按钮（加大字号，避免字体看不到） ──
        login_btn = QPushButton("登  录")
        login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        login_btn.setFixedHeight(44)
        login_btn.setStyleSheet(
            f"QPushButton{{background:{Color.PRI_L};color:#085054;"
            f"border:2px solid {Color.PRI};border-radius:8px;"
            f"font-size:16px;font-weight:bold;letter-spacing:3px;}}"
            f"QPushButton:hover{{background:#D0EBEB;}}"
            f"QPushButton:pressed{{background:#B8DEDE;}}"
        )
        login_btn.clicked.connect(self._do_login)
        cl.addWidget(login_btn)

        layout.addWidget(card)

    def _do_login(self):
        if verify_admin(self.password_input.text()):
            self.accept()
            if self.on_success:
                self.on_success()
        else:
            self.error_label.setText("❌ 密码错误，请重试")
            self.password_input.clear()
            self.password_input.setFocus()
