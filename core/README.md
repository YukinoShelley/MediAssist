# 📊 数据管理模块

> 本模块负责所有数据的持久化存储和加载，包括 SQLite 数据库和 JSON 知识库。

## 📂 文件清单

| 文件 | 功能 |
|------|------|
| `database.py` | SQLite 数据库模块 — 建表、CRUD、统计查询 |
| `data_service.py` | 数据加载服务（单例模式） — 集中加载 JSON 数据、缓存、热重载 |
| `departments.json` | 科室数据（27 个科室） |
| `diseases.json` | 疾病百科（50 种疾病，含症状/治疗/预防） |
| `medicines.json` | 药品数据（20 种常用药品） |
| `symptoms.json` | 症状数据（82 种症状，含分组/优先级/急诊指征） |

## 🗄️ 数据库说明

- **引擎**：SQLite（本地文件 `medical_system.db`，自动在此目录创建）
- **表结构**：
  - `consultations` — 导诊记录
  - `symptom_analyses` — 症状分析记录
  - `assessment_results` — 健康自测结果
  - `search_logs` — 搜索日志
  - `feedback` — 用户反馈
- **管理员密码**：可通过 `admin_config.json` 配置

## 🔄 数据流

```
JSON 文件 ──→ data_service（单例缓存）──→ 各页面/引擎
                              ↕
                    database.py（SQLite）──→ 持久化历史记录
```
