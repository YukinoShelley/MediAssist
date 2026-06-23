"""
上下文推理引擎 V1
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
从症状组合中隐式推断用户画像和病程特征，无需额外的UI输入。

特性：
  - 隐式画像推断：从症状推断可能的年龄/性别倾向
  - 病程推断：从症状组合判断急/慢性倾向
  - 季节关联：根据当前月份调整疾病季节权重
  - 症状协同模式：识别多症状的协同诊断价值
"""

from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime


class ContextEngine:
    # ── 症状→人口学暗示映射 ──
    # (症状组合, 推断类型, 置信度, 影响的疾病列表)
    DEMOGRAPHIC_CLUES = [
        # 女性倾向
        ({'月经不调', '白带异常', '痛经', '乳房胀痛'}, 'female_adult', 0.9,
         ['多囊卵巢综合征', '子宫内膜异位症', '盆腔炎', '乳腺增生', '经前综合征']),
        ({'更年期综合征'}, 'female_midage', 0.95,
         ['更年期综合征', '骨质疏松', '甲状腺功能减退']),
        # 男性倾向
        ({'排尿困难'}, 'male_adult', 0.7,
         ['前列腺增生', '前列腺炎', '膀胱过度活动症']),
        # 老年倾向
        ({'记忆力减退', '关节痛', '听力下降'}, 'elderly', 0.6,
         ['骨关节炎', '阿尔茨海默病', '老年性耳聋', '白内障', '高血压', '冠心病']),
        ({'听力下降', '视力模糊', '失眠'}, 'elderly', 0.5,
         ['老年性耳聋', '白内障', '失眠症']),
        # 儿童/青少年倾向
        ({'发热', '皮疹', '咽痛'}, 'child', 0.4,
         ['猩红热', '手足口病', '麻疹', '水痘']),
        # 久坐办公族
        ({'颈痛', '腰痛', '肩痛', '眼干'}, 'office_worker', 0.5,
         ['颈椎病', '腰肌劳损', '干眼症', '肩周炎']),
    ]

    # ── 病程推断模式 ──
    # (特征, 急性权重, 慢性权重)
    COURSE_PATTERNS = {
        '突发': (0.9, 0.1),
        '剧烈': (0.8, 0.1),
        '急': (0.8, 0.2),
        '持续': (0.2, 0.8),
        '长期': (0.1, 0.9),
        '反复': (0.3, 0.8),
        '经常': (0.2, 0.8),
        '一直': (0.1, 0.9),
        '逐渐': (0.3, 0.7),
    }

    # ── 季节性权重调整 ──
    # (月份范围, 高发疾病, 权重倍率)
    SEASONAL_PATTERNS = [
        ((11, 12, 1, 2), 'winter', 1.2, [
            '流行性感冒', '普通感冒', '肺炎', '支气管炎', 'COPD',
            '哮喘', '冻疮', '季节性情感障碍',
        ]),
        ((3, 4, 5), 'spring', 1.15, [
            '过敏性鼻炎', '哮喘', '湿疹', '荨麻疹', '花粉症',
            '上呼吸道感染', '水痘',
        ]),
        ((6, 7, 8), 'summer', 1.2, [
            '急性胃肠炎', '食物中毒', '中暑', '尿路感染',
            '手足口病', '蚊虫叮咬', '真菌感染',
        ]),
        ((9, 10), 'autumn', 1.1, [
            '流行性感冒', '普通感冒', '过敏性鼻炎', '腹泻',
        ]),
    ]

    def __init__(self):
        self.current_month = datetime.now().month

    def infer_demographics(self, symptoms: List[str]) -> Dict[str, Any]:
        """
        从症状推断隐式人口学信息

        Returns:
            {
                'profiles': [{'type': str, 'confidence': float}],
                'boosted_diseases': [str],  # 应加权疾病列表
                'boost_factor': float,       # 权重倍率
            }
        """
        symptom_set = set(symptoms)
        profiles = []
        boosted_diseases = []

        for clue_symptoms, profile_type, confidence, diseases in self.DEMOGRAPHIC_CLUES:
            match_count = len(symptom_set & clue_symptoms)
            if match_count >= max(1, len(clue_symptoms) // 2):  # 至少匹配一半
                adjusted_conf = confidence * (match_count / len(clue_symptoms))
                profiles.append({
                    'type': profile_type,
                    'confidence': round(adjusted_conf, 2),
                    'matched_clues': list(symptom_set & clue_symptoms),
                })
                boosted_diseases.extend(diseases)

        # 去重
        seen = set()
        unique_diseases = []
        for d in boosted_diseases:
            if d not in seen:
                seen.add(d)
                unique_diseases.append(d)

        boost_factor = 1.0 + min(0.2, len(profiles) * 0.05)

        return {
            'profiles': profiles,
            'boosted_diseases': unique_diseases,
            'boost_factor': round(boost_factor, 3),
        }

    def infer_course(self, symptoms: List[str],
                     severity_info: List[Dict] = None) -> Dict[str, Any]:
        """
        推断疾病急/慢性倾向

        基于：
        1. 症状严重度等级（高→急性）
        2. 症状组合特征
        3. 症状描述中的关键词

        Returns:
            {
                'likely_course': 'acute' | 'chronic' | 'uncertain',
                'acute_score': float,   # 0-1
                'chronic_score': float, # 0-1
            }
        """
        acute_score = 0.5
        chronic_score = 0.5

        # 从严重度信息推断
        if severity_info:
            high_count = sum(
                1 for s in severity_info if s.get('severity') == '高'
            )
            if high_count >= 2:
                acute_score += 0.3
                chronic_score -= 0.3
            elif high_count == 1:
                acute_score += 0.15
                chronic_score -= 0.15

        # 从症状名中的关键词推断
        symptom_text = ' '.join(symptoms)
        for keyword, (a_w, c_w) in self.COURSE_PATTERNS.items():
            if keyword in symptom_text:
                acute_score = acute_score * 0.5 + a_w * 0.5
                chronic_score = chronic_score * 0.5 + c_w * 0.5

        # 从症状组合推断
        acute_symptoms = {'发热寒战', '胸痛', '呼吸困难', '眩晕', '便血',
                          '血尿', '喘息', '恶心呕吐'}
        chronic_symptoms = {'乏力', '疲劳', '失眠', '记忆力减退', '消瘦',
                            '关节痛', '食欲不振', '情绪低落', '便秘'}

        acute_in = len(set(symptoms) & acute_symptoms)
        chronic_in = len(set(symptoms) & chronic_symptoms)

        if acute_in > chronic_in:
            acute_score += 0.1
        elif chronic_in > acute_in:
            chronic_score += 0.1

        # 归一化
        total = acute_score + chronic_score
        acute_score /= total
        chronic_score /= total

        if acute_score > 0.65:
            course = 'acute'
        elif chronic_score > 0.65:
            course = 'chronic'
        else:
            course = 'uncertain'

        return {
            'likely_course': course,
            'acute_score': round(acute_score, 2),
            'chronic_score': round(chronic_score, 2),
        }

    def get_seasonal_boost(self) -> Dict[str, float]:
        """
        根据当前月份返回疾病季节性权重调整

        Returns:
            {disease_name: boost_multiplier}
        """
        boosts = {}
        for months, season, factor, diseases in self.SEASONAL_PATTERNS:
            if self.current_month in months:
                for disease in diseases:
                    boosts[disease] = factor
        return boosts

    def analyze_symptom_synergy(self, symptoms: List[str]) -> List[Dict[str, Any]]:
        """
        分析症状间的协同诊断价值

        识别常见症状组合模式，返回增强的诊断提示

        Returns:
            [{'pattern': str, 'symptoms': [...], 'suggestion': str, 'confidence': float}]
        """
        symptom_set = set(symptoms)
        synergies = []

        # 经典症状组合模式
        PATTERNS = [
            ({'发热', '咳嗽', '咳痰'}, '呼吸道感染三联征',
             '典型呼吸道感染表现，建议呼吸内科就诊', 0.8),
            ({'胸痛', '心悸', '呼吸困难'}, '心血管三联征',
             '需排查冠心病、心衰等心血管疾病', 0.75),
            ({'腹痛', '恶心呕吐', '腹泻'}, '急性胃肠炎三联征',
             '典型急性胃肠炎表现', 0.85),
            ({'头痛', '恶心呕吐', '畏光'}, '偏头痛三联征',
             '典型偏头痛发作表现', 0.8),
            ({'尿频尿急', '尿痛', '腰痛'}, '泌尿系感染三联征',
             '需排查肾盂肾炎等上尿路感染', 0.75),
            ({'关节痛', '皮疹', '发热'}, '风湿免疫三联征',
             '需排查风湿热、系统性红斑狼疮等', 0.65),
            ({'乏力', '消瘦', '盗汗'}, '消耗性三联征',
             '需排查结核病、肿瘤等消耗性疾病', 0.7),
            ({'失眠', '焦虑', '心悸'}, '焦虑-失眠循环',
             '心理因素可能加重躯体症状', 0.7),
            ({'头晕', '耳鸣', '失眠'}, '神经衰弱三联征',
             '多与压力、焦虑相关，建议身心科评估', 0.65),
            ({'反酸', '烧心', '咽痛'}, '胃食管反流三联征',
             '典型GERD表现，建议消化内科就诊', 0.8),
        ]

        for pattern_symptoms, name, suggestion, confidence in PATTERNS:
            matched = symptom_set & pattern_symptoms
            if len(matched) >= max(2, len(pattern_symptoms) - 1):
                synergies.append({
                    'pattern': name,
                    'symptoms': list(matched),
                    'missing': list(pattern_symptoms - symptom_set),
                    'suggestion': suggestion,
                    'confidence': round(confidence * len(matched) / len(pattern_symptoms), 2),
                })

        synergies.sort(key=lambda x: x['confidence'], reverse=True)
        return synergies

    def get_contextual_adjustments(
        self, symptoms: List[str],
        severity_info: List[Dict] = None
    ) -> Dict[str, Any]:
        """
        综合上下文分析入口 - 返回所有调整因子

        Returns:
            {
                'demographic_boost': {disease: factor},
                'course_inference': {...},
                'seasonal_boost': {disease: factor},
                'synergies': [...],
                'composite_boost': {disease: factor},  # 综合调整
            }
        """
        demo = self.infer_demographics(symptoms)
        course = self.infer_course(symptoms, severity_info)
        seasonal = self.get_seasonal_boost()
        synergies = self.analyze_symptom_synergy(symptoms)

        # 综合调整：合并所有boost
        composite = {}
        all_diseases = set()

        # 收集所有需要调整的疾病
        for d in demo.get('boosted_diseases', []):
            all_diseases.add(d)
        for d in seasonal:
            all_diseases.add(d)

        for disease in all_diseases:
            factor = 1.0
            if disease in demo.get('boosted_diseases', []):
                factor *= demo.get('boost_factor', 1.0)
            if disease in seasonal:
                factor *= seasonal[disease]
            # 病程倾向仅作为信息参考，不直接修改所有疾病权重
            # （疾病级别的急/慢性分类在 symptom_analyzer 中通过 severity/prevalence 处理）
            composite[disease] = round(factor, 3)

        return {
            'demographic_boost': {
                d: demo.get('boost_factor', 1.0)
                for d in demo.get('boosted_diseases', [])
            },
            'course_inference': course,
            'seasonal_boost': seasonal,
            'synergies': synergies,
            'composite_boost': composite,
        }
