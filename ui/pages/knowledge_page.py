"""
医疗知识库页面 v1.1
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
布局：单列白卡（带框），搜索行 + 结果列表（带底纹/框框）
每个疾病/药品条目用独立框框区分，底色与页面接近但微差
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QLineEdit, QScrollArea
)
from PyQt6.QtCore import Qt
from core.database import save_search_log
from core.data_service import data_service
from ui.widgets import PageHeader, btn, SectionTitle
from ui.styles import Color


class KnowledgePage(QWidget):
    def __init__(self):
        super().__init__()
        self.search_type = "disease"
        self.diseases = data_service.diseases
        self.medicines = data_service.medicines
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(PageHeader(
            "📚", "医疗知识库", "查询疾病百科、药品信息"
        ))

        card = QFrame()
        card.setObjectName("card")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(24, 20, 24, 20)
        cl.setSpacing(12)

        cl.addWidget(SectionTitle("搜索"))

        # 搜索行
        row = QHBoxLayout()
        row.setSpacing(8)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索疾病或药品名称…")
        self.search_input.setFixedHeight(36)
        self.search_input.textChanged.connect(self._search)
        row.addWidget(self.search_input, 1)

        self.d_btn = btn("疾病", "search_tab")
        self.d_btn.setCheckable(True)
        self.d_btn.setChecked(True)
        self.d_btn.clicked.connect(lambda: self._set_type("disease"))
        row.addWidget(self.d_btn)

        self.m_btn = btn("药品", "search_tab")
        self.m_btn.setCheckable(True)
        self.m_btn.clicked.connect(lambda: self._set_type("medicine"))
        row.addWidget(self.m_btn)
        cl.addLayout(row)

        # 结果列表
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea{border:none;background:transparent;}")
        self.r_wrap = QWidget()
        self.r_wrap.setStyleSheet("background:transparent;")
        self.r_layout = QVBoxLayout(self.r_wrap)
        self.r_layout.setSpacing(8)
        self.r_layout.setContentsMargins(0, 0, 0, 0)
        scroll.setWidget(self.r_wrap)
        cl.addWidget(scroll, 1)

        layout.addWidget(card, 1)

    def _set_type(self, t):
        self.search_type = t
        self.d_btn.setChecked(t == "disease")
        self.m_btn.setChecked(t == "medicine")
        self._search()

    def _clear(self):
        for i in reversed(range(self.r_layout.count())):
            w = self.r_layout.itemAt(i).widget()
            if w:
                w.deleteLater()

    def _search(self, *_):
        q = self.search_input.text().strip().lower()
        self._clear()
        if not q:
            self._show(self.diseases)
            return
        if self.search_type == "disease":
            res = [
                d
                for d in self.diseases
                if q in " ".join(
                    [
                        d.get("name", ""),
                        *d.get("alias", []),
                        *d.get("symptoms", []),
                        d.get("description", ""),
                    ]
                ).lower()
            ]
            self._show(res, is_medicine=False)
            save_search_log(q, "disease", len(res))
        else:
            res = [
                m
                for m in self.medicines
                if q in " ".join(
                    [
                        m.get("name", ""),
                        *m.get("alias", []),
                        m.get("category", ""),
                    ]
                ).lower()
            ]
            self._show(res, is_medicine=True)
            save_search_log(q, "medicine", len(res))
        if self.r_layout.count() == 0:
            self._empty()

    def _show(self, items, is_medicine=False):
        for item in items:
            # 使用 Tinted 卡片 —— 底色与页面相近但微差，带框框
            card = QFrame()
            card.setObjectName("cardTinted")
            c = QVBoxLayout(card)
            c.setContentsMargins(16, 12, 16, 12)
            c.setSpacing(6)

            name_color = Color.PRI if not is_medicine else Color.CORAL
            t = QLabel(item.get("name", ""))
            t.setStyleSheet(
                f"font-size:15px;font-weight:bold;color:{name_color};"
                f"background:transparent;"
            )
            c.addWidget(t)

            if is_medicine:
                text = (
                    f"📖 {item.get('description', '')}\n"
                    f"🏷 {item.get('category', '')}\n"
                    f"💊 {item.get('usage', '')}"
                )
                for field, prefix in [
                    ("side_effects", "⚠ 副作用"),
                    ("contraindications", "🚫 禁忌"),
                ]:
                    v = item.get(field)
                    if v:
                        items_str = (
                            "、".join(v) if isinstance(v, list) else str(v)
                        )
                        text += f"\n{prefix}：{items_str}"
                if item.get("note"):
                    text += f"\n📌 注意：{item['note']}"
            else:
                treatment = item.get("treatment", [])
                tt = (
                    "\n".join(f"　· {t}" for t in treatment)
                    if isinstance(treatment, list)
                    else str(treatment)
                )
                diag = item.get("diagnosis", [])
                dt = (
                    "、".join(diag) if isinstance(diag, list) else str(diag)
                )
                text = (
                    f"📖 {item.get('description', '')}\n"
                    f"🏥 {item.get('department', '')}\n"
                    f"💊 {'、'.join(item.get('symptoms', []))}"
                )
                if item.get("cause"):
                    text += f"\n🦠 {item['cause']}"
                if dt:
                    text += f"\n🔬 诊断：{dt}"
                text += f"\n🩺 治疗：\n{tt}"
                prev = item.get("prevention", [])
                pv = (
                    "、".join(prev)
                    if isinstance(prev, list)
                    else str(prev)
                )
                if pv:
                    text += f"\n🛡 预防：{pv}"

            info = QLabel(text)
            info.setWordWrap(True)
            info.setStyleSheet(
                f"font-size:12px;color:{Color.TXT_S};"
                f"padding:8px;background:{Color.CARD};border-radius:6px;"
                f"border:1px solid {Color.BDR_SFT};"
            )
            c.addWidget(info)
            self.r_layout.addWidget(card)

    def _empty(self):
        c = QFrame()
        c.setStyleSheet("background:transparent;")
        cl = QVBoxLayout(c)
        l = QLabel("⚠ 未找到相关结果")
        l.setStyleSheet(
            f"font-size:12px;color:{Color.CORAL};"
        )
        l.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cl.addWidget(l)
        self.r_layout.addWidget(c)

    def on_activate(self):
        self.search_input.clear()
        self._clear()
        self._show(self.diseases)
