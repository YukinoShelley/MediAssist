# 🖥️ 图形界面模块

> 本模块包含所有 PyQt6 界面组件，采用「医境」设计语言。

## 📂 文件清单

### 核心组件

| 文件 | 功能 |
|------|------|
| `main_window.py` | 主窗口 — 侧边栏导航 + 顶部脉冲条动画 |
| `styles.py` | 全局样式表（色彩令牌 + Qt StyleSheet） |
| `widgets.py` | 共享 UI 组件库（卡片、按钮、标签工厂等） |

### 页面（`pages/`）

| 文件 | 功能 |
|------|------|
| `home_page.py` | 首页仪表盘 — 快捷导航入口 |
| `triage_page.py` | 智能导诊页面 — 输入症状→推荐科室 |
| `symptom_page.py` | 症状分析页面 — 多症状选择→疾病推理 |
| `knowledge_page.py` | 知识库页面 — 疾病/药品/科室全文检索 |
| `assessment_page.py` | 健康自测页面 — 感冒/睡眠/压力问卷 |
| `history_page.py` | 使用记录页面 — 历史查询与统计 |
| `admin_login.py` | 管理员登录弹窗 |
| `admin_panel.py` | 管理后台面板 — CRUD + CSV 导出 |

## 🎨 设计语言

- **配色**：暖沙色背景 + 墨绿主色 + 琥珀金点缀
- **签名元素**：顶部脉冲条（琥珀金↔墨绿渐变动画）
- **排版**：Microsoft YaHei / PingFang SC

## 🧩 组件复用

`widgets.py` 提供了大量可复用组件，各页面通过工厂函数一致调用：

```python
from gui.widgets import btn, label, PageHeader, InfoCard
```
