"""
数据库模块 V2 - SQLite
存储咨询记录、自测结果、使用历史
V2 新增：FTS5全文搜索、反馈统计、聚合视图、引擎可用的反馈权重
"""

import os, sqlite3, json
from contextlib import contextmanager
from typing import List, Dict, Any, Tuple, Optional

DB_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(DB_DIR, 'medical_system.db')

ADMIN_CONFIG_PATH = os.path.join(DB_DIR, 'admin_config.json')
ADMIN_PASSWORD = "admin123"
if os.path.exists(ADMIN_CONFIG_PATH):
    try:
        with open(ADMIN_CONFIG_PATH, 'r', encoding='utf-8') as f:
            cfg = json.load(f)
            if 'password' in cfg:
                ADMIN_PASSWORD = cfg['password']
    except Exception:
        pass


@contextmanager
def get_db():
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA cache_size=-8000")
    conn.execute("PRAGMA synchronous=NORMAL")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        c = conn.cursor()
        c.execute("CREATE TABLE IF NOT EXISTS consultations (id INTEGER PRIMARY KEY AUTOINCREMENT, symptoms_text TEXT NOT NULL, symptoms_found TEXT, recommendations TEXT, severity_info TEXT, feedback INTEGER DEFAULT 0, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
        c.execute("CREATE TABLE IF NOT EXISTS symptom_analyses (id INTEGER PRIMARY KEY AUTOINCREMENT, symptoms TEXT NOT NULL, possible_diseases TEXT, suggestion TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
        c.execute("CREATE TABLE IF NOT EXISTS assessment_results (id INTEGER PRIMARY KEY AUTOINCREMENT, assessment_id TEXT NOT NULL, assessment_title TEXT NOT NULL, answers TEXT NOT NULL, total_score INTEGER NOT NULL, max_score INTEGER NOT NULL, level TEXT NOT NULL, suggestion TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
        c.execute("CREATE TABLE IF NOT EXISTS search_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, query TEXT NOT NULL, search_type TEXT NOT NULL, result_count INTEGER DEFAULT 0, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
        c.execute("CREATE TABLE IF NOT EXISTS feedback (id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT, feedback_type TEXT NOT NULL, content TEXT, rating INTEGER, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
        for tbl in ['consultations','symptom_analyses','assessment_results','search_logs']:
            c.execute(f"CREATE INDEX IF NOT EXISTS idx_{tbl}_created ON {tbl}(created_at DESC)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_search_logs_type ON search_logs(search_type)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_assessment_results_id ON assessment_results(assessment_id)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_feedback_type ON feedback(feedback_type)")

        # V2: FTS5 全文搜索表
        c.execute("CREATE VIRTUAL TABLE IF NOT EXISTS kb_fts USING fts5(content, source_type, source_id, tokenize='unicode61')")

        # V2: 诊断日志表（记录引擎推理细节，便于调优）
        c.execute("""CREATE TABLE IF NOT EXISTS diagnostic_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            engine TEXT NOT NULL,
            input_summary TEXT,
            results_summary TEXT,
            confidence REAL,
            processing_ms INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")
        c.execute("CREATE INDEX IF NOT EXISTS idx_diag_created ON diagnostic_log(created_at DESC)")


TABLES = {
    "consultations":      {"label":"导诊记录","json_fields":["symptoms_found","recommendations","severity_info"]},
    "symptom_analyses":   {"label":"症状分析","json_fields":["symptoms","possible_diseases"]},
    "assessment_results": {"label":"健康自测","json_fields":["answers"]},
    "search_logs":        {"label":"搜索记录","json_fields":[]},
    "feedback":           {"label":"用户反馈","json_fields":[]},
    "diagnostic_log":     {"label":"诊断日志","json_fields":[]},
}
VALID_TABLES = frozenset(TABLES.keys())


def _get(table, limit=20):
    with get_db() as conn:
        return [dict(r) for r in conn.execute(f"SELECT * FROM {table} ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()]

def _get_all(table, page=1, per_page=50):
    offset = (page - 1) * per_page
    with get_db() as conn:
        total = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        rows = conn.execute(f"SELECT * FROM {table} ORDER BY created_at DESC LIMIT ? OFFSET ?", (per_page, offset)).fetchall()
        return [dict(r) for r in rows], total

def _delete(table, rid):
    with get_db() as conn:
        conn.execute(f"DELETE FROM {table} WHERE id=?", (rid,))
    return True


# ── Consultation CRUD ──

def save_consultation(text, symptoms, recommendations, severity):
    with get_db() as conn:
        cur = conn.execute("INSERT INTO consultations (symptoms_text,symptoms_found,recommendations,severity_info) VALUES (?,?,?,?)",
            (text, json.dumps(symptoms, ensure_ascii=False), json.dumps(recommendations, ensure_ascii=False), json.dumps(severity, ensure_ascii=False)))
        return cur.lastrowid

def get_consultations(limit=20):
    rows = _get("consultations", limit)
    for r in rows:
        for f in TABLES["consultations"]["json_fields"]:
            if isinstance(r.get(f), str):
                try: r[f] = json.loads(r[f])
                except: pass
    return rows

def update_consultation_feedback(cid, fb):
    with get_db() as conn:
        conn.execute("UPDATE consultations SET feedback=? WHERE id=?", (fb, cid))

def get_all_consultations(page=1, per_page=50): return _get_all("consultations", page, per_page)
def delete_consultation(rid): return _delete("consultations", rid)


# ── Symptom Analysis CRUD ──

def save_symptom_analysis(symptoms, diseases, suggestion):
    with get_db() as conn:
        cur = conn.execute("INSERT INTO symptom_analyses (symptoms,possible_diseases,suggestion) VALUES (?,?,?)",
            (json.dumps(symptoms, ensure_ascii=False), json.dumps(diseases, ensure_ascii=False), suggestion))
        return cur.lastrowid

def get_symptom_analyses(limit=20):
    rows = _get("symptom_analyses", limit)
    for r in rows:
        for f in TABLES["symptom_analyses"]["json_fields"]:
            if isinstance(r.get(f), str):
                try: r[f] = json.loads(r[f])
                except: pass
    return rows

def get_all_symptom_analyses(page=1, per_page=50): return _get_all("symptom_analyses", page, per_page)
def delete_symptom_analysis(rid): return _delete("symptom_analyses", rid)


# ── Assessment CRUD ──

def save_assessment_result(aid, title, answers, total, max_score, level, suggestion):
    with get_db() as conn:
        cur = conn.execute("INSERT INTO assessment_results (assessment_id,assessment_title,answers,total_score,max_score,level,suggestion) VALUES (?,?,?,?,?,?,?)",
            (aid, title, json.dumps(answers, ensure_ascii=False), total, max_score, level, suggestion))
        return cur.lastrowid

def get_assessment_results(limit=20):
    rows = _get("assessment_results", limit)
    for r in rows:
        if isinstance(r.get('answers'), str):
            try: r['answers'] = json.loads(r['answers'])
            except: pass
    return rows

def get_all_assessment_results(page=1, per_page=50): return _get_all("assessment_results", page, per_page)
def delete_assessment_result(rid): return _delete("assessment_results", rid)


# ── Search Log CRUD ──

def save_search_log(query, stype, count):
    with get_db() as conn:
        conn.execute("INSERT INTO search_logs (query,search_type,result_count) VALUES (?,?,?)", (query, stype, count))

def get_search_logs(limit=20):
    return _get("search_logs", limit)

def get_all_search_logs(page=1, per_page=50): return _get_all("search_logs", page, per_page)
def delete_search_log(rid): return _delete("search_logs", rid)


# ── V2: Diagnostic Log ──

def save_diagnostic_log(engine: str, input_summary: str, results_summary: str, confidence: float, processing_ms: int = 0):
    with get_db() as conn:
        conn.execute(
            "INSERT INTO diagnostic_log (engine, input_summary, results_summary, confidence, processing_ms) VALUES (?,?,?,?,?)",
            (engine, input_summary, results_summary, confidence, processing_ms))


# ── V2: FTS5 全文搜索 ──

def rebuild_kb_fts(diseases: List[Dict], medicines: List[Dict], symptoms: Dict):
    """重建知识库全文搜索索引（启动时或数据更新后调用）"""
    with get_db() as conn:
        conn.execute("DELETE FROM kb_fts")
        for d in diseases:
            content = f"{d.get('name','')} {' '.join(d.get('alias',[]))} {' '.join(d.get('symptoms',[]))} {d.get('description','')} {d.get('department','')}"
            conn.execute("INSERT INTO kb_fts (content, source_type, source_id) VALUES (?,?,?)",
                        (content, 'disease', d.get('id', d.get('name', ''))))
        for m in medicines:
            content = f"{m.get('name','')} {' '.join(m.get('alias',[]))} {m.get('category','')} {' '.join(m.get('indications',[]))} {m.get('description','')}"
            conn.execute("INSERT INTO kb_fts (content, source_type, source_id) VALUES (?,?,?)",
                        (content, 'medicine', m.get('id', m.get('name', ''))))
        for name, info in symptoms.items():
            content = f"{name} {' '.join(info.get('aliases',[]))} {info.get('description','')}"
            conn.execute("INSERT INTO kb_fts (content, source_type, source_id) VALUES (?,?,?)",
                        (content, 'symptom', info.get('id', name)))

def fts_search(query: str, source_type: str = None, limit: int = 20) -> List[Dict]:
    """FTS5 全文搜索"""
    with get_db() as conn:
        if source_type:
            rows = conn.execute(
                "SELECT source_type, source_id, snippet(kb_fts, 0, '<b>', '</b>', '...', 40) as snippet FROM kb_fts WHERE kb_fts MATCH ? AND source_type=? LIMIT ?",
                (query, source_type, limit)
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT source_type, source_id, snippet(kb_fts, 0, '<b>', '</b>', '...', 40) as snippet FROM kb_fts WHERE kb_fts MATCH ? LIMIT ?",
                (query, limit)
            ).fetchall()
        return [dict(r) for r in rows]


# ── V2: 反馈统计（供引擎使用） ──

def get_feedback_weights() -> Dict[str, float]:
    """
    从用户反馈中计算疾病推荐准确率权重

    返回: {disease_name: adjustment_factor}
      - >1.0: 正面反馈多，应提升权重
      - <1.0: 负面反馈多，应降低权重
      - =1.0: 无反馈或中性

    此函数供 SymptomAnalyzer 初始化时调用，实现反馈闭环
    """
    with get_db() as conn:
        # 统计每种疾病被推荐后的用户反馈
        rows = conn.execute("""
            SELECT possible_diseases, suggestion FROM symptom_analyses
            WHERE created_at > datetime('now', '-90 days')
        """).fetchall()

    from collections import defaultdict
    disease_feedback = defaultdict(lambda: {'positive': 0, 'negative': 0, 'total': 0})
    disease_appearances = defaultdict(int)

    for row in rows:
        try:
            diseases = json.loads(row['possible_diseases']) if isinstance(row['possible_diseases'], str) else row['possible_diseases']
        except Exception:
            continue
        if not isinstance(diseases, list):
            continue
        for d in diseases[:3]:  # top-3 only
            name = d.get('name', '') if isinstance(d, dict) else str(d)
            if name:
                disease_appearances[name] += 1

    # 从 consultations 获取显式反馈
    with get_db() as conn:
        rows = conn.execute("""
            SELECT recommendations, feedback FROM consultations
            WHERE feedback != 0 AND created_at > datetime('now', '-90 days')
        """).fetchall()

    for row in rows:
        try:
            recs = json.loads(row['recommendations']) if isinstance(row['recommendations'], str) else row['recommendations']
        except Exception:
            continue
        fb = row['feedback']  # 1 = helpful, -1 = not helpful
        if isinstance(recs, list) and recs:
            top_dept = recs[0].get('department', '') if isinstance(recs[0], dict) else ''
            if top_dept:
                if fb > 0:
                    disease_feedback[top_dept]['positive'] += 1
                else:
                    disease_feedback[top_dept]['negative'] += 1
                disease_feedback[top_dept]['total'] += 1

    weights = {}
    for name, fb in disease_feedback.items():
        if fb['total'] >= 3:  # 至少3条反馈才调整
            ratio = fb['positive'] / max(fb['total'], 1)
            # ratio > 0.6 → boost; ratio < 0.4 → penalty
            if ratio >= 0.8:
                weights[name] = 1.15
            elif ratio >= 0.6:
                weights[name] = 1.05
            elif ratio <= 0.2:
                weights[name] = 0.85
            elif ratio <= 0.4:
                weights[name] = 0.95
            else:
                weights[name] = 1.0

    return weights


# ── Stats & Analytics V2 ──

def get_stats():
    with get_db() as conn:
        counts = {}
        for tbl in ["consultations","symptom_analyses","assessment_results","search_logs"]:
            counts[tbl] = conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
        row = conn.execute("SELECT created_at FROM consultations ORDER BY created_at DESC LIMIT 1").fetchone()
        return {**counts, "last_use": row[0] if row else None}

def get_all_table_stats():
    with get_db() as conn:
        stats = {}
        for tbl, cfg in TABLES.items():
            try:
                stats[tbl] = {"count": conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0], "label": cfg["label"]}
            except Exception:
                stats[tbl] = {"count": 0, "label": cfg["label"]}
        # 反馈统计
        stats["consultations"]["with_feedback"] = conn.execute("SELECT COUNT(*) FROM consultations WHERE feedback>0").fetchone()[0]
        avg = conn.execute("SELECT AVG(feedback) FROM consultations WHERE feedback>0").fetchone()[0]
        stats["consultations"]["avg_feedback"] = round(avg, 1) if avg else 0
    return stats

def get_popular_symptoms(limit: int = 10) -> List[Dict]:
    """V2: 热门症状排行（基于历史分析）"""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT symptoms FROM symptom_analyses ORDER BY created_at DESC LIMIT 500"
        ).fetchall()

    from collections import Counter
    counter = Counter()
    for row in rows:
        try:
            symptoms = json.loads(row['symptoms']) if isinstance(row['symptoms'], str) else row['symptoms']
            if isinstance(symptoms, list):
                for s in symptoms:
                    counter[s] += 1
        except Exception:
            pass

    return [{'symptom': s, 'count': c} for s, c in counter.most_common(limit)]

def get_top_diseases(limit: int = 10) -> List[Dict]:
    """V2: 高频匹配疾病排行"""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT possible_diseases FROM symptom_analyses ORDER BY created_at DESC LIMIT 500"
        ).fetchall()

    from collections import Counter
    counter = Counter()
    for row in rows:
        try:
            diseases = json.loads(row['possible_diseases']) if isinstance(row['possible_diseases'], str) else row['possible_diseases']
            if isinstance(diseases, list):
                for d in diseases[:5]:
                    name = d.get('name', '') if isinstance(d, dict) else str(d)
                    if name:
                        counter[name] += 1
        except Exception:
            pass

    return [{'disease': d, 'count': c} for d, c in counter.most_common(limit)]


# ── Admin ──

def verify_admin(pwd):
    return pwd == ADMIN_PASSWORD

def clear_table(name):
    if name not in VALID_TABLES: return False
    with get_db() as conn:
        conn.execute(f"DELETE FROM {name}")
    return True
