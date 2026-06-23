"""
健康自测页面 v1.2
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
修复：
  1. 按钮字看不到 → 加大字号+更明显配色
  2. addLayout 累积 → 改用 widget 容器包装
  3. 未提交返回 → 确认弹窗
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QRadioButton, QScrollArea, QButtonGroup, QProgressBar,
)
from PyQt6.QtCore import Qt
from engine.assessor import HealthAssessor
from core.database import save_assessment_result
from ui.widgets import (
    PageHeader, btn, label, SectionTitle, confirm_dialog, info_dialog,
)
from ui.styles import Color, URGENCY_COLORS

ASSESSMENT_ICONS = {
    "cold_flu": "🌡",
    "sleep_quality": "🌙",
    "stress_assessment": "🧠",
}


class AssessmentPage(QWidget):
    def __init__(self):
        super().__init__()
        self.assessor = HealthAssessor()
        self.current_id = None
        self.has_submitted = False
        self.button_groups = []
        self._build_ui()
        self._show_list()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(PageHeader(
            "📝", "健康自测", "选择一项健康问卷进行评估"
        ))

        self.card = QFrame()
        self.card.setObjectName("card")
        self.cl = QVBoxLayout(self.card)
        self.cl.setContentsMargins(24, 20, 24, 20)
        self.cl.setSpacing(12)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea{border:none;background:transparent;}")
        self.content = QWidget()
        self.content.setStyleSheet("background:transparent;")
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setSpacing(10)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        scroll.setWidget(self.content)
        self.cl.addWidget(scroll, 1)

        layout.addWidget(self.card, 1)

    def _clear(self):
        """清除内容区所有 widget 和 layout"""
        for i in reversed(range(self.content_layout.count())):
            item = self.content_layout.itemAt(i)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                # 清除 layout 里的 widget 再删 layout
                self._clear_layout(item.layout())
        # 清空所有 item
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                self._clear_layout(item.layout())

    def _clear_layout(self, layout):
        """递归清除 layout 的子项"""
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                self._clear_layout(item.layout())

    # ── 状态 1: 问卷列表 ──────────────────────────
    def _show_list(self):
        self.current_id = None
        self.has_submitted = False
        self.button_groups = []
        self._clear()

        assessments = self.assessor.get_assessment_list()
        for a in assessments:
            icon = ASSESSMENT_ICONS.get(a["id"], "📋")
            card = QFrame()
            card.setObjectName("card")
            card.setFixedHeight(130)

            c = QVBoxLayout(card)
            c.setAlignment(Qt.AlignmentFlag.AlignCenter)
            c.setSpacing(4)

            icon_lbl = QLabel(icon)
            icon_lbl.setStyleSheet("font-size:30px;background:transparent;")
            icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            c.addWidget(icon_lbl)

            c.addWidget(
                label(a["title"], 16, "bold", Color.TXT, "center")
            )
            c.addWidget(
                label(a["description"], 11, "normal", Color.TXT_S, "center")
            )

            start_btn = btn("开始评估", "primary")
            start_btn.setFixedWidth(160)
            start_btn.setFixedHeight(40)
            start_btn.setStyleSheet(
                f"QPushButton{{background:{Color.PRI_L};color:#085054;"
                f"border:2px solid {Color.PRI};border-radius:8px;"
                f"font-size:15px;font-weight:bold;letter-spacing:1px;}}"
                f"QPushButton:hover{{background:#D0EBEB;}}"
                f"QPushButton:pressed{{background:#B8DEDE;}}"
            )
            start_btn.clicked.connect(
                lambda checked, aid=a["id"]: self._start(aid)
            )
            c.addWidget(start_btn, alignment=Qt.AlignmentFlag.AlignCenter)

            self.content_layout.addWidget(card)

    # ── 状态 2: 答题 ────────────────────────────
    def _start(self, aid):
        assessment = self.assessor.get_assessment(aid)
        if not assessment:
            return
        self.current_id = aid
        self.has_submitted = False
        self.button_groups = []
        self._clear()

        # 返回按钮（widget 包装，确保能被 _clear 清除）
        back_btn = btn("← 返回", "ghost", clicked=self._confirm_back)
        back_widget = QWidget()
        back_widget.setStyleSheet("background:transparent;")
        bw_layout = QHBoxLayout(back_widget)
        bw_layout.setContentsMargins(0, 0, 0, 0)
        bw_layout.addWidget(back_btn)
        self.content_layout.addWidget(back_widget)

        self.content_layout.addWidget(
            SectionTitle(assessment["title"])
        )

        for i, q in enumerate(assessment["questions"]):
            qc = QFrame()
            qc.setObjectName("card")
            ql = QVBoxLayout(qc)
            ql.setContentsMargins(16, 12, 16, 12)
            ql.setSpacing(6)

            qlabel = QLabel(f"Q{i + 1}. {q['text']}")
            qlabel.setStyleSheet(
                f"font-size:13px;font-weight:bold;color:{Color.TXT};"
            )
            qlabel.setWordWrap(True)
            ql.addWidget(qlabel)

            g = QButtonGroup(self)
            for opt in q["options"]:
                rb = QRadioButton(opt["text"])
                rb.setStyleSheet(
                    f"font-size:12px;padding:4px 0;color:{Color.TXT};"
                )
                g.addButton(rb)
                ql.addWidget(rb)
            self.button_groups.append(g)
            self.content_layout.addWidget(qc)

        # 提交按钮（widget 包装）
        submit_btn = btn("提交评估", "primary", fixed_height=44)
        submit_btn.setStyleSheet(
            f"QPushButton{{background:{Color.PRI_L};color:#085054;"
            f"border:2px solid {Color.PRI};border-radius:8px;"
            f"font-size:15px;font-weight:bold;letter-spacing:1px;"
            f"padding:8px 36px;}}"
            f"QPushButton:hover{{background:#D0EBEB;}}"
            f"QPushButton:pressed{{background:#B8DEDE;}}"
        )
        submit_btn.clicked.connect(self._submit)
        submit_widget = QWidget()
        submit_widget.setStyleSheet("background:transparent;")
        sw_layout = QHBoxLayout(submit_widget)
        sw_layout.setContentsMargins(0, 0, 0, 0)
        sw_layout.addStretch()
        sw_layout.addWidget(submit_btn)
        sw_layout.addStretch()
        self.content_layout.addWidget(submit_widget)

    def _confirm_back(self):
        """返回时检查是否已提交，未提交则确认"""
        if not self.has_submitted:
            ok = confirm_dialog(
                "确认返回",
                "当前评估尚未提交，返回后数据将不会保存。\n确定要退出吗？",
                self,
                ok_text="退出",
                cancel_text="继续答题",
            )
            if not ok:
                return
        self._show_list()

    def _submit(self):
        if not self.current_id:
            return
        answers = []
        for g in self.button_groups:
            c = g.checkedButton()
            if not c:
                info_dialog("提示", "请回答所有问题再提交哦～", self)
                return
            answers.append(c.text())

        a = self.assessor.get_assessment(self.current_id)
        scored = [
            opt
            for q, ans in zip(a["questions"], answers)
            for opt in q["options"]
            if opt["text"] == ans
        ]
        r = self.assessor.evaluate(self.current_id, scored)
        save_assessment_result(
            self.current_id,
            r["assessment_title"],
            [
                {"q": d["question"], "a": d["selected"], "s": d["score"]}
                for d in r["detail"]
            ],
            r["total_score"],
            r["max_score"],
            r["level"],
            r["suggestion"],
        )
        self.has_submitted = True
        self._show_result(r)

    # ── 状态 3: 结果 ────────────────────────────
    def _show_result(self, r):
        self._clear()

        # 返回按钮
        back_btn = btn("← 返回", "ghost", clicked=self._show_list)
        back_widget = QWidget()
        back_widget.setStyleSheet("background:transparent;")
        bw_layout = QHBoxLayout(back_widget)
        bw_layout.setContentsMargins(0, 0, 0, 0)
        bw_layout.addWidget(back_btn)
        self.content_layout.addWidget(back_widget)

        pct = round(r["total_score"] / max(r["max_score"], 1) * 100)
        lvl = r["level"]

        lc = Color.SAGE
        for k, v in URGENCY_COLORS.items():
            if k in str(lvl):
                lc = v[0]
                break

        result_card = QFrame()
        result_card.setObjectName("card")
        c = QVBoxLayout(result_card)
        c.setAlignment(Qt.AlignmentFlag.AlignCenter)
        c.setSpacing(8)
        c.setContentsMargins(20, 20, 20, 20)

        c.addWidget(label("评估结果", 18, "bold", Color.TXT, "center"))

        score_lbl = QLabel(f"{r['total_score']} / {r['max_score']}")
        score_lbl.setStyleSheet(
            f"font-size:34px;font-weight:bold;color:{lc};"
            f"background:transparent;"
        )
        score_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        c.addWidget(score_lbl)

        pb = QProgressBar()
        pb.setRange(0, 100)
        pb.setValue(pct)
        pb.setStyleSheet(
            f"QProgressBar{{border:none;border-radius:6px;"
            f"background:#EDEAE6;height:18px;text-align:center;"
            f"font-size:10px;color:{Color.TXT};font-weight:600;}}"
            f"QProgressBar::chunk{{background:{lc};border-radius:6px;}}"
        )
        c.addWidget(pb)

        c.addWidget(label(lvl, 16, "bold", lc, "center"))

        sug = QLabel(r["suggestion"])
        sug.setWordWrap(True)
        sug.setStyleSheet(
            f"font-size:12px;color:{Color.TXT_S};"
            f"padding:12px;background:transparent;border-radius:6px;"
            f"border:1px solid {Color.BORDER};"
        )
        c.addWidget(sug)
        self.content_layout.addWidget(result_card)

        detail_card = QFrame()
        detail_card.setObjectName("card")
        dl = QVBoxLayout(detail_card)
        dl.setContentsMargins(16, 12, 16, 12)
        dl.setSpacing(6)

        dl.addWidget(label("答题详情", 12, "bold", Color.TXT))
        for i, d in enumerate(r["detail"]):
            dl.addWidget(QLabel(f'{i + 1}. {d["question"]}'))
            dl.addWidget(
                QLabel(f'　　回答：{d["selected"]}　得分：{d["score"]}')
            )
        self.content_layout.addWidget(detail_card)

        self.content_layout.addWidget(
            label(f"时间：{r.get('timestamp', '')}", 10, "normal", Color.TXT_L)
        )

    def on_activate(self):
        pass
