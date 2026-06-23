"""
AI症状分析引擎 V2
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
基于加权推理 + 贝叶斯先验的混合引擎

V2 改进：
  - 子症状匹配修复：长度比校验（≥40%）防止假阳性
  - 负向症状推理：关键症状缺失时降权惩罚
  - 疾病先验概率：基于 prevalence 的贝叶斯调整
  - 组合急诊模式：多症状同时出现触发高级别警报
  - 结构化建议生成：紧急等级→科室→处理步骤→自我护理
  - 反馈感知权重：可接入 feedback 数据动态调整
"""

import math
from typing import List, Dict, Any, Tuple
from collections import Counter


class SymptomAnalyzer:
    # ── 疾病基础发病率（每10万人年） ──
    # 用于先验概率调整，缺失用默认值
    DEFAULT_PREVALENCE = {
        '普通感冒': 50000, '流行性感冒': 5000, '急性胃肠炎': 15000,
        '胃食管反流病': 8000, '慢性胃炎': 12000, '功能性消化不良': 10000,
        '高血压': 25000, '冠心病': 5000, '心律失常': 3000,
        '糖尿病': 10000, '甲状腺功能亢进': 200, '甲状腺功能减退': 500,
        '贫血': 8000, '缺铁性贫血': 6000, '哮喘': 3000,
        'COPD': 2000, '肺炎': 500, '支气管炎': 8000,
        '焦虑症': 5000, '抑郁症': 4000, '失眠症': 15000,
        '偏头痛': 8000, '紧张型头痛': 20000, '颈椎病': 15000,
        '腰椎间盘突出': 5000, '腰肌劳损': 12000, '骨关节炎': 8000,
        '类风湿关节炎': 300, '痛风': 1000, '湿疹': 5000,
        '荨麻疹': 3000, '过敏性鼻炎': 10000, '鼻窦炎': 3000,
        '尿路感染': 5000, '肾结石': 500, '肠易激综合征': 6000,
        '阑尾炎': 100, '胆囊炎': 500, '胰腺炎': 50,
        '胃溃疡': 1000, '心肌梗死': 100, '心力衰竭': 1000,
        '急性心肌梗死': 100, '脑卒中': 250, '肺结核': 50,
        '带状疱疹': 300, '肝硬化': 200, '淋巴瘤': 10,
    }

    # ── 组合急诊模式 ──
    EMERGENCY_COMBOS = [
        ({'胸痛', '胸闷', '心悸', '呼吸困难'}, 2,
         '心血管症状组合需警惕急性冠脉综合征，请立即就医'),
        ({'胸痛', '出汗', '恶心呕吐'}, 2,
         '胸痛伴大汗、恶心需高度警惕急性心肌梗死，请立即拨打120'),
        ({'头痛', '呕吐', '眩晕'}, 2,
         '头痛伴喷射性呕吐需警惕颅内高压'),
        ({'发热', '呼吸困难', '胸痛'}, 2,
         '发热+呼吸困难+胸痛需警惕重症肺炎或脓毒症'),
        ({'腹痛', '便血', '发热'}, 2,
         '腹痛+便血+发热需警惕急腹症，请立即就医'),
        ({'眩晕', '肢体麻木', '言语不清'}, 2,
         '突发眩晕+肢体麻木需高度警惕脑卒中，请立即就医'),
        ({'腰痛', '血尿', '发热'}, 2,
         '腰痛+血尿+发热需警惕急性肾盂肾炎或肾结石嵌顿'),
        ({'呼吸困难', '心悸', '水肿'}, 2,
         '呼吸困难+心悸+水肿需警惕急性心力衰竭'),
        ({'发热', '皮疹', '淋巴结肿大'}, 2,
         '发热+皮疹+淋巴结肿大需警惕感染性疾病或药物反应'),
        ({'头痛', '发热', '颈痛'}, 2,
         '头痛+发热+颈项僵硬需警惕脑膜炎'),
    ]

    # ── 急诊单症状映射 ──
    EMERGENCY_SYMPTOM_MAP = {
        '呼吸困难': '呼吸困难是急症信号，可能提示心肺功能异常',
        '胸痛': '胸痛需警惕心梗、肺栓塞等急症',
        '眩晕': '严重眩晕可能为脑卒中或前庭急症',
        '发热寒战': '反复寒战高热可能为败血症',
        '便血': '持续便血可能为消化道大出血',
        '视力模糊': '突然视力下降需立即眼科就诊',
        '血尿': '肉眼血尿需立即泌尿科检查',
        '喘息': '严重喘息可能为哮喘急性发作',
        '腹部肿块': '腹部包块可能为急腹症或肿瘤',
        '腹水': '腹水提示严重肝病或心衰',
        '手指发绀': '发绀提示严重缺氧',
    }

    def __init__(self, symptoms_data: Dict, diseases_data: List[Dict],
                 feedback_weights: Dict[str, float] = None):
        """
        Args:
            symptoms_data: 症状字典 (来自 symptoms.json)
            diseases_data: 疾病列表 (来自 diseases.json)
            feedback_weights: 可选的反馈权重 {disease_name: adjustment_factor}
        """
        self.symptoms_data = symptoms_data
        self.diseases_data = diseases_data
        self.feedback_weights = feedback_weights or {}
        self._build_weight_index()
        self._build_disease_index()

    def _build_weight_index(self):
        """建立症状特异性权重索引（IDF-like）V2"""
        symptom_freq = Counter()
        for disease in self.diseases_data:
            for s in disease.get('symptoms', []):
                clean = self._clean_name(s)
                symptom_freq[clean] += 1

        total = max(len(self.diseases_data), 1)
        self.symptom_weights = {}
        for symptom, count in symptom_freq.items():
            # 改进的IDF：使用对数平滑
            idf = math.log((total + 1) / (count + 1)) + 1
            self.symptom_weights[symptom] = idf

        self._symptom_freq = symptom_freq

    def _build_disease_index(self):
        """预计算每个疾病的归一化症状集合（去除括号内的子类型）"""
        self.disease_clean_symptoms = {}
        self.disease_key_symptoms = {}
        for disease in self.diseases_data:
            name = disease.get('name', '')
            clean_list = []
            for s in disease.get('symptoms', []):
                clean_list.append(self._clean_name(s))
            self.disease_clean_symptoms[name] = clean_list
            # 关键症状（诊断必需）
            key_symptoms = disease.get('key_symptoms', [])
            if not key_symptoms:
                # 如果没有显式 key_symptoms，前1-2个症状作为默认关键症状
                key_symptoms = clean_list[:min(2, max(1, len(clean_list) // 3))]
            self.disease_key_symptoms[name] = [self._clean_name(k) for k in key_symptoms]

    def _clean_name(self, name: str) -> str:
        """去除括号内容和首尾空格"""
        clean = name.split('（')[0].split('(')[0].strip()
        return clean

    def _get_weight(self, symptom: str) -> float:
        return self.symptom_weights.get(self._clean_name(symptom), 1.0)

    def _match_symptoms(self, disease_symptom: str, user_symptoms: List[str]) -> bool:
        """
        改进的子症状匹配 V2

        修复：添加长度比校验，防止 "痛" 匹配所有带 "痛" 的症状
        规则：短串长度 / 长串长度 >= 0.4

        Examples:
            "上腹痛".find("腹痛") → len("腹痛")/len("上腹痛") = 2/3 = 0.67 ✓
            "头痛".find("关节痛") → len("关节痛")/len("头痛") = 3/2 → 不匹配 ✓
            "发热寒战".find("发热") → len("发热")/len("发热寒战") = 2/4 = 0.5 ✓
        """
        ds_clean = self._clean_name(disease_symptom)
        for us in user_symptoms:
            us_clean = self._clean_name(us)
            if ds_clean == us_clean:
                return True
            # 子串匹配 + 长度比校验
            if ds_clean.find(us_clean) >= 0:
                if len(us_clean) / len(ds_clean) >= 0.4:
                    return True
            elif us_clean.find(ds_clean) >= 0:
                if len(ds_clean) / len(us_clean) >= 0.4:
                    return True
        return False

    def _get_prevalence(self, disease_name: str) -> float:
        """获取疾病基础发病率，未知疾病返回中位数默认值"""
        base = self.DEFAULT_PREVALENCE.get(disease_name)
        if base is not None:
            return base
        # 也检查 disease 数据中的 prevalence 字段
        for d in self.diseases_data:
            if d.get('name') == disease_name:
                prev = d.get('prevalence')
                if prev is not None:
                    return prev
                # 按严重度给默认值
                sev = d.get('severity', '中')
                return {'重': 100, '中': 1000, '轻': 5000}.get(sev, 1000)
        return 1000  # fallback

    def analyze(self, symptoms: List[str]) -> Dict[str, Any]:
        """
        综合分析 V2

        Args:
            symptoms: 用户选择的症状名列表

        Returns:
            {
                'possible_diseases': [...],  # 排名疾病列表
                'symptoms_detail': [...],     # 症状详情
                'total_score': int,
                'suggestion': str,            # 结构化建议
                'urgency_level': str,         # emergency / warning / normal
                'urgency_reason': str,
                'warning_symptoms': [...],
                'combo_alerts': [...],        # V2新增：组合警报
            }
        """
        if not symptoms:
            return {
                'possible_diseases': [], 'symptoms_detail': [],
                'total_score': 0, 'suggestion': '请选择至少一个症状以便分析',
                'urgency_level': 'normal', 'urgency_reason': '', 'warning_symptoms': [],
                'combo_alerts': [],
            }

        user_set = set(symptoms)
        has_high = False
        warning_symptoms = []
        symptoms_detail = []

        # ── 症状分类 ──
        for symptom in symptoms:
            info = self.symptoms_data.get(symptom, {})
            pri = info.get('priority', '低')
            if pri == '高':
                has_high = True
                warning_symptoms.append(symptom)
            symptoms_detail.append({
                'name': symptom,
                'description': info.get('description', ''),
                'severity': pri,
                'tips': info.get('tips', []),
                'warning': info.get('severity_warning', ''),
                'relief': info.get('relief', ''),
            })

        # ── 组合急诊检测 V2 ──
        combo_alerts = []
        for combo, threshold, message in self.EMERGENCY_COMBOS:
            matched_count = len(user_set & combo)
            if matched_count >= threshold:
                combo_alerts.append({
                    'message': message,
                    'matched': list(user_set & combo),
                    'severity': 'emergency',
                })

        # ── 加权疾病匹配 V2 ──
        disease_scores = []
        total_diseases = len(self.diseases_data)

        for disease in self.diseases_data:
            dis_name = disease.get('name', '')
            dis_symptoms = disease.get('symptoms', [])
            matched = []

            # 精确匹配 + 改进的子症状匹配
            for ds in dis_symptoms:
                ds_clean = self._clean_name(ds)
                if ds_clean in user_set:
                    if ds_clean not in matched:
                        matched.append(ds_clean)
                elif ds in user_set:
                    if ds not in matched:
                        matched.append(ds)
                else:
                    # 子症状匹配（带长度比校验）
                    if self._match_symptoms(ds, symptoms):
                        if ds_clean not in matched:
                            matched.append(ds_clean)

            if not matched:
                continue

            # ── 加权F1评分 ──
            w_score = sum(self._get_weight(s) for s in matched)
            max_w = max(sum(self._get_weight(self._clean_name(s)) for s in dis_symptoms), 1)
            precision = len(matched) / max(len(dis_symptoms), 1)
            w_precision = w_score / max_w
            recall = len(matched) / max(len(user_set), 1)

            f1 = (2 * precision * recall / (precision + recall)
                  ) if (precision + recall) > 0 else 0
            w_f1 = (2 * w_precision * recall / (w_precision + recall)
                    ) if (w_precision + recall) > 0 else 0

            # ── 负向症状惩罚 V2 ──
            # 检查关键症状是否缺失
            key_symptoms = self.disease_key_symptoms.get(dis_name, [])
            missing_key = [k for k in key_symptoms if k not in matched]
            key_penalty = 1.0
            if missing_key and len(key_symptoms) > 0:
                miss_ratio = len(missing_key) / len(key_symptoms)
                key_penalty = max(0.5, 1.0 - miss_ratio * 0.5)

            # ── 贝叶斯先验调整 V2 ──
            prevalence = self._get_prevalence(dis_name)
            # log-scale prior: 高发病率疾病获得小幅度boost
            log_prev = math.log(prevalence + 1)
            max_log = math.log(50001)  # 感冒约50000
            prior_factor = 0.85 + 0.15 * (log_prev / max_log)  # range: 0.85-1.0

            # ── 严重度修正 ──
            severity = disease.get('severity', '轻')
            sev_mult = {'重': 1.15, '中': 1.05, '轻': 0.95}.get(severity, 1.0)

            # ── 反馈权重调整 V2 ──
            fb_mult = self.feedback_weights.get(dis_name, 1.0)
            fb_mult = max(0.8, min(1.2, fb_mult))  # clamp to [0.8, 1.2]

            # ── 最终分数 ──
            final = (w_f1 * 0.75 + f1 * 0.25) * sev_mult * prior_factor * key_penalty * fb_mult

            # 急诊标记加分
            if disease.get('emergency', False):
                final *= 1.1

            disease_scores.append({
                'name': dis_name,
                'score': min(round(final * 100, 1), 100.0),
                'matched': list(matched),
                'total_symptoms': len(dis_symptoms),
                'matched_count': len(matched),
                'precision': round(precision * 100, 1),
                'recall': round(recall * 100, 1),
                'description': disease.get('description', ''),
                'cause': disease.get('cause', ''),
                'department': disease.get('department', ''),
                'severity': severity,
                'emergency': disease.get('emergency', False),
                'diagnosis': disease.get('diagnosis', []),
                'treatment': disease.get('treatment', []),
                'prevention': disease.get('prevention', []),
                'self_care': disease.get('self_care', ''),
                'prevalence': prevalence,
                'missing_key': missing_key,
            })

        disease_scores.sort(key=lambda x: x['score'], reverse=True)
        top = disease_scores[:8]

        # ── 结构化建议生成 V2 ──
        sug, urg = self._gen_suggestion(symptoms, top, has_high, combo_alerts)

        return {
            'possible_diseases': top,
            'symptoms_detail': symptoms_detail,
            'total_score': len(symptoms),
            'suggestion': sug,
            'urgency_level': urg['level'],
            'urgency_reason': urg['reason'],
            'warning_symptoms': warning_symptoms,
            'combo_alerts': combo_alerts,
        }

    def _gen_suggestion(self, symptoms: List[str],
                        diseases: List[Dict],
                        has_high: bool,
                        combo_alerts: List[Dict] = None) -> Tuple[str, Dict]:
        """
        生成就医建议 V3 — 自然语言、无 markdown 标题感、医生口吻
        返回纯文本段落，由前端负责排版呈现
        """
        urg = {'level': 'normal', 'reason': ''}

        # ── 优先级1：组合急诊 ──
        if combo_alerts:
            emerg_msgs = [a['message'] for a in combo_alerts]
            urg.update({
                'level': 'emergency',
                'reason': '；'.join(emerg_msgs),
            })
            lines = ['您目前的症状组合提示存在紧急情况，需要立即就医。']
            lines.extend(emerg_msgs)
            lines.append('请立即前往医院急诊科，或拨打 120。')
            return '\n'.join(lines), urg

        # ── 优先级2：单症状急诊 ──
        detected_emerg = []
        for s in symptoms:
            s_clean = self._clean_name(s)
            for es, msg in self.EMERGENCY_SYMPTOM_MAP.items():
                es_clean = self._clean_name(es)
                if s_clean == es_clean:
                    if msg not in detected_emerg:
                        detected_emerg.append(msg)
                elif es_clean.find(s_clean) >= 0:
                    parts = es_clean.replace('发热寒战', '发热+寒战').split('+')
                    all_present = all(
                        any(p in us for us in symptoms) for p in parts
                    )
                    if all_present and msg not in detected_emerg:
                        detected_emerg.append(msg)

        if detected_emerg or has_high:
            reason = '；'.join(detected_emerg) if detected_emerg else '存在高风险症状'
            urg.update({'level': 'emergency', 'reason': reason})
            lines = ['您的部分症状需要引起高度重视。']
            lines.append(reason)
            lines.append('请尽快前往医院急诊科就诊，或拨打 120。')
            if diseases and diseases[0].get('emergency'):
                lines.append(f'可能需要紧急排查：{diseases[0]["name"]}')
            return '\n'.join(lines), urg

        # ── 优先级3：无匹配 ──
        if not diseases:
            lines = [
                '您选择的症状目前未匹配到特定疾病，多数情况下这些属于常见的身体不适。',
                '建议注意休息，多饮温水，观察症状变化。',
                '如果症状持续加重或超过 3 天没有缓解，请及时到普通内科就诊。',
            ]
            return '\n'.join(lines), urg

        # ── 优先级4：正常分级建议 ──
        top = diseases[0]
        is_severe = top['severity'] in ('重', '中')

        urg.update({
            'level': 'warning' if is_severe else 'normal',
            'reason': f'最可能关联：{top["name"]}（匹配度 {top["score"]}%）',
        })

        lines = []

        # 主要发现 — 自然陈述
        main_line = f'根据您提供的 {len(symptoms)} 项症状，最可能的关联疾病是 {top["name"]}（匹配度 {top["score"]}%），属于 {top["department"]} 的诊疗范围。'
        lines.append(main_line)

        if len(diseases) >= 2:
            others = '、'.join(f'{d["name"]}（{d["score"]}%）' for d in diseases[1:4])
            lines.append(f'其他需要考虑的可能性：{others}。')

        # 自我护理
        if top.get('self_care'):
            lines.append('')
            lines.append(top['self_care'])

        # 就医指引
        if is_severe or top.get('emergency'):
            lines.append('')
            visit_line = f'由于该情况需要专业评估，建议前往 {top["department"]} 就诊。'
            if top.get('diagnosis'):
                visit_line += f'可能需要做的检查：{"、".join(top["diagnosis"][:3])}。'
            lines.append(visit_line)

        # 预防
        if top.get('prevention') and len(top['prevention']) > 0:
            lines.append('')
            lines.append(f'日常预防建议：{"；".join(top["prevention"][:3])}。')

        return '\n'.join(lines), urg

    def update_feedback_weights(self, new_weights: Dict[str, float]) -> None:
        """动态更新反馈权重（由外部 feedback 模块调用）"""
        self.feedback_weights.update(new_weights)
