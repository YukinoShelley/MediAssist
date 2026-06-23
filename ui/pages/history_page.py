"""
使用记录页面 v1.1
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
布局：统计卡（带框填色） + 标签切换 + 记录列表（带框框）
记录从上往下排列（最新在最上）
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFrame, QScrollArea
)
from PyQt6.QtCore import Qt
from core.database import (
    get_stats, get_consultations, get_symptom_analyses,
    get_assessment_results, get_search_logs
)
from ui.widgets import PageHeader, btn, label, SectionTitle
from ui.styles import Color
import json


class HistoryPage(QWidget):
    def __init__(self):
        super().__init__()
        self.current_tab = "consultations"
        self.data = {
            "consultations": [],
            "symptom": [],
            "assessment": [],
            "search": [],
        }
        self.tab_btns = {}
        self._build_ui()
        self.stats_row = None

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(PageHeader(
            "📊", "使用记录", "查看系统使用历史与统计数据"
        ))

        card = QFrame()
        card.setObjectName("card")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(24, 20, 24, 20)
        cl.setSpacing(12)

        # 统计行（激活时动态加载，带框框填色）
        self.stats_row = QWidget()
        self.stats_row.setStyleSheet("background:transparent;")
        self.stats_layout = QHBoxLayout(self.stats_row)
        self.stats_layout.setSpacing(10)
        cl.addWidget(self.stats_row)

        # 标签
        tabs = QWidget()
        tabs.setStyleSheet("background:transparent;")
        tl = QHBoxLayout(tabs)
        tl.setContentsMargins(0, 0, 0, 0)
        tl.setSpacing(4)
        for key, lbl in [
            ("consultations", "导诊"),
            ("symptom", "分析"),
            ("assessment", "自测"),
            ("search", "搜索"),
        ]:
            b = QPushButton(lbl)
            b.setObjectName("tabBtn")
            b.setCheckable(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda checked, k=key: self._switch(k))
            tl.addWidget(b)
            self.tab_btns[key] = b
        tl.addStretch()
        cl.addWidget(tabs)

        # 记录列表（带框框）
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea{border:none;background:transparent;}")
        self.list_w = QWidget()
        self.list_w.setStyleSheet("background:transparent;")
        self.list_layout = QVBoxLayout(self.list_w)
        self.list_layout.setSpacing(6)
        self.list_layout.setContentsMargins(0, 0, 0, 0)
        scroll.setWidget(self.list_w)
        cl.addWidget(scroll, 1)

        layout.addWidget(card, 1)

    def on_activate(self):
        self._load_stats()
        self._load_data()
        self._switch(self.current_tab)

    def _load_stats(self):
        for i in reversed(range(self.stats_layout.count())):
            item = self.stats_layout.itemAt(i)
            if item and item.widget():
                item.widget().deleteLater()

        s = get_stats()
        # 统计卡片（带框框 + 彩色填充）
        stat_configs = [
            ("🧭", "导诊", str(s["consultations"]), Color.PRI, Color.PRI_L),
            ("🔍", "分析", str(s["symptom_analyses"]), Color.SAGE, Color.SAGE_L),
            ("📝", "自测", str(s["assessment_results"]), Color.GOLD, Color.GOLD_L),
            ("📚", "搜索", str(s["search_logs"]), Color.CORAL, Color.CORAL_L),
        ]
        for icon, lbl, count, accent, fill in stat_configs:
            stat_card = QLabel()
            stat_card.setTextFormat(Qt.TextFormat.RichText)
            stat_card.setAlignment(Qt.AlignmentFlag.AlignCenter)
            stat_card.setMinimumHeight(80)
            stat_card.setStyleSheet(
                f"QLabel{{background:{fill};border-radius:10px;"
                f"border:1px solid {accent};padding:10px 12px;}}"
            )
            stat_card.setText(
                f'<div style="font-size:16px;">{icon}</div>'
                f'<div style="font-size:22px;font-weight:bold;color:{accent};'
                f'margin-top:2px;">{count}</div>'
                f'<div style="font-size:10px;color:{Color.TXT_S};'
                f'margin-top:1px;">{lbl}</div>'
            )
            self.stats_layout.addWidget(stat_card)

    def _load_data(self):
        self.data["consultations"] = get_consultations(50)
        for r in self.data["consultations"]:
            for f in ["symptoms_found", "recommendations", "severity_info"]:
                if isinstance(r.get(f), str):
                    try:
                        r[f] = json.loads(r[f])
                    except Exception:
                        pass

        self.data["symptom"] = get_symptom_analyses(50)
        for r in self.data["symptom"]:
            for f in ["symptoms", "possible_diseases"]:
                if isinstance(r.get(f), str):
                    try:
                        r[f] = json.loads(r[f])
                    except Exception:
                        pass

        self.data["assessment"] = get_assessment_results(50)
        for r in self.data["assessment"]:
            if isinstance(r.get("answers"), str):
                try:
                    r["answers"] = json.loads(r["answers"])
                except Exception:
                    pass

        self.data["search"] = get_search_logs(50)

    def _switch(self, key):
        self.current_tab = key
        for k, b in self.tab_btns.items():
            b.setChecked(k == key)

        for i in reversed(range(self.list_layout.count())):
            w = self.list_layout.itemAt(i).widget()
            if w:
                w.deleteLater()

        records = self.data.get(key, [])
        if not records:
            empty_card = QFrame()
            empty_card.setStyleSheet("background:transparent;")
            el = QVBoxLayout(empty_card)
            el.setAlignment(Qt.AlignmentFlag.AlignCenter)
            l = QLabel("📭 暂无记录")
            l.setStyleSheet(
                f"font-size:13px;color:{Color.CORAL};background:transparent;"
            )
            l.setAlignment(Qt.AlignmentFlag.AlignCenter)
            el.addWidget(l)
            self.list_layout.addWidget(empty_card)
            return

        # 从上往下排列（最早在上，最新在下）
        for r in records:
            item_card = QFrame()
            item_card.setObjectName("cardTinted")  # 带框框 + 微差底色
            vl = QVBoxLayout(item_card)
            vl.setContentsMargins(16, 10, 16, 10)
            vl.setSpacing(4)

            if key == "consultations":
                text = (
                    f"🧭 {str(r.get('symptoms_text', ''))[:50]}\n"
                    f"识别：{'、'.join(r.get('symptoms_found', []) or []) or '无'}　|　"
                    f"推荐：{r.get('recommendations', [{}])[0].get('department', '无') if r.get('recommendations') else '无'}"
                )
            elif key == "symptom":
                ds = [
                    d.get("name", "")
                    for d in (r.get("possible_diseases", []) or [])[:3]
                ]
                text = (
                    f"🔍 {'、'.join(r.get('symptoms', []) or [])}\n"
                    f"关联：{'、'.join(ds) if ds else '无'}"
                )
            elif key == "assessment":
                text = (
                    f"📝 {r.get('assessment_title', '')}　"
                    f"{r.get('total_score', 0)}/{r.get('max_score', 0)}　"
                    f"{r.get('level', '')}"
                )
            else:
                ic = "🏥" if r.get("search_type") == "disease" else "💊"
                text = (
                    f"{ic} {r.get('query', '')}　"
                    f"({r.get('result_count', 0)} 条结果)"
                )

            lbl = QLabel(text)
            lbl.setWordWrap(True)
            lbl.setStyleSheet(
                f"font-size:12px;color:{Color.TXT};background:transparent;"
            )
            vl.addWidget(lbl)

            time_lbl = QLabel(f"🕐 {r.get('created_at', '')}")
            time_lbl.setStyleSheet(
                f"font-size:10px;color:{Color.TXT_L};background:transparent;"
            )
            vl.addWidget(time_lbl)

            self.list_layout.insertWidget(0, item_card)  # 始终插到顶部，最早的最终在最上

        self.list_layout.addStretch()
