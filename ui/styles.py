"""
全局样式表 v5 — 「医境」设计语言
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
原则：沉静 · 温暖 · 可信赖 · 有层次

色彩故事：
  午夜蓝 (#0A1929) → 深墨绿 (#0D4F5A)  侧边栏渐变
  暖沙色 (#F4F1EC)                       主背景——像病历纸的暖调
  琥珀金 (#D4A24E)                       高亮点缀——秋雁羽色
  深墨绿 (#0D7377)                       主色——沉稳可信
  珊瑚 (#D96B63)                         警示/动作——有温度的红
"""

# ============================================================
#  色彩令牌
# ============================================================
class Color:
    # — 侧边栏
    SB_TOP   = "#0A1929"   # 午夜蓝
    SB_BOT   = "#0D4F5A"  # 深墨绿
    SB_NAV   = "rgba(255,255,255,0.40)"
    SB_HVR   = "rgba(255,255,255,0.07)"
    SB_ACT   = "rgba(13,115,119,0.22)"
    SB_BRD   = "#D4A24E"  # 琥珀左边框

    # — 背景
    BG      = "#F4F1EC"   # 暖沙
    CARD    = "#FFFFFF"
    C_HVR   = "#FDFCFA"
    BORDER  = "#E6E2DA"
    BDR_SFT = "#EFECE6"
    BDR_STR = "#D5CFC5"   # 更明显的边框（管理后台用）

    # — 填充（色号相近，微差区分）
    TINT   = "#F0EDE6"   # 比 BG 略深，用于知识库列表项
    TINT2  = "#EDEAE4"   # 更深一点

    # — 主色
    PRI     = "#0D7377"
    PRI_H   = "#0B5E61"
    PRI_L   = "#E8F4F4"

    # — 辅色
    GOLD    = "#D4A24E"
    GOLD_L  = "#FDF6EC"
    CORAL   = "#D96B63"
    CORAL_L = "#FDF0EE"
    SAGE    = "#5A9E8F"
    SAGE_L  = "#EDF5F2"

    # — 文字
    TXT     = "#1C2C3A"
    TXT_S   = "#5C6D7A"
    TXT_L   = "#9AABB5"
    WHT     = "#FFFFFF"

    # — 紧急度
    URG_H   = "#D96B63"
    URG_M   = "#D4A24E"
    URG_L   = "#5A9E8F"

    # — 特殊
    SHADOW  = "rgba(10,25,41,0.06)"


