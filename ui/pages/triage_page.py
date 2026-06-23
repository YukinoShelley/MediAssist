"""
智能导诊页面 v1.1
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
布局：单列白卡（带框），用线条分割输入区/结果区/反馈区
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QTextEdit, QPushButton, QScrollArea
)
from PyQt6.QtCore import Qt
from engine.triage_engine import TriageEngine
from core.data_service import data_service
from core.database import save_consultation, update_consultation_feedback
from ui.widgets import PageHeader, btn, label, SectionTitle, divider
from ui.styles import Color


class TriagePage(QWidget):
    def __init__(self):
        super().__init__()
        self.engine = None
        self.current_consultation_id = None
        self._build_ui()

    def _get_engine(self):
        if self.engine is None:
            self.engine = TriageEngine(data_service.departments, data_service.symptoms)
        return self.engine

    def _build_ui(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea{border:none;background:transparent;}")

        container = QWidget()
        container.setStyleSheet(f"background:transparent;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        # 页头
        layout.addWidget(PageHeader("🧭", "智能导诊", "描述您的症状，AI 将推荐合适的就诊科室"))

        # ── 主卡片（带框） ──
        card = QFrame()
        card.setObjectName("card")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(24, 20, 24, 20)
        cl.setSpacing(0)

        # 输入区域
        cl.addWidget(SectionTitle("症状描述"))
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText(
            "例如：我最近头痛、发热，还一直咳嗽，感觉全身乏力..."
        )
        self.text_input.setMaximumHeight(70)
        self.text_input.setMinimumHeight(50)
        cl.addWidget(self.text_input)

        # 快捷标签
        tags_wrap = QWidget()
        tags_wrap.setStyleSheet("background:transparent;")
        tl = self._make_tag_layout()
        tags_wrap.setLayout(tl)
        cl.addWidget(tags_wrap)

        # ── 分割线 ──
        cl.addWidget(divider((0, 10)))

        # 分析按钮居中
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.analyze_btn = btn("AI 智能分析", "primary", fixed_height=44)
        self.analyze_btn.setFixedWidth(200)
        self.analyze_btn.clicked.connect(self._do_triage)
        btn_row.addWidget(self.analyze_btn)
        btn_row.addStretch()
        cl.addLayout(btn_row)

        # ── 分割线 ──
        cl.addWidget(divider((0, 10)))

        # 结果区
        cl.addWidget(SectionTitle("分析结果"))
        self.result_area = QLabel("💡 上方描述症状后点击分析按钮，AI 将自动匹配推荐科室")
        self.result_area.setTextFormat(Qt.TextFormat.RichText)
        self.result_area.setWordWrap(True)
        self.result_area.setStyleSheet(
            f"font-size:12px;color:{Color.TXT_S};"
            f"padding:16px;background:{Color.TINT};border-radius:8px;"
            f"border:1px solid {Color.BORDER};"
        )
        self.result_area.setMinimumHeight(140)
        cl.addWidget(self.result_area, 1)

        # ── 分割线 ──
        cl.addWidget(divider((0, 8)))

        # 反馈
        fb = QWidget()
        fbl = QHBoxLayout(fb)
        fbl.setContentsMargins(0, 0, 0, 0)
        fbl.addStretch()
        self.fb_yes = btn("有帮助", "ghost")
        self.fb_yes.setEnabled(False)
        self.fb_yes.clicked.connect(lambda: self._fb(1))
        fbl.addWidget(self.fb_yes)
        self.fb_no = btn("无帮助", "ghost")
        self.fb_no.setEnabled(False)
        self.fb_no.clicked.connect(lambda: self._fb(-1))
        fbl.addWidget(self.fb_no)
        fbl.addStretch()
        self.fb_row = fb
        self.fb_row.setVisible(False)
        cl.addWidget(fb)

        layout.addWidget(card, 1)

        scroll.setWidget(container)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

    def _make_tag_layout(self):
        l = QHBoxLayout()
        l.setContentsMargins(0, 0, 0, 0)
        l.setSpacing(6)
        for s, bg in [
            ("发热", Color.CORAL_L), ("咳嗽", Color.SAGE_L),
            ("头痛", Color.GOLD_L), ("腹痛", "#F0E6F0"),
            ("胸痛", Color.CORAL_L), ("腹泻", Color.GOLD_L),
            ("咽痛", Color.SAGE_L), ("鼻塞", "#E4ECF5"),
            ("头晕", Color.GOLD_L),
        ]:
            b = QPushButton(s)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setStyleSheet(
                f"QPushButton{{background:{bg};color:{Color.TXT};"
                f"border:1px solid {Color.BORDER};border-radius:14px;"
                f"padding:5px 14px;font-size:11px;font-weight:500;}}"
                f"QPushButton:hover{{background:#C8E0DF;color:#085054;"
                f"border-color:{Color.PRI};}}"
            )
            b.clicked.connect(lambda checked, t=s: self._add(t))
            l.addWidget(b)
        l.addStretch()
        return l

    def _add(self, s):
        cur = self.text_input.toPlainText().strip()
        sep = "、" if cur and not cur.endswith(("，", "、")) else ""
        self.text_input.setPlainText(cur + sep + s)

    def _do_triage(self):
        text = self.text_input.toPlainText().strip()
        if not text:
            self.result_area.setText("⚠ 请先输入症状描述")
            return
        self.analyze_btn.setEnabled(False)
        self.analyze_btn.setText("分析中…")
        try:
            engine = self._get_engine()
            symptoms = engine.extract_symptoms(text)
            results = engine.triage(symptoms)
            sev = engine.get_severity_assessment(symptoms)
            self.current_consultation_id = save_consultation(
                text, symptoms, results[:5], sev
            )

            parts = []

            # ═══ 紧急横幅 ═══
            if sev.get("needs_emergency"):
                combo_alert = sev.get("combo_alert", "")
                parts.append(
                    f'<div style="background:{Color.CORAL_L};border-left:4px solid {Color.CORAL};'
                    f'border-radius:8px;padding:14px 16px;margin-bottom:16px;">'
                    f'<p style="color:{Color.CORAL};font-size:15px;font-weight:bold;margin:0 0 6px 0;">'
                    f'需立即就医</p>'
                    f'<p style="color:{Color.TXT};font-size:13px;margin:0;line-height:1.7;">'
                    f'{sev.get("message", "").replace(chr(10), "<br>")}</p>'
                )
                if combo_alert:
                    parts.append(
                        f'<p style="color:{Color.CORAL};font-size:12px;margin:4px 0 0 0;">'
                        f'{combo_alert}</p>'
                    )
                parts.append('</div>')

            # ═══ 识别症状 ═══
            sym_str = "、".join(symptoms) if symptoms else "未识别出具体症状"
            parts.append(
                f'<p style="font-size:12px;color:{Color.TXT_L};letter-spacing:1px;'
                f'margin:0 0 8px 0;">识别症状</p>'
                f'<p style="font-size:13px;color:{Color.TXT};margin:0 0 16px 0;">{sym_str}</p>'
            )

            if results:
                # ═══ 推荐科室 ═══
                parts.append(
                    f'<p style="font-size:12px;color:{Color.TXT_L};letter-spacing:1px;'
                    f'margin:0 0 8px 0;">就诊建议</p>'
                )
                top = results[0]
                parts.append(
                    f'<div style="background:{Color.PRI_L};border-radius:10px;'
                    f'padding:14px 16px;margin-bottom:10px;">'
                    f'<p style="font-size:16px;font-weight:bold;color:{Color.TXT};margin:0 0 2px 0;">'
                    f'{top["department"]}'
                    f'<span style="font-size:12px;font-weight:normal;color:{Color.PRI};'
                    f'margin-left:8px;">匹配度 {top["score"]}%</span></p>'
                    f'<p style="font-size:12px;color:{Color.TXT_S};margin:0;">'
                    f'匹配症状：{"、".join(top.get("matched_symptoms", []))}</p>'
                    f'</div>'
                )

                # 其他可能
                if len(results) > 1:
                    other_tags = []
                    for r in results[1:5]:
                        other_tags.append(
                            f'<span style="display:inline-block;background:{Color.TINT};'
                            f'border-radius:6px;padding:4px 10px;margin:2px 4px 2px 0;'
                            f'font-size:11px;color:{Color.TXT_S};">'
                            f'{r["department"]} <span style="color:{Color.PRI};">{r["score"]}%</span>'
                            f'</span>'
                        )
                    parts.append(
                        f'<p style="font-size:11px;color:{Color.TXT_L};margin:0 0 16px 0;">'
                        f'其他可考虑：{"".join(other_tags)}</p>'
                    )

                # 症状说明
                detail_parts = []
                for s in symptoms:
                    info = engine.symptoms_data.get(s, {})
                    if info:
                        detail_parts.append(
                            f'<span style="display:inline-block;background:{Color.CARD};'
                            f'border:1px solid {Color.BORDER};border-radius:6px;'
                            f'padding:6px 10px;margin:2px 4px 2px 0;font-size:11px;">'
                            f'<span style="font-weight:600;color:{Color.TXT};">{s}</span>'
                            f'<span style="color:{Color.TXT_S};"> — {info.get("description", "")}</span>'
                            f'</span>'
                        )
                if detail_parts:
                    parts.append(
                        f'<p style="font-size:12px;color:{Color.TXT_L};letter-spacing:1px;'
                        f'margin:0 0 6px 0;">症状说明</p>'
                    )
                    parts.append(f'<p style="margin:0;line-height:2;">{"".join(detail_parts)}</p>')
            else:
                parts.append(
                    f'<p style="color:{Color.TXT_S};font-size:13px;">'
                    f'未匹配到对应科室，建议到医院导诊台咨询，或先挂普通内科。</p>'
                )

            # ═══ 免责 ═══
            parts.append(
                f'<p style="font-size:10px;color:{Color.TXT_L};margin-top:16px;'
                f'padding-top:10px;border-top:1px solid {Color.BDR_SFT};">'
                f'以上导诊建议仅供参考，请以医生诊断为准。</p>'
            )

            self.result_area.setText("\n".join(parts))
            self.fb_yes.setEnabled(True)
            self.fb_no.setEnabled(True)
            self.fb_row.setVisible(True)

        except Exception as e:
            self.result_area.setText(f"❌ 出错：{str(e)}")
        finally:
            self.analyze_btn.setEnabled(True)
            self.analyze_btn.setText("AI 智能分析")

    def _fb(self, r):
        if self.current_consultation_id:
            update_consultation_feedback(self.current_consultation_id, r)
            self.fb_yes.setEnabled(False)
            self.fb_no.setEnabled(False)
            (self.fb_yes if r > 0 else self.fb_no).setText("✅ 已反馈")

    def on_activate(self):
        pass
