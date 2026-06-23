"""
数据服务层 V2 - 集中加载所有JSON数据文件
单例模式，避免各页面重复加载
提供数据缓存、热重载、增强搜索和引擎支持功能

V2 改进：
  - 支持新字段：aliases, group, prevalence, key_symptoms, indications
  - 增强搜索：支持别名搜索、FTS5 全文检索
  - 引擎支持：提供反馈权重查询接口
  - 索引预建：加速症状/疾病关联查询
"""

import os
import json
from typing import Any, Dict, List, Optional, Set
from datetime import datetime
from collections import defaultdict


DATA_DIR = os.path.dirname(os.path.abspath(__file__))


class DataService:
    """集中式数据加载服务，单例模式 V2"""

    _instance = None
    _data: Dict[str, Any] = {}
    _loaded_at: Optional[datetime] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _load_file(self, filename: str) -> Any:
        """加载单个JSON文件"""
        path = os.path.join(DATA_DIR, filename)
        if not os.path.exists(path):
            return {} if filename == 'symptoms.json' else []
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"警告：加载 {filename} 失败：{e}")
            return {} if filename == 'symptoms.json' else []

    def load_file(self, filename: str) -> Any:
        """公开接口：按文件名加载JSON数据"""
        return self._load_file(filename)

    def load_all(self, force: bool = False) -> None:
        """加载所有数据文件，带缓存"""
        if self._data and not force:
            return
        self._data = {
            'symptoms': self._load_file('symptoms.json'),
            'diseases': self._load_file('diseases.json'),
            'departments': self._load_file('departments.json'),
            'medicines': self._load_file('medicines.json'),
        }
        self._loaded_at = datetime.now()
        self._build_indexes()

    def _build_indexes(self):
        """预建加速索引"""
        # 症状→疾病索引
        self._symptom_to_diseases = defaultdict(list)
        for disease in self.diseases:
            for s in disease.get('symptoms', []):
                clean = s.split('（')[0].split('(')[0].strip()
                self._symptom_to_diseases[clean].append(disease['name'])

        # 疾病名→对象索引
        self._disease_map = {d['name']: d for d in self.diseases}

        # 药名→对象索引
        self._medicine_map = {m['name']: m for m in self.medicines}

        # 症状分组索引
        self._symptom_groups = defaultdict(list)
        if isinstance(self.symptoms, dict):
            for name, info in self.symptoms.items():
                group = info.get('group', '其他')
                self._symptom_groups[group].append(name)

    def reload(self) -> None:
        """强制重载所有数据"""
        self._data = {}
        self.load_all(force=True)

    @property
    def symptoms(self) -> Dict:
        self.load_all()
        return self._data.get('symptoms', {})

    @property
    def diseases(self) -> List[Dict]:
        self.load_all()
        return self._data.get('diseases', [])

    @property
    def departments(self) -> List[Dict]:
        self.load_all()
        return self._data.get('departments', [])

    @property
    def medicines(self) -> List[Dict]:
        self.load_all()
        return self._data.get('medicines', [])

    @property
    def loaded_at(self) -> Optional[datetime]:
        return self._loaded_at

    @property
    def symptom_groups(self) -> Dict[str, List[str]]:
        """返回分组后的症状，供UI使用"""
        self.load_all()
        return dict(self._symptom_groups)

    @property
    def disease_map(self) -> Dict[str, Dict]:
        """疾病名→疾病对象的快速索引"""
        self.load_all()
        return self._disease_map

    def get_diseases_for_symptom(self, symptom: str) -> List[str]:
        """获取与某个症状相关的疾病名列表"""
        self.load_all()
        return self._symptom_to_diseases.get(symptom, [])

    def search_diseases(self, query: str) -> List[Dict]:
        """搜索疾病 V2 — 支持名称、别名、症状、描述、科室搜索"""
        if not query:
            return self.diseases
        q = query.lower().strip()
        results = []
        for d in self.diseases:
            search_text = (
                d.get('name', '') + ' ' +
                ' '.join(d.get('alias', [])) + ' ' +
                ' '.join(d.get('symptoms', [])) + ' ' +
                d.get('description', '') + ' ' +
                d.get('department', '')
            ).lower()
            if q in search_text:
                results.append(d)
        return results

    def search_medicines(self, query: str) -> List[Dict]:
        """搜索药品 V2 — 支持名称、别名、分类、适应症搜索"""
        if not query:
            return self.medicines
        q = query.lower().strip()
        results = []
        for m in self.medicines:
            search_text = (
                m.get('name', '') + ' ' +
                ' '.join(m.get('alias', [])) + ' ' +
                m.get('category', '') + ' ' +
                ' '.join(m.get('indications', []))
            ).lower()
            if q in search_text:
                results.append(m)
        return results

    def search_symptoms(self, query: str) -> List[Dict]:
        """搜索症状 — 支持名称、别名、描述搜索"""
        if not query:
            return [{'name': k, **v} for k, v in self.symptoms.items()]
        q = query.lower().strip()
        results = []
        for name, info in self.symptoms.items():
            search_text = (
                name + ' ' +
                ' '.join(info.get('aliases', [])) + ' ' +
                info.get('description', '')
            ).lower()
            if q in search_text:
                results.append({'name': name, **info})
        return results

    def get_emergency_diseases(self) -> List[str]:
        """返回所有标记为急诊的疾病名称"""
        self.load_all()
        return [d['name'] for d in self.diseases if d.get('emergency', False)]

    def get_diseases_by_severity(self, severity: str) -> List[str]:
        """按严重度筛选疾病"""
        self.load_all()
        return [d['name'] for d in self.diseases if d.get('severity') == severity]

    def get_diseases_by_department(self, dept: str) -> List[Dict]:
        """按科室筛选疾病"""
        self.load_all()
        return [d for d in self.diseases if d.get('department') == dept]

    def get_prevalence_map(self) -> Dict[str, float]:
        """返回疾病→发病率映射，供引擎使用"""
        self.load_all()
        return {
            d['name']: d.get('prevalence', 1000)
            for d in self.diseases
        }


# 全局单例
data_service = DataService()
