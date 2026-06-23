"""
管理员面板 v1.1 — 「医境」设计
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
功能：总览统计（彩色填色卡） / 数据表格（粗框） / 知识库编辑 / CSV导出
边框加粗加深，统计卡填色区分
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFrame, QScrollArea, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QFileDialog, QTextEdit, QDialog,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor, QBrush
from core.database import (
    get_all_consultations, delete_consultation,
    get_all_symptom_analyses, delete_symptom_analysis,
    get_all_assessment_results, delete_assessment_result,
    get_all_search_logs, delete_search_log,
    clear_table, get_all_table_stats,
)
from core.data_service import data_service
from ui.widgets import (
    btn, json_editor_dialog, confirm_delete,
)
from ui.styles import Color
import json, os, csv

DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "core",
)


def load_json(fn):
    return data_service.load_file(fn)


def save_json(fn, data):
    with open(os.path.join(DATA_DIR, fn), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    data_service.reload()


class DetailDialog(QDialog):
    """查看长文本详情弹窗"""
    def __init__(self, title, content, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"详情 — {title}")
        self.resize(600, 400)
        self.setStyleSheet(f"QDialog{{background:{Color.CARD};}}")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        label = QLabel(content)
        label.setWordWrap(True)
        label.setStyleSheet(
            f"font-size:13px;color:{Color.TXT};line-height:1.6;"
            f"background:{Color.CARD};padding:16px;border-radius:10px;"
            f"border:1px solid {Color.BDR_STR};"
        )
        label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        layout.addWidget(label)

        layout.addWidget(
            btn("关闭", "primary", clicked=self.accept),
            alignment=Qt.AlignmentFlag.AlignCenter,
        )


class ClickableItem(QTableWidgetItem):
    """可点击查看详情的表格项"""
    def __init__(self, text, full_text=None, max_len=35):
        display = (
            str(text)[:max_len] + "…"
            if len(str(text)) > max_len
            else str(text)
        )
        super().__init__(display)
        self.full_text = full_text or str(text)
        self.is_truncated = len(str(text)) > max_len

        if self.is_truncated:
            self.setForeground(QBrush(QColor(Color.PRI)))
            font = QFont()
            font.setUnderline(True)
            self.setFont(font)
            self.setToolTip("点击查看完整内容")


class AdminPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.current_tab = "stats"
        self.tab_btns = {}
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ── 页头（带粗框） ──
        header = QFrame()
        header.setObjectName("cardAdmin")
        h_layout = QVBoxLayout(header)
        h_layout.setContentsMargins(0, 14, 0, 14)
        h_layout.setSpacing(4)

        t = QLabel("⚙ 管理员控制面板")
        t.setStyleSheet(
            f"font-size:18px;font-weight:bold;color:{Color.TXT};"
            f"letter-spacing:0.5px;"
        )
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        h_layout.addWidget(t)

        s = QLabel("数据库管理 · 知识库维护 · 数据导出")
        s.setStyleSheet(
            f"font-size:11px;color:{Color.TXT_S};"
        )
        s.setAlignment(Qt.AlignmentFlag.AlignCenter)
        h_layout.addWidget(s)

        layout.addWidget(header)
        layout.addSpacing(10)

        # ── 标签导航 ──
        tabs = QWidget()
        tabs.setStyleSheet("background:transparent;")
        tabs_layout = QHBoxLayout(tabs)
        tabs_layout.setContentsMargins(0, 0, 0, 0)
        tabs_layout.setSpacing(4)
        for key, lbl in [
            ("stats", "总览"),
            ("consultations", "导诊"),
            ("symptom", "分析"),
            ("assessment", "自测"),
            ("search", "搜索"),
            ("knowledge", "知识库"),
        ]:
            b = QPushButton(lbl)
            b.setObjectName("tabBtn")
            b.setCheckable(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda checked, k=key: self._switch(k))
            tabs_layout.addWidget(b)
            self.tab_btns[key] = b
        tabs_layout.addStretch()
        layout.addWidget(tabs)

        # ── 内容区 ──
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea{border:none;background:transparent;}")
        self.content = QWidget()
        self.content.setStyleSheet("background:transparent;")
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setSpacing(8)
        self.content_layout.setContentsMargins(0, 4, 0, 0)
        scroll.setWidget(self.content)
        layout.addWidget(scroll, 1)

    def _switch(self, key):
        self.current_tab = key
        for k, b in self.tab_btns.items():
            b.setChecked(k == key)
        for i in reversed(range(self.content_layout.count())):
            w = self.content_layout.itemAt(i).widget()
            if w:
                w.deleteLater()

        switcher = {
            "stats": self._show_stats,
            "consultations": lambda: self._show_table("consultations"),
            "symptom": lambda: self._show_table("symptom_analyses"),
            "assessment": lambda: self._show_table("assessment_results"),
            "search": lambda: self._show_table("search_logs"),
            "knowledge": self._show_knowledge,
        }
        switcher[key]()

    def on_activate(self):
        self._switch(self.current_tab)

    # ─── 总览（彩色统计卡 + 危险操作） ─────────────
    def _show_stats(self):
        stats = get_all_table_stats()

        cards_w = QWidget()
        cards_w.setStyleSheet("background:transparent;")
        cards_layout = QHBoxLayout(cards_w)
        cards_layout.setSpacing(10)
        cards_layout.setContentsMargins(0, 0, 0, 0)

        configs = [
            ("consultations", "🧭", "导诊", Color.PRI, Color.PRI_L),
            ("symptom_analyses", "🔍", "分析", Color.SAGE, Color.SAGE_L),
            ("assessment_results", "📝", "自测", Color.GOLD, Color.GOLD_L),
            ("search_logs", "📚", "搜索", Color.CORAL, Color.CORAL_L),
        ]

        for key, icon, lbl, accent, fill in configs:
            data = stats.get(key, {})
            count = data.get("count", 0)

            stat_card = QFrame()
            stat_card.setStyleSheet(
                f"QFrame{{background:{fill};border-radius:10px;"
                f"border:1.5px solid {accent};}}"
            )
            stat_card = QLabel()
            stat_card.setTextFormat(Qt.TextFormat.RichText)
            stat_card.setAlignment(Qt.AlignmentFlag.AlignCenter)
            stat_card.setMinimumHeight(90)
            stat_card.setStyleSheet(
                f"QLabel{{background:{fill};border-radius:10px;"
                f"border:1.5px solid {accent};padding:10px 12px;}}"
            )

            extra_html = ""
            if "with_feedback" in data:
                extra_html = (
                    f'<div style="font-size:9px;color:{Color.TXT_L};'
                    f'margin-top:4px;">'
                    f'反馈 {data["with_feedback"]} | 评分 {data["avg_feedback"]}'
                    f'</div>'
                )

            stat_card.setText(
                f'<div style="font-size:18px;">{icon}</div>'
                f'<div style="font-size:26px;font-weight:bold;color:{accent};'
                f'margin-top:2px;">{count}</div>'
                f'<div style="font-size:10px;color:{Color.TXT_S};'
                f'margin-top:1px;">{lbl}</div>'
                f'{extra_html}'
            )
            cards_layout.addWidget(stat_card)

        self.content_layout.addWidget(cards_w)

        # ── 危险操作（带粗框） ──
        danger_card = QFrame()
        danger_card.setObjectName("cardAdmin")
        d_layout = QVBoxLayout(danger_card)
        d_layout.setContentsMargins(20, 16, 20, 16)
        d_layout.setSpacing(10)

        warn = QLabel("⚠ 危险操作 — 清空数据后不可恢复")
        warn.setStyleSheet(
            f"font-size:13px;font-weight:bold;color:{Color.CORAL};"
        )
        d_layout.addWidget(warn)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        for lbl, table in [
            ("清空导诊", "consultations"),
            ("清空分析", "symptom_analyses"),
            ("清空自测", "assessment_results"),
            ("清空搜索", "search_logs"),
        ]:
            b = QPushButton(f"🗑 {lbl}")
            b.setObjectName("dangerBtn")
            b.clicked.connect(lambda checked, t=table: self._confirm_clear(t))
            btn_row.addWidget(b)
        btn_row.addStretch()
        d_layout.addLayout(btn_row)

        self.content_layout.addWidget(danger_card)

    def _confirm_clear(self, table):
        reply = QMessageBox.warning(
            self,
            "确认清空",
            "确定要清空该表所有数据吗？\n此操作不可撤销！",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            clear_table(table)
            self._switch("stats")

    # ─── 数据表格 ─────────────────────────────
    def _show_table(self, table_key):
        table_configs = {
            "consultations": {
                "loader": get_all_consultations,
                "fields": [
                    "id", "symptoms_text", "symptoms_found",
                    "recommendations", "feedback", "created_at",
                ],
                "labels": ["ID", "症状描述", "识别症状", "推荐科室", "反馈", "时间"],
                "long_fields": {1: "症状描述", 2: "识别症状", 3: "推荐科室"},
            },
            "symptom_analyses": {
                "loader": get_all_symptom_analyses,
                "fields": [
                    "id", "symptoms", "possible_diseases",
                    "suggestion", "created_at",
                ],
                "labels": ["ID", "症状", "关联疾病", "建议", "时间"],
                "long_fields": {1: "症状", 2: "关联疾病", 3: "建议"},
            },
            "assessment_results": {
                "loader": get_all_assessment_results,
                "fields": [
                    "id", "assessment_title", "total_score",
                    "max_score", "level", "created_at",
                ],
                "labels": ["ID", "问卷标题", "得分", "满分", "等级", "时间"],
                "long_fields": {1: "问卷标题"},
            },
            "search_logs": {
                "loader": get_all_search_logs,
                "fields": [
                    "id", "query", "search_type",
                    "result_count", "created_at",
                ],
                "labels": ["ID", "搜索词", "类型", "结果数", "时间"],
                "long_fields": {1: "搜索词"},
            },
        }

        cfg = table_configs[table_key]
        loader = cfg["loader"]
        fields = cfg["fields"]
        labels = cfg["labels"]
        long_fields = cfg.get("long_fields", {})

        records, total = loader(page=1, per_page=500)

        # 顶部信息栏
        top = QWidget()
        top.setStyleSheet("background:transparent;")
        top_layout = QHBoxLayout(top)
        top_layout.setContentsMargins(0, 0, 0, 0)

        info = QLabel(f"共 {total} 条记录")
        info.setStyleSheet(
            f"font-weight:bold;font-size:13px;color:{Color.TXT};"
        )
        top_layout.addWidget(info)
        top_layout.addStretch()

        top_layout.addWidget(
            btn("导出 CSV", "ghost", clicked=lambda: self._export_csv(table_key))
        )
        top_layout.addWidget(
            btn("刷新", "ghost", clicked=lambda: self._switch(self.current_tab))
        )
        self.content_layout.addWidget(top)

        # 表格（边框加粗）
        table = QTableWidget()
        table.setColumnCount(len(fields) + 1)
        table.setHorizontalHeaderLabels(labels + ["操作"])
        table.setHorizontalScrollMode(
            QTableWidget.ScrollMode.ScrollPerPixel
        )
        table.setVerticalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
        table.verticalHeader().setDefaultSectionSize(34)
        table.verticalHeader().setVisible(False)

        table.setStyleSheet(
            f"QTableWidget{{background:{Color.CARD};"
            f"border:1.5px solid {Color.BDR_STR};border-radius:8px;"
            f"gridline-color:#EDEAE6;font-size:12px;color:{Color.TXT};"
            f"selection-background-color:{Color.PRI_L};}}"
        )

        header = table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setMinimumSectionSize(60)
        table.setColumnWidth(0, 50)

        table.setRowCount(min(len(records), 200))

        for row, rec in enumerate(records[:200]):
            for col, field in enumerate(fields):
                val = rec.get(field, "")
                if isinstance(val, (dict, list)):
                    raw = json.dumps(val, ensure_ascii=False)
                elif val is None:
                    raw = "-"
                else:
                    raw = str(val)

                if col in long_fields:
                    item = ClickableItem(raw, raw, max_len=30)
                    item.setData(Qt.ItemDataRole.UserRole, (field, raw))
                else:
                    item = QTableWidgetItem(
                        raw[:30] if len(raw) > 30 else raw
                    )

                item.setFlags(
                    item.flags() & ~Qt.ItemFlag.ItemIsEditable
                )

                if field == "feedback":
                    val_int = rec.get("feedback", 0)
                    if val_int > 0:
                        item.setForeground(QBrush(QColor(Color.SAGE)))
                        item.setText("有帮助")
                    elif val_int < 0:
                        item.setForeground(QBrush(QColor(Color.CORAL)))
                        item.setText("无帮助")
                    else:
                        item.setText("-")

                table.setItem(row, col, item)

            del_btn = QPushButton("✕")
            del_btn.setObjectName("dangerBtn")
            del_btn.setFixedWidth(32)
            del_btn.setFixedHeight(24)
            del_btn.clicked.connect(
                lambda checked, rid=rec["id"], tt=table_key: self._delete_row(
                    rid, tt
                )
            )
            table.setCellWidget(row, len(fields), del_btn)

        table.cellClicked.connect(
            lambda row, col: self._on_cell_clicked(table, row, col)
        )

        self.content_layout.addWidget(table)

    def _on_cell_clicked(self, table, row, col):
        item = table.item(row, col)
        if isinstance(item, ClickableItem) and item.is_truncated:
            field_name, full_text = item.data(Qt.ItemDataRole.UserRole)
            dialog = DetailDialog(field_name, full_text, self)
            dialog.exec()

    def _delete_row(self, record_id, table_key):
        reply = QMessageBox.question(
            self,
            "确认删除",
            f"确定删除记录 #{record_id} 吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            deleter = {
                "consultations": delete_consultation,
                "symptom_analyses": delete_symptom_analysis,
                "assessment_results": delete_assessment_result,
                "search_logs": delete_search_log,
            }[table_key]
            deleter(record_id)
            self._switch(self.current_tab)

    def _export_csv(self, table_key):
        path, _ = QFileDialog.getSaveFileName(
            self, "导出数据", f"{table_key}.csv", "CSV (*.csv)"
        )
        if not path:
            return

        loaders = {
            "consultations": get_all_consultations,
            "symptom_analyses": get_all_symptom_analyses,
            "assessment_results": get_all_assessment_results,
            "search_logs": get_all_search_logs,
        }
        records, _ = loaders[table_key](page=1, per_page=5000)

        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            if records:
                w = csv.DictWriter(f, fieldnames=records[0].keys())
                w.writeheader()
                for r in records:
                    row = {
                        k: (
                            json.dumps(v, ensure_ascii=False)
                            if isinstance(v, (dict, list))
                            else v
                        )
                        for k, v in r.items()
                    }
                    w.writerow(row)

        QMessageBox.information(
            self,
            "导出成功",
            f"✅ 已导出 {len(records)} 条记录到\n{path}",
        )

    # ─── 知识库管理 ──────────────────────────
    KB_FILE_MAP = {
        "diseases": "diseases.json",
        "medicines": "medicines.json",
        "symptoms": "symptoms.json",
        "departments": "departments.json",
    }
    KB_TEMPLATES = {
        "diseases": '{\n  "id": "new",\n  "name": "疾病名称",\n'
        '"department": "科室",\n  "symptoms": ["症状"],\n'
        '"description": "描述",\n  "treatment": "治疗",\n'
        '"severity": "轻"\n}',
        "medicines": '{\n  "id": "new",\n  "name": "药品名称",\n'
        '"category": "分类",\n  "description": "描述",\n'
        '"usage": "用法",\n  "side_effects": [],\n  "note": "注意"\n}',
        "symptoms": '{\n  "症状名": {\n    "departments": ["科室"],\n'
        '"priority": "中",\n    "description": "描述",\n    "tips": []\n  }\n}',
        "departments": '{\n  "id": "new",\n  "name": "科室名",\n'
        '"description": "描述",\n  "common_symptoms": []\n}',
    }

    def _show_knowledge(self):
        self.kb_type = "diseases"

        title_lbl = QLabel("知识库管理")
        title_lbl.setStyleSheet(
            f"font-size:15px;font-weight:bold;color:{Color.TXT};"
        )
        self.content_layout.addWidget(title_lbl)

        tabs_w = QWidget()
        tabs_w.setStyleSheet("background:transparent;")
        tl = QHBoxLayout(tabs_w)
        tl.setContentsMargins(0, 0, 0, 0)
        tl.setSpacing(4)
        for key, lbl in [
            ("diseases", "疾病库"),
            ("medicines", "药品库"),
            ("symptoms", "症状库"),
            ("departments", "科室库"),
        ]:
            b = QPushButton(lbl)
            b.setObjectName("tabBtn")
            b.setCheckable(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda checked, k=key: self._refresh_kb(k))
            tl.addWidget(b)
        tl.addWidget(btn("新增条目", "primary", clicked=self._add_kb_item))
        tl.addStretch()
        self.content_layout.addWidget(tabs_w)

        # 条目列表卡片（粗框）
        card = QFrame()
        card.setObjectName("cardAdmin")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(16, 12, 16, 12)

        self.kb_container = QWidget()
        self.kb_container.setStyleSheet("background:transparent;")
        self.kb_layout = QVBoxLayout(self.kb_container)
        self.kb_layout.setSpacing(6)
        self.kb_layout.setContentsMargins(0, 0, 0, 0)
        cl.addWidget(self.kb_container)
        self.content_layout.addWidget(card)

        self._refresh_kb("diseases")

    def _refresh_kb(self, kb_type):
        self.kb_type = kb_type
        for i in reversed(range(self.kb_layout.count())):
            w = self.kb_layout.itemAt(i).widget()
            if w:
                w.deleteLater()

        data = load_json(self.KB_FILE_MAP[kb_type])
        items = (
            [(d.get("name", d.get("id", "未知")), d) for d in data]
            if isinstance(data, list)
            else list(data.items()) if isinstance(data, dict) else []
        )

        for key, _ in items[:50]:
            row_card = QFrame()
            row_card.setObjectName("card")
            rc = QHBoxLayout(row_card)
            rc.setContentsMargins(16, 10, 12, 10)
            rc.setSpacing(8)

            name_lbl = QLabel(str(key)[:40])
            name_lbl.setStyleSheet(
                f"font-weight:600;font-size:13px;color:{Color.TXT};"
                f"background:transparent;"
            )
            rc.addWidget(name_lbl, 1)

            fn = self.KB_FILE_MAP[kb_type]
            rc.addWidget(
                btn("编辑", "ghost", clicked=lambda checked, f=fn, k=key: self._edit_kb(f, k))
            )
            rc.addWidget(
                btn("删除", "danger", clicked=lambda checked, f=fn, k=key: self._delete_kb(f, k))
            )
            self.kb_layout.addWidget(row_card)

    def _add_kb_item(self):
        ok, text = json_editor_dialog(
            f"新增 {self.kb_type} 条目",
            self.KB_TEMPLATES.get(self.kb_type, "{}"),
            self,
        )
        if not ok:
            return
        try:
            new_data = json.loads(text)
            fn = self.KB_FILE_MAP[self.kb_type]
            data = load_json(fn)
            if isinstance(data, list):
                data.append(new_data)
            elif isinstance(data, dict):
                data.update(new_data)
            save_json(fn, data)
            self._refresh_kb(self.kb_type)
        except json.JSONDecodeError as e:
            QMessageBox.warning(self, "格式错误", f"JSON 格式错误：{e}")

    def _edit_kb(self, filename, key):
        data = load_json(filename)
        item = None
        if isinstance(data, list):
            item = next(
                (
                    d
                    for d in data
                    if d.get("name") == key or d.get("id") == key
                ),
                None,
            )
        elif isinstance(data, dict):
            item = data.get(key)

        if not item:
            return

        ok, text = json_editor_dialog(
            f"编辑：{key}",
            json.dumps(item, ensure_ascii=False, indent=2),
            self,
        )
        if not ok:
            return
        try:
            new_data = json.loads(text)
            if isinstance(data, list):
                for i, d in enumerate(data):
                    if d.get("name") == key or d.get("id") == key:
                        data[i] = new_data
                        break
            else:
                data[key] = new_data
            save_json(filename, data)
            self._refresh_kb(self.kb_type)
        except json.JSONDecodeError as e:
            QMessageBox.warning(self, "格式错误", f"JSON 格式错误：{e}")

    def _delete_kb(self, filename, key):
        if not confirm_delete(f"确定删除「{key}」吗？", self):
            return
        data = load_json(filename)
        if isinstance(data, list):
            data = [
                d
                for d in data
                if d.get("name") != key and d.get("id") != key
            ]
        elif isinstance(data, dict) and key in data:
            del data[key]
        save_json(filename, data)
        self._refresh_kb(self.kb_type)
