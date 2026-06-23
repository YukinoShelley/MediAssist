"""
症状分析页面 v1.1
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
布局：左右分栏（带框框 + 可见分割线）
左侧：症状分组选择 / 右侧：分析结果
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFrame,
    QCheckBox, QScrollArea, QLineEdit
)
from PyQt6.QtCore import Qt
from engine.symptom_analyzer import SymptomAnalyzer
from core.data_service import data_service
from core.database import save_symptom_analysis
from ui.styles import Color
from ui.widgets import PageHeader, btn, label, SectionTitle

SYMPTOM_GROUPS = {
    "全身": ["发热", "发热寒战", "乏力", "疲劳", "消瘦", "盗汗", "多汗"],
    "头部": ["头痛", "头晕", "眩晕", "失眠", "嗜睡", "记忆力减退"],
    "眼耳喉鼻": ["视力模糊", "眼痛", "耳鸣", "咽痛", "鼻塞流涕"],
    "呼吸": ["咳嗽", "咳痰", "喘息", "胸闷", "呼吸困难", "胸痛"],
    "心血管": ["心悸", "胸闷", "手脚冰凉", "下肢水肿"],
    "消化": ["腹痛", "腹胀", "腹泻", "便秘", "恶心呕吐", "反酸", "食欲不振", "便血"],
    "泌尿": ["尿频尿急", "尿痛", "血尿", "排尿困难"],
    "骨骼": ["关节痛", "腰痛", "颈痛", "肩痛", "肢体麻木", "肌肉酸痛"],
    "皮肤": ["皮疹", "皮肤瘙痒", "脱发"],
    "精神": ["情绪低落", "焦虑", "紧张不安", "易怒"],
    "女性": ["月经不调", "白带异常", "痛经", "乳房胀痛"],
    "其他": ["水肿", "淋巴结肿大", "口腔溃疡"],
}


class SymptomPage(QWidget):
    def __init__(self):
        super().__init__()
        self.analyzer = None
        self.checkboxes = {}
        self._build_ui()
        self._load_symptoms()

    def _get_analyzer(self):
        if self.analyzer is None:
            self.analyzer = SymptomAnalyzer(
                data_service.symptoms, data_service.diseases
            )
        return self.analyzer

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(PageHeader(
            "🔍", "症状分析", "勾选症状后点击「综合分析」查看关联疾病"
        ))

        # 主内容区（带框框）
        main = QFrame()
        main.setObjectName("card")
        ml = QHBoxLayout(main)
        ml.setContentsMargins(0, 0, 0, 0)
        ml.setSpacing(0)

        # ── 左侧：症状列表 ──
        left = QWidget()
        left.setStyleSheet(f"background:transparent;")
        ll = QVBoxLayout(left)
        ll.setContentsMargins(20, 16, 12, 16)
        ll.setSpacing(8)

        ll.addWidget(SectionTitle("选择症状"))

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("过滤症状…")
        self.search_input.setFixedHeight(30)
        self.search_input.textChanged.connect(self._filter)
        ll.addWidget(self.search_input)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(
            f"QScrollArea{{border:2px solid {Color.BORDER};border-radius:6px;"
            f"background:transparent;}}"
        )
        self.cb_container = QWidget()
        self.cb_layout = QVBoxLayout(self.cb_container)
        self.cb_layout.setSpacing(2)
        self.cb_layout.setContentsMargins(8, 6, 8, 6)
        self.cb_layout.addStretch()
        scroll.setWidget(self.cb_container)
        ll.addWidget(scroll, 1)

        # 操作行
        op_row = QHBoxLayout()
        op_row.setSpacing(6)
        op_row.addWidget(btn("全选", "ghost", clicked=self._sel_all))
        op_row.addWidget(btn("清空", "ghost", clicked=self._clr_all))
        op_row.addStretch()
        self.selected_count = label("已选 0", 11, "600", Color.PRI)
        op_row.addWidget(self.selected_count)
        ll.addLayout(op_row)

        self.analyze_btn = btn("综合 分析", "success", fixed_height=40)
        self.analyze_btn.clicked.connect(self._do)
        ll.addWidget(self.analyze_btn)

        left.setFixedWidth(320)
        ml.addWidget(left)

        # ── 垂直分割线（更粗更明显） ──
        sep = QFrame()
        sep.setStyleSheet(
            f"background:{Color.BORDER};max-width:2px;min-width:2px;"
        )
        ml.addWidget(sep)

        # ── 右侧：结果 ──
        right = QWidget()
        right.setStyleSheet(f"background:transparent;")
        rl = QVBoxLayout(right)
        rl.setContentsMargins(16, 16, 20, 16)
        rl.setSpacing(8)

        rl.addWidget(SectionTitle("分析结果"))

        self.result_area = QLabel(
            "💡 左侧勾选症状后点击「综合分析」"
        )
        self.result_area.setTextFormat(Qt.TextFormat.RichText)
        self.result_area.setWordWrap(True)
        self.result_area.setStyleSheet(
            f"font-size:12px;color:{Color.TXT_S};"
            f"padding:0;background:transparent;border:none;"
        )
        self.result_area.setMinimumHeight(200)
        self.result_area.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )

        rs = QScrollArea()
        rs.setWidgetResizable(True)
        rs.setStyleSheet("QScrollArea{border:none;background:transparent;}")
        rs.setWidget(self.result_area)
        rl.addWidget(rs, 1)

        ml.addWidget(right, 1)
        layout.addWidget(main, 1)

    def _load_symptoms(self):
        data = data_service.symptoms
        if not data:
            return
        colors = {"高": Color.URG_H, "中": Color.URG_M, "低": Color.URG_L}
        added = set()
        for gname, slist in SYMPTOM_GROUPS.items():
            items = [(n, data.get(n, {})) for n in slist if n in data]
            if not items:
                continue
            gl = QLabel(gname)
            gl.setStyleSheet(
                f"font-size:10px;font-weight:bold;color:{Color.PRI};"
                f"padding:6px 2px 2px 2px;letter-spacing:1px;"
            )
            self.cb_layout.addWidget(gl)
            for name, info in items:
                c = colors.get(info.get("priority", "低"), Color.URG_L)
                cb = QCheckBox(name)
                cb.setStyleSheet(
                    f"QCheckBox{{font-size:12px;padding:3px 6px;}}"
                    f"QCheckBox::indicator:checked{{background:{c};border-color:{c};}}"
                )
                cb.stateChanged.connect(self._upd)
                self.cb_layout.addWidget(cb)
                self.checkboxes[name] = cb
                added.add(name)

        un = [n for n in data if n not in added]
        if un:
            gl = QLabel("其他")
            gl.setStyleSheet(
                f"font-size:10px;font-weight:bold;color:{Color.PRI};"
                f"padding:6px 2px 2px 2px;letter-spacing:1px;"
            )
            self.cb_layout.addWidget(gl)
            for name in un:
                c = colors.get(data[name].get("priority", "低"), Color.URG_L)
                cb = QCheckBox(name)
                cb.setStyleSheet(
                    f"QCheckBox{{font-size:12px;padding:3px 6px;}}"
                    f"QCheckBox::indicator:checked{{background:{c};border-color:{c};}}"
                )
                cb.stateChanged.connect(self._upd)
                self.cb_layout.addWidget(cb)
                self.checkboxes[name] = cb

    def _upd(self):
        c = sum(1 for cb in self.checkboxes.values() if cb.isChecked())
        self.selected_count.setText(f"已选 {c}")

    def _filter(self, q):
        q = q.strip().lower()
        for n, cb in self.checkboxes.items():
            cb.setVisible(not q or q in n.lower())

    def _sel_all(self):
        for cb in self.checkboxes.values():
            cb.setChecked(True)
        self._upd()

    def _clr_all(self):
        for cb in self.checkboxes.values():
            cb.setChecked(False)
        self._upd()

    def _do(self):
        symptoms = [n for n, cb in self.checkboxes.items() if cb.isChecked()]
        if not symptoms:
            self.result_area.setText(
                '<p style="color:#9AABB5;font-size:14px;padding:40px 0;text-align:center;">'
                '请在左侧勾选您感觉到的症状，然后点击「综合分析」</p>'
            )
            return
        self.analyze_btn.setEnabled(False)
        self.analyze_btn.setText("分析中…")
        try:
            result = self._get_analyzer().analyze(symptoms)
            save_symptom_analysis(
                symptoms,
                result.get("possible_diseases", []),
                result.get("suggestion", ""),
            )
            disease_map = {dd["name"]: dd for dd in data_service.diseases}

            parts = []
            u = result.get("urgency_level", "normal")
            combo_alerts = result.get("combo_alerts", [])
            warning_symptoms = result.get("warning_symptoms", [])

            # ═══ 紧急横幅 ═══
            if u == "emergency" or combo_alerts:
                alert_lines = [a['message'] for a in combo_alerts]
                if warning_symptoms:
                    alert_lines.append(
                        f'高风险症状：{"、".join(warning_symptoms)}'
                    )
                parts.append(
                    f'<div style="background:{Color.CORAL_L};border-left:4px solid {Color.CORAL};'
                    f'border-radius:8px;padding:14px 16px;margin-bottom:16px;">'
                    f'<p style="color:{Color.CORAL};font-size:15px;font-weight:bold;margin:0 0 6px 0;">'
                    f'需立即就医</p>'
                    f'<p style="color:{Color.TXT};font-size:13px;margin:0;line-height:1.7;">'
                    f'{"<br>".join(alert_lines)}</p>'
                    f'<p style="color:{Color.CORAL};font-size:13px;font-weight:bold;margin:8px 0 0 0;">'
                    f'请尽快前往医院急诊科，或拨打 120</p>'
                    f'</div>'
                )
            elif u == "warning":
                parts.append(
                    f'<div style="background:{Color.GOLD_L};border-left:4px solid {Color.GOLD};'
                    f'border-radius:8px;padding:12px 16px;margin-bottom:16px;">'
                    f'<p style="color:#7A5E2A;font-size:13px;font-weight:bold;margin:0;">'
                    f'建议关注 · {result.get("urgency_reason", "")}</p>'
                    f'</div>'
                )

            # ═══ 主要发现 ═══
            ds = result.get("possible_diseases", [])
            if ds:
                top = ds[0]
                parts.append(
                    f'<div style="margin-bottom:14px;">'
                    f'<p style="font-size:12px;color:{Color.TXT_L};letter-spacing:1px;'
                    f'margin:0 0 8px 0;text-transform:uppercase;">主要发现</p>'
                )
                # 首位疾病 — 突出但不过分强调
                parts.append(
                    f'<div style="background:{Color.PRI_L};border-radius:10px;'
                    f'padding:14px 16px;margin-bottom:8px;">'
                    f'<p style="font-size:16px;font-weight:bold;color:{Color.TXT};margin:0 0 4px 0;">'
                    f'{top["name"]}'
                    f'<span style="font-size:12px;font-weight:normal;color:{Color.PRI};margin-left:8px;">'
                    f'匹配度 {top["score"]}%</span></p>'
                    f'<p style="font-size:12px;color:{Color.TXT_S};margin:0;line-height:1.6;">'
                    f'{top.get("department", "")} · 严重度：{top.get("severity", "—")}'
                )
                if top.get("description"):
                    parts.append(
                        f'　<span style="font-size:12px;color:{Color.TXT_S};">'
                        f'{top["description"]}</span>'
                    )
                # 完整症状列表
                full = disease_map.get(top["name"], {})
                all_symptoms = full.get("symptoms", top.get("matched", []))
                if all_symptoms:
                    parts.append(
                        f'<br><span style="font-size:12px;color:{Color.TXT_S};">'
                        f'典型症状：{"、".join(all_symptoms[:8])}</span>'
                    )
                parts.append('</p></div>')

                # 次要可能
                if len(ds) >= 2:
                    other_items = []
                    for d in ds[1:5]:
                        other_items.append(
                            f'<span style="display:inline-block;background:{Color.TINT};'
                            f'border-radius:6px;padding:4px 10px;margin:2px 4px 2px 0;'
                            f'font-size:11px;color:{Color.TXT_S};">'
                            f'{d["name"]} <span style="color:{Color.PRI};">{d["score"]}%</span>'
                            f'</span>'
                        )
                    parts.append(
                        f'<p style="font-size:11px;color:{Color.TXT_L};margin:4px 0 0 0;">'
                        f'其他可能：{"".join(other_items)}</p>'
                    )
                parts.append('</div>')

            # ═══ 自我护理 ═══
            sug = result.get("suggestion", "")
            if sug:
                # 把纯文本段落转为 HTML 段落，自动识别空行分段
                paragraphs = [p.strip() for p in sug.split('\n') if p.strip()]
                # 过滤掉已在主要发现中展示的首行
                filtered = [
                    p for p in paragraphs
                    if not p.startswith('根据您提供的') and not p.startswith('其他需要考虑')
                ]
                if filtered:
                    parts.append(
                        f'<div style="border-top:1px solid {Color.BDR_SFT};'
                        f'padding-top:14px;margin-top:4px;">'
                        f'<p style="font-size:12px;color:{Color.TXT_L};letter-spacing:1px;'
                        f'margin:0 0 8px 0;text-transform:uppercase;">建议与护理</p>'
                    )
                    for para in filtered:
                        parts.append(
                            f'<p style="font-size:13px;color:{Color.TXT_S};'
                            f'margin:0 0 8px 0;line-height:1.7;">{para}</p>'
                        )
                    parts.append('</div>')

            # ═══ 免责 ═══
            parts.append(
                f'<p style="font-size:10px;color:{Color.TXT_L};margin-top:12px;'
                f'padding-top:10px;border-top:1px solid {Color.BDR_SFT};">'
                f'以上分析仅供参考，不能替代专业医疗诊断。如有不适请及时就医。</p>'
            )

            self.result_area.setText("\n".join(parts))
        except Exception as e:
            self.result_area.setText(
                f'<p style="color:{Color.CORAL};">分析出错：{str(e)}</p>'
            )
        finally:
            self.analyze_btn.setEnabled(True)
            self.analyze_btn.setText("综合 分析")

    def on_activate(self):
        pass