# ============================================================
#  全局样式表
# ============================================================
STYLESHEET = f"""

/* ===== 全局 ===== */
QMainWindow, QWidget {{
    background: {Color.BG};
    font-family: "Microsoft YaHei","PingFang SC","Segoe UI",sans-serif;
    font-size: 13px;
    color: {Color.TXT};
}}

/* ===== 侧边栏 ===== */
#sidebar {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 {Color.SB_TOP}, stop:1 {Color.SB_BOT});
    min-width: 200px;
    max-width: 200px;
    border-right: 1px solid rgba(0,0,0,0.12);
}}

/* 品牌区域 */
#brandLabel {{
    color: {Color.WHT};
    font-size: 16px;
    font-weight: bold;
    letter-spacing: 2px;
    background: transparent;
    padding: 0;
}}
#brandSub {{
    color: rgba(255,255,255,0.25);
    font-size: 9px;
    letter-spacing: 3px;
    text-transform: uppercase;
    background: transparent;
    padding: 0;
}}
#brandDivider {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(212,162,78,0), stop:0.3 rgba(212,162,78,0.4),
        stop:0.7 rgba(212,162,78,0.4), stop:1 rgba(212,162,78,0));
    max-height: 1px;
    min-height: 1px;
    border: none;
}}

/* 导航按钮 — 琥珀左边框指示器 */
QPushButton#navBtn {{
    background: transparent;
    color: {Color.SB_NAV};
    border: none;
    border-left: 3px solid transparent;
    border-radius: 0;
    padding: 10px 16px 10px 20px;
    text-align: left;
    font-size: 13px;
    font-weight: 400;
}}
QPushButton#navBtn:hover {{
    background: {Color.SB_HVR};
    color: rgba(255,255,255,0.75);
}}
QPushButton#navBtn:checked {{
    background: {Color.SB_ACT};
    color: {Color.WHT};
    font-weight: 600;
    border-left: 3px solid {Color.SB_BRD};
}}

/* 导航指示圆点 */
#navDot {{
    background: transparent;
    font-size: 6px;
    color: rgba(255,255,255,0.15);
    min-width: 8px;
    max-width: 8px;
    border: none;
}}
QPushButton#navBtn:checked + #navDot,
#navDot.active {{
    color: {Color.GOLD};
}}

/* 管理后台入口 */
#adminWrap {{
    background: rgba(212,162,78,0.08);
    border: 1px solid rgba(212,162,78,0.15);
    border-radius: 8px;
    margin: 2px 8px;
    padding: 1px;
}}
QPushButton#adminBtn {{
    background: transparent;
    color: rgba(255,255,255,0.35);
    border: none;
    border-radius: 6px;
    padding: 7px 14px;
    text-align: left;
    font-size: 11px;
    font-weight: 500;
}}
QPushButton#adminBtn:hover {{
    background: rgba(255,255,255,0.06);
    color: rgba(255,255,255,0.65);
}}
QPushButton#adminBtn:checked {{
    background: rgba(13,115,119,0.25);
    color: {Color.WHT};
    font-weight: 600;
}}

/* 版本号 */
#versionLabel {{
    color: rgba(255,255,255,0.15);
    font-size: 9px;
    background: transparent;
    padding-bottom: 4px;
}}

/* ===== 顶部脉冲条 ===== */
#pulseBar {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {Color.PRI}, stop:0.3 {Color.GOLD},
        stop:0.7 {Color.GOLD}, stop:1 {Color.PRI});
    max-height: 2px;
    min-height: 2px;
    border: none;
}}

/* ===== 卡片 ===== */
#card {{
    background: {Color.CARD};
    border-radius: 12px;
    border: 1px solid {Color.BORDER};
}}
#cardFlat {{
    background: {Color.CARD};
    border-radius: 12px;
    border: none;
}}
#cardSubtle {{
    background: {Color.CARD};
    border-radius: 12px;
    border: 1px solid {Color.BDR_SFT};
}}
#cardWarm {{
    background: {Color.PRI_L};
    border-radius: 12px;
    border: 1px solid {Color.BORDER};
}}
#cardTinted {{
    background: {Color.TINT};
    border-radius: 10px;
    border: 1px solid {Color.BORDER};
}}
#cardAdmin {{
    background: {Color.CARD};
    border-radius: 12px;
    border: 1.5px solid {Color.BDR_STR};
}}

/* ===== 页面标题 ===== */
#pageTitle {{
    font-size: 20px;
    font-weight: bold;
    color: {Color.TXT};
    letter-spacing: 0.5px;
    background: transparent;
    padding: 0;
}}
#pageSubtitle {{
    font-size: 11px;
    color: {Color.TXT_S};
    background: transparent;
    padding: 0;
    letter-spacing: 0.3px;
}}

/* ===== 按钮 — 浅色填充 + 深色文字 + 可见边框 ===== */
QPushButton#primaryBtn {{
    background: {Color.PRI_L};
    color: #085054;
    border: 1.5px solid {Color.PRI};
    border-radius: 8px;
    padding: 10px 28px;
    font-size: 14px;
    font-weight: 600;
    letter-spacing: 0.5px;
}}
QPushButton#primaryBtn:hover {{
    background: #D0EBEB;
}}
QPushButton#primaryBtn:pressed {{
    background: #B8DEDE;
}}
QPushButton#primaryBtn:disabled {{
    background: #E8E4DE;
    color: #B0B0B0;
    border: 1px solid #D5CFC5;
}}

QPushButton#goldBtn {{
    background: {Color.GOLD_L};
    color: #7A5E2A;
    border: 1.5px solid {Color.GOLD};
    border-radius: 8px;
    padding: 10px 28px;
    font-size: 14px;
    font-weight: 600;
}}
QPushButton#goldBtn:hover {{
    background: #F5E8CC;
}}
QPushButton#goldBtn:pressed {{
    background: #ECD9B3;
}}

QPushButton#successBtn {{
    background: {Color.SAGE_L};
    color: #3D7A6B;
    border: 1.5px solid {Color.SAGE};
    border-radius: 8px;
    padding: 10px 28px;
    font-size: 14px;
    font-weight: 600;
}}
QPushButton#successBtn:hover {{
    background: #D5EBE4;
}}
QPushButton#successBtn:pressed {{
    background: #C4E0D6;
}}

QPushButton#ghostBtn {{
    background: #EDEAE4;
    color: #0D5A5E;
    border: 1px solid #D5CFC5;
    border-radius: 6px;
    padding: 6px 16px;
    font-size: 11px;
    font-weight: 600;
}}
QPushButton#ghostBtn:hover {{
    background: #E2DDD6;
}}
QPushButton#ghostBtn:pressed {{
    background: #D5D0C8;
}}

QPushButton#dangerBtn {{
    background: {Color.CORAL_L};
    color: #B84D45;
    border: 1.5px solid {Color.CORAL};
    border-radius: 6px;
    padding: 5px 12px;
    font-size: 11px;
    font-weight: 600;
}}
QPushButton#dangerBtn:hover {{
    background: #FBE5E2;
}}
QPushButton#dangerBtn:pressed {{
    background: #F7D5D0;
}}

QPushButton#tagBtn {{
    background: {Color.PRI_L};
    color: #0D5A5E;
    border: 1px solid {Color.PRI};
    border-radius: 16px;
    padding: 4px 14px;
    font-size: 11px;
    font-weight: 500;
}}
QPushButton#tagBtn:hover {{
    background: #C8E0DF;
    color: #085054;
    border-color: #0B5E61;
}}

QPushButton#searchTabBtn {{
    background: {Color.CARD};
    color: {Color.TXT};
    border: 1px solid {Color.BORDER};
    border-radius: 6px;
    padding: 6px 16px;
    font-size: 11px;
    font-weight: 600;
}}
QPushButton#searchTabBtn:hover {{
    background: {Color.BG};
}}
QPushButton#searchTabBtn:checked {{
    background: {Color.PRI_L};
    color: #085054;
    border-color: {Color.PRI};
}}

/* ===== 标签切换（底部线） ===== */
QPushButton#tabBtn {{
    background: transparent;
    color: {Color.TXT_L};
    border: none;
    border-bottom: 2px solid transparent;
    padding: 7px 16px;
    font-size: 12px;
    font-weight: 500;
}}
QPushButton#tabBtn:hover {{
    color: {Color.PRI};
}}
QPushButton#tabBtn:checked {{
    color: {Color.PRI};
    font-weight: 700;
    border-bottom-color: {Color.GOLD};
}}

/* ===== 输入框 ===== */
QLineEdit, QTextEdit, QPlainTextEdit {{
    background: #FFFEFC;
    border: 1px solid {Color.BORDER};
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 13px;
    color: {Color.TXT};
}}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
    border-color: {Color.PRI};
    background: {Color.WHT};
}}
QLineEdit::placeholder, QTextEdit::placeholder, QPlainTextEdit::placeholder {{
    color: {Color.TXT_L};
}}

/* ===== 滚动条 ===== */
QScrollBar:vertical {{
    background: transparent;
    width: 4px;
    margin: 4px 0;
}}
QScrollBar::handle:vertical {{
    background: #D5CFC7;
    border-radius: 2px;
    min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{
    background: {Color.TXT_S};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}

/* ===== 表格 ===== */
QTableWidget {{
    background: {Color.CARD};
    border: 1px solid {Color.BORDER};
    border-radius: 8px;
    gridline-color: #EDEAE6;
    font-size: 12px;
    color: {Color.TXT};
    selection-background-color: {Color.PRI_L};
}}
QTableWidget::item {{
    padding: 6px 10px;
    border-bottom: 1px solid #EFECE8;
}}
QHeaderView::section {{
    background: {Color.BG};
    color: {Color.TXT_S};
    font-weight: 600;
    font-size: 11px;
    border: none;
    border-bottom: 1px solid {Color.BORDER};
    padding: 8px 10px;
}}

/* ===== 复选 / 单选 ===== */
QCheckBox {{
    spacing: 6px;
    font-size: 13px;
    color: {Color.TXT};
}}
QCheckBox::indicator {{
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid #CDC8C0;
}}
QCheckBox::indicator:hover {{
    border-color: {Color.PRI};
}}
QCheckBox::indicator:checked {{
    background: {Color.PRI};
    border-color: {Color.PRI};
}}

QRadioButton {{
    spacing: 6px;
    font-size: 13px;
    color: {Color.TXT};
}}
QRadioButton::indicator {{
    width: 18px;
    height: 18px;
    border-radius: 9px;
    border: 2px solid #CDC8C0;
}}
QRadioButton::indicator:hover {{
    border-color: {Color.PRI};
}}
QRadioButton::indicator:checked {{
    background: {Color.PRI};
    border-color: {Color.PRI};
}}

/* ===== 进度条 ===== */
QProgressBar {{
    border: none;
    border-radius: 6px;
    background: #EDEAE6;
    height: 18px;
    text-align: center;
    font-size: 10px;
    color: {Color.TXT};
    font-weight: 600;
}}
QProgressBar::chunk {{
    border-radius: 6px;
    border: none;
}}

/* ===== 消息 / 提示 / 下拉 ===== */
QMessageBox {{
    background: {Color.CARD};
}}
QMessageBox QLabel {{
    font-size: 13px;
    color: {Color.TXT};
    min-width: 200px;
}}
QToolTip {{
    background: {Color.TXT};
    color: {Color.BG};
    border: none;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 11px;
}}
QComboBox {{
    background: #FFFEFC;
    border: 1px solid {Color.BORDER};
    border-radius: 8px;
    padding: 7px 12px;
    font-size: 13px;
    color: {Color.TXT};
}}
QComboBox:focus {{
    border-color: {Color.PRI};
}}
QComboBox::drop-down {{
    border: none;
}}
"""

# ============================================================
#  紧急度配色工具
# ============================================================
URGENCY_COLORS = {
    "high":      (Color.URG_H,  Color.CORAL_L),
    "emergency": (Color.URG_H,  Color.CORAL_L),
    "warning":   (Color.URG_M,  Color.GOLD_L),
    "medium":    (Color.URG_M,  Color.GOLD_L),
    "low":       (Color.URG_L,  Color.SAGE_L),
    "normal":    (Color.URG_L,  Color.SAGE_L),
    "良好":      (Color.URG_L,  Color.SAGE_L),
    "正常":      (Color.URG_L,  Color.SAGE_L),
    "中":        (Color.URG_M,  Color.GOLD_L),
    "差":        (Color.URG_H,  Color.CORAL_L),
    "高":        (Color.URG_H,  Color.CORAL_L),
}
