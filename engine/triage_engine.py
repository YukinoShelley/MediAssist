"""
智能导诊推理引擎 V2
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
V2 改进：
  - F1加权评分替代纯精度（引入召回率 + IDF特异性）
  - 别名扩展 46→200+，覆盖更多口语化表达
  - 否定词检测（"没有发烧" → 排除发烧）
  - 组合急诊模式（胸痛+大汗→心梗警报）
  - 统一急诊症状集（与 symptom_analyzer 一致）
  - 模糊匹配（编辑距离容错）
"""

from typing import List, Dict, Any, Optional
from collections import Counter
import re


class TriageEngine:
    # ── 别名映射表 V2（扩展至 200+ 条） ──
    SYMPTOM_ALIASES: Dict[str, str] = {
        # ── 全身症状 ──
        '发烧': '发热', '烧': '发热', '体温高': '发热', '体温升高': '发热',
        '高烧': '发热', '低烧': '发热', '发烫': '发热', '热': '发热',
        '头晕头痛': '头痛', '头疼': '头痛', '脑袋疼': '头痛', '偏头疼': '头痛',
        '头部胀痛': '头痛', '太阳穴疼': '头痛', '后脑勺疼': '头痛',
        '没精神': '乏力', '浑身没劲': '乏力', '没力气': '乏力', '无力': '乏力',
        '嗜睡': '乏力', '不想动': '乏力', '精神差': '乏力', '身体虚': '乏力',
        '累': '疲劳', '疲乏': '疲劳', '疲惫': '疲劳', '困': '疲劳',
        '困倦': '疲劳', '精力不足': '疲劳', '身心俱疲': '疲劳',
        '夜里出汗': '盗汗', '晚上出汗': '盗汗', '睡着出汗': '盗汗', '出虚汗': '盗汗',
        '出汗多': '多汗', '爱出汗': '多汗', '容易出汗': '多汗', '总出汗': '多汗',
        '瘦了': '消瘦', '变瘦': '消瘦', '体重下降': '消瘦', '掉秤': '消瘦',
        '体重减轻': '消瘦', '人瘦了': '消瘦',

        # ── 消化系统 ──
        '肚子疼': '腹痛', '胃疼': '腹痛', '腹部疼痛': '腹痛', '小腹疼': '腹痛',
        '肚子痛': '腹痛', '上腹痛': '腹痛', '下腹痛': '腹痛', '胃痛': '腹痛',
        '拉肚子': '腹泻', '拉稀': '腹泻', '水样便': '腹泻', '跑肚': '腹泻',
        '闹肚子': '腹泻', '窜稀': '腹泻', '稀便': '腹泻', '大便稀': '腹泻',
        '想吐': '恶心呕吐', '呕吐': '恶心呕吐', '反胃': '恶心呕吐', '干呕': '恶心呕吐',
        '恶心': '恶心呕吐', '想呕': '恶心呕吐', '作呕': '恶心呕吐', '吐': '恶心呕吐',
        '反酸水': '反酸', '胃酸': '反酸', '吐酸水': '反酸', '泛酸': '反酸',
        '胃胀': '腹胀', '肚子胀': '腹胀', '胀气': '腹胀', '腹部胀满': '腹胀',
        '撑': '腹胀', '气胀': '腹胀', '肚子鼓': '腹胀',
        '没胃口': '食欲不振', '吃不下': '食欲不振', '不想吃': '食欲不振',
        '厌食': '食欲不振', '食量减少': '食欲不振', '吃不多': '食欲不振',
        '大便出血': '便血', '拉血': '便血', '便中带血': '便血', '黑便': '便血',
        '柏油便': '便血', '便里有血': '便血', '拉黑便': '便血',
        '不排便': '便秘', '拉不出': '便秘', '排便困难': '便秘',
        '大便干结': '便秘', '好几天没拉': '便秘', '便干': '便秘',
        '打嗝': '嗳气', '嗝气': '嗳气', '胃气上逆': '嗳气',
        '烧心': '烧心', '胸口烧': '烧心', '反流': '烧心',
        '嘴里苦': '口苦', '口中有苦味': '口苦', '味苦': '口苦',
        '口腔破': '口腔溃疡', '嘴里起泡': '口腔溃疡', '口疮': '口腔溃疡',
        '烂嘴': '口腔溃疡', '舌头疼': '口腔溃疡',

        # ── 呼吸系统 ──
        '喘不上气': '呼吸困难', '气短': '呼吸困难', '呼吸不畅': '呼吸困难',
        '气促': '呼吸困难', '憋气': '呼吸困难', '上不来气': '呼吸困难',
        '呼吸费力': '呼吸困难', '气不够用': '呼吸困难', '气紧': '呼吸困难',
        '嗓子疼': '咽痛', '嗓子干': '咽痛', '喉咙痛': '咽痛', '嗓子不舒服': '咽痛',
        '嗓子肿': '咽痛', '喉咙干': '咽痛', '吞咽痛': '咽痛', '喉痛': '咽痛',
        '鼻子堵': '鼻塞流涕', '流鼻涕': '鼻塞流涕', '鼻塞': '鼻塞流涕',
        '鼻不通气': '鼻塞流涕', '鼻子不通': '鼻塞流涕', '清涕': '鼻塞流涕',
        '有痰': '咳痰', '痰多': '咳痰', '黄痰': '咳痰', '白痰': '咳痰',
        '干咳': '咳嗽', '咳': '咳嗽', '总咳': '咳嗽', '咳个不停': '咳嗽',
        '喘': '喘息', '气喘': '喘息', '吼喘': '喘息', '呼吸有声': '喘息',

        # ── 心血管 ──
        '心慌': '心悸', '心跳': '心悸', '心跳快': '心悸', '心跳过速': '心悸',
        '心突突跳': '心悸', '心里发慌': '心悸', '心跳不齐': '心悸', '心跳乱': '心悸',
        '胸口疼': '胸痛', '心口疼': '胸痛', '心前区疼痛': '胸痛', '前胸痛': '胸痛',
        '胸疼': '胸痛', '压榨感': '胸痛', '胸口闷': '胸闷',
        '心口闷': '胸闷', '胸发闷': '胸闷', '呼吸闷': '胸闷',
        '手凉': '手脚冰凉', '脚凉': '手脚冰凉', '末梢冷': '手脚冰凉',
        '腿肿': '下肢水肿', '脚肿': '下肢水肿', '腿部水肿': '下肢水肿', '小腿肿': '下肢水肿',
        '手指紫': '手指发绀', '指甲发紫': '手指发绀', '嘴唇紫': '手指发绀',
        '全身肿': '水肿', '浮肿': '水肿', '脸肿': '水肿', '眼皮肿': '眼睑浮肿',

        # ── 神经系统 ──
        '睡不好': '失眠', '睡不着': '失眠', '入睡难': '入睡困难', '躺下睡不着': '入睡困难',
        '翻来覆去': '入睡困难', '晚上醒': '失眠', '早醒': '失眠', '睡眠差': '失眠',
        '记性差': '记忆力减退', '忘事': '记忆力减退', '健忘': '记忆力减退',
        '总忘事': '记忆力减退', '记不住': '记忆力减退',
        '手麻': '肢体麻木', '脚麻': '肢体麻木', '腿麻': '肢体麻木',
        '麻木': '肢体麻木', '发麻': '肢体麻木', '胳膊麻': '肢体麻木',
        '抽筋': '抽筋', '腿抽筋': '抽筋', '痉挛': '抽筋', '肌肉痉挛': '抽筋',
        '总困': '嗜睡', '白天困': '嗜睡', '睡不醒': '嗜睡', '老想睡': '嗜睡',
        '天旋地转': '眩晕', '转圈感': '眩晕', '旋转': '眩晕',

        # ── 骨骼肌肉 ──
        '腰疼': '腰痛', '腰酸': '腰痛', '腰不舒服': '腰痛', '腰背痛': '腰痛',
        '膝盖疼': '关节痛', '关节疼': '关节痛', '肘关节痛': '关节痛',
        '骨头疼': '关节痛', '腕关节痛': '关节痛',
        '肩膀疼': '肩痛', '肩疼': '肩痛', '膀子疼': '肩痛', '抬不起来': '肩痛',
        '脖子疼': '颈痛', '颈椎疼': '颈痛', '落枕': '颈痛', '脖子僵': '颈痛',
        '后背疼': '肩背痛', '背疼': '肩背痛', '背痛': '肩背痛',
        '肌肉疼': '肌肉酸痛', '浑身酸': '肌肉酸痛', '身体酸': '肌肉酸痛',
        '全身疼': '肌肉酸痛', '肌肉痛': '肌肉酸痛',

        # ── 五官 ──
        '眼红': '视力模糊', '看不清': '视力模糊', '视物模糊': '视力模糊',
        '眼花': '视力模糊', '视力下降': '视力模糊', '看东西模糊': '视力模糊',
        '眼睛疼': '眼痛', '眼胀': '眼痛', '眼部疼痛': '眼痛',
        '眼涩': '眼干', '眼干涩': '眼干', '干眼': '眼干', '眼睛干': '眼干',
        '怕光': '畏光', '刺眼': '畏光', '见光难受': '畏光',
        '耳朵响': '耳鸣', '耳朵嗡嗡': '耳鸣', '脑鸣': '耳鸣', '耳内有声': '耳鸣',
        '耳朵疼': '耳痛', '耳疼': '耳痛', '耳内痛': '耳痛',
        '听不清': '听力下降', '耳背': '听力下降', '听力差': '听力下降',
        '声音哑': '声音嘶哑', '哑嗓子': '声音嘶哑', '失声': '声音嘶哑',
        '嗓子哑': '声音嘶哑', '说话费劲': '声音嘶哑',
        '打呼': '打鼾', '打呼噜': '打鼾', '鼾声': '打鼾',

        # ── 泌尿系统 ──
        '尿频': '尿频尿急', '尿急': '尿频尿急', '老想上厕所': '尿频尿急',
        '总想小便': '尿频尿急', '尿多': '尿频尿急',
        '尿疼': '尿痛', '排尿痛': '尿痛', '小便痛': '尿痛', '尿道灼热': '尿痛',
        '尿血': '血尿', '小便带血': '血尿', '尿液发红': '血尿',
        '漏尿': '尿失禁', '憋不住尿': '尿失禁', '尿裤子': '尿失禁',
        '夜尿多': '尿频尿急', '起夜多': '尿频尿急',

        # ── 皮肤 ──
        '痒': '皮肤瘙痒', '身上痒': '皮肤瘙痒', '全身痒': '皮肤瘙痒',
        '皮肤痒': '皮肤瘙痒', '发痒': '皮肤瘙痒',
        '身上起疹子': '皮疹', '起疙瘩': '皮疹', '起红点': '皮疹',
        '长痘': '皮疹', '红斑': '皮疹', '起疹': '皮疹',
        '掉头发': '脱发', '秃': '脱发', '发量少': '脱发', '脱发严重': '脱发',
        '皮肤干': '皮肤干燥', '起皮': '皮肤干燥', '脱屑': '皮肤干燥', '干裂': '皮肤干燥',
        '瘀青': '皮肤瘀斑', '紫癜': '皮肤瘀斑', '出血点': '皮肤瘀斑', '淤血': '皮肤瘀斑',

        # ── 精神心理 ──
        '心焦': '焦虑', '坐立不安': '焦虑', '烦躁': '焦虑',
        '心里不踏实': '焦虑', '担忧': '焦虑', '紧张': '紧张不安',
        '不高兴': '情绪低落', '难过': '情绪低落', '悲伤': '情绪低落',
        '抑郁': '情绪低落', '丧': '情绪低落', '提不起劲': '情绪低落',
        '心情差': '情绪低落', '不开心': '情绪低落', '空虚': '情绪低落',
        '情绪不稳': '情绪波动', '大喜大悲': '情绪波动', '喜怒无常': '情绪波动',

        # ── 妇科 ──
        '月经不准': '月经不调', '月经推迟': '月经不调', '月经提前': '月经不调',
        '经期不规律': '月经不调', '大姨妈不准': '月经不调', '月经紊乱': '月经不调',
        '白带多': '白带异常', '白带有味': '白带异常', '分泌物异常': '白带异常',
        '下体痒': '白带异常',
        '经期肚子疼': '痛经', '大姨妈痛': '痛经', '例假痛': '痛经',
        '乳房痛': '乳房胀痛', '胸胀': '乳房胀痛', '乳腺胀痛': '乳房胀痛',

        # ── 其他 ──
        '脖子肿块': '淋巴结肿大', '淋巴结大': '淋巴结肿大', '颈部有包': '淋巴结肿大',
        '脸白': '面色苍白', '苍白': '面色苍白', '脸无血色': '面色苍白',
        '喝水多': '多饮多尿', '老喝水': '多饮多尿', '口渴': '多饮多尿',
        '能吃': '食欲亢进', '总饿': '食欲亢进', '食量大': '食欲亢进',
        '体重增加': '体重增加', '发胖': '体重增加', '增重': '体重增加',
        '肚子有包': '腹部肿块', '摸到硬块': '腹部肿块', '腹内有物': '腹部肿块',
        '腹胀有水': '腹水', '肚子大': '腹水', '蛙状腹': '腹水',
        '午后烧': '午后低热', '下午发热': '午后低热', '傍晚发热': '午后低热',
    }

    # ── 急诊指征症状（统一版，与 symptom_analyzer 对齐） ──
    EMERGENCY_SYMPTOMS = frozenset([
        '呼吸困难', '胸痛', '便血', '视力模糊', '眩晕',
        '发热寒战', '意识丧失', '大出血', '严重外伤', '中毒',
        '喘息', '血尿', '腹部肿块', '手指发绀', '腹水',
        '突发剧烈胸痛', '咳血', '呕血',
    ])

    # ── 组合急诊模式（多症状同时出现触发急诊） ──
    EMERGENCY_COMBOS = [
        # (症状组合, 阈值, 警报信息)
        ({'胸痛', '胸闷', '心悸'}, 2, '胸痛+胸闷组合需警惕急性冠脉综合征'),
        ({'胸痛', '出汗', '恶心呕吐'}, 2, '胸痛伴大汗恶心需警惕急性心肌梗死'),
        ({'头痛', '呕吐', '视力模糊'}, 2, '头痛伴呕吐视力模糊需警惕颅内高压'),
        ({'发热', '呼吸困难', '胸痛'}, 2, '发热+呼吸困难+胸痛需警惕重症肺炎'),
        ({'腹痛', '便血', '发热'}, 2, '腹痛+便血+发热需警惕急腹症'),
        ({'头痛', '眩晕', '肢体麻木'}, 2, '突发头晕肢体麻木需警惕脑卒中'),
        ({'腰痛', '血尿', '尿痛'}, 2, '腰痛+血尿需警惕肾结石嵌顿'),
        ({'发热', '皮疹', '关节痛'}, 2, '发热皮疹关节痛需警惕风湿热'),
        ({'心悸', '胸痛', '呼吸困难'}, 2, '心血管三联征需紧急排查'),
        ({'腹痛', '呕吐', '停止排便'}, 2, '腹痛呕吐停止排便需警惕肠梗阻'),
    ]

    # ── 否定前缀词 ──
    NEGATION_PREFIXES = ['没有', '不是', '从未', '排除', '不', '无', '未', '非']

    def __init__(self, departments, symptoms_data):
        self.departments = departments
        self.symptoms_data = symptoms_data
        self._build_index()
        self._build_alias_lookup()
        self._build_idf_weights()
        self._build_negation_patterns()

    def _build_index(self):
        """建立症状→科室快速索引 + 科室症状集合"""
        self.symptom_to_dept = {}
        self.dept_symptoms = {}
        for dept in self.departments:
            dept_name = dept['name']
            dept_symptoms = set(dept.get('common_symptoms', []))
            self.dept_symptoms[dept_name] = dept_symptoms
            for symptom in dept_symptoms:
                if symptom not in self.symptom_to_dept:
                    self.symptom_to_dept[symptom] = []
                self.symptom_to_dept[symptom].append(dept_name)

    def _build_alias_lookup(self):
        """按长度倒序排列别名，长别名优先匹配"""
        self._sorted_aliases = sorted(
            self.SYMPTOM_ALIASES.items(), key=lambda x: -len(x[0])
        )

    def _build_idf_weights(self):
        """为症状建立IDF-like特异性权重（与symptom_analyzer一致的逻辑）"""
        dept_count = max(len(self.departments), 1)
        symptom_freq = Counter()
        for dept in self.departments:
            for s in dept.get('common_symptoms', []):
                symptom_freq[s] += 1

        self.idf_weights = {}
        for symptom, count in symptom_freq.items():
            rarity = max(1, dept_count - count + 1) / dept_count
            self.idf_weights[symptom] = 1.0 + rarity * 2.0

    def _build_negation_patterns(self):
        """构建否定词+已知症状/别名的精确匹配正则"""
        all_terms = set(self.symptoms_data.keys())
        all_terms.update(self.SYMPTOM_ALIASES.keys())
        # 按长度倒序排列，长词优先
        sorted_terms = sorted(all_terms, key=len, reverse=True)
        # 构建 OR 模式：否定前缀 + (症状1|症状2|...)
        terms_pattern = '|'.join(re.escape(t) for t in sorted_terms if len(t) >= 2)
        self.negation_re = re.compile(
            rf'({"|".join(self.NEGATION_PREFIXES)})({terms_pattern})'
        )

    def _detect_negations(self, text: str) -> List[str]:
        """检测被否定的症状：匹配 '否定词+症状名' 模式"""
        excluded = []
        # 分句以避免跨越从句边界
        clauses = re.split(r'[，,。！!？?\s]|但是|而且|还有|不过|只是|可是|然而|但|也|还|然后|所以|因为|因此',
                          text)
        for clause in clauses:
            clause = clause.strip()
            if not clause:
                continue
            for match in self.negation_re.finditer(clause):
                candidate = match.group(2)  # 症状名部分
                if candidate in self.symptoms_data:
                    if candidate not in excluded:
                        excluded.append(candidate)
                elif candidate in self.SYMPTOM_ALIASES:
                    std = self.SYMPTOM_ALIASES[candidate]
                    if std not in excluded:
                        excluded.append(std)
        return excluded

    def _fuzzy_match(self, text: str, target: str, max_dist: int = 1) -> bool:
        """编辑距离≤max_dist时视为匹配（处理打字错误）"""
        if abs(len(text) - len(target)) > max_dist:
            return False
        # 简单编辑距离
        m, n = len(text), len(target)
        if m == 0:
            return n <= max_dist
        if n == 0:
            return m <= max_dist

        # 优化：只计算对角线附近的编辑距离
        dp = list(range(n + 1))
        for i in range(1, m + 1):
            prev = dp[0]
            dp[0] = i
            for j in range(1, n + 1):
                temp = dp[j]
                if text[i - 1] == target[j - 1]:
                    dp[j] = prev
                else:
                    dp[j] = 1 + min(prev, dp[j], dp[j - 1])
                prev = temp
            if min(dp) > max_dist:
                return False
        return dp[n] <= max_dist

    def extract_symptoms(self, text: str) -> List[str]:
        """
        从用户描述中提取症状关键词 V2

        V2改进：
        - 先检测否定词，排除被否定的症状
        - 长别名优先匹配，避免 "头晕头痛" 被 "头痛" 先截胡
        - 模糊匹配容错（编辑距离≤1）
        - 被否定的症状存入 self._last_excluded 供上游查询

        返回: found_symptoms (List[str])
        """
        if not text:
            self._last_excluded = []
            return []

        # Step 1: 检测否定
        excluded = self._detect_negations(text)
        self._last_excluded = excluded

        found = []
        matched_positions = set()  # 记录已匹配的文本位置，避免重复

        # Step 2: 长别名优先匹配（200+条）
        for alias, standard in self._sorted_aliases:
            idx = text.find(alias)
            while idx != -1:
                start, end = idx, idx + len(alias)
                # 检查是否与已匹配区域重叠
                if not any(max(start, ms) < min(end, me)
                          for ms, me in matched_positions):
                    if standard not in found and standard not in excluded:
                        found.append(standard)
                    matched_positions.add((start, end))
                idx = text.find(alias, end)

        # Step 3: 直接匹配症状名
        for symptom in self.symptoms_data:
            idx = text.find(symptom)
            while idx != -1:
                start, end = idx, idx + len(symptom)
                if not any(max(start, ms) < min(end, me)
                          for ms, me in matched_positions):
                    if symptom not in found and symptom not in excluded:
                        found.append(symptom)
                    matched_positions.add((start, end))
                idx = text.find(symptom, end)

        # Step 4: 模糊匹配（处理少量打字错误）
        if not found and len(text) >= 3:
            for symptom in self.symptoms_data:
                if len(symptom) >= 3 and symptom not in found and symptom not in excluded:
                    if self._fuzzy_match(text, symptom):
                        found.append(symptom)
                        break

        return found

    def get_excluded_symptoms(self) -> List[str]:
        """返回上次 extract_symptoms 中被否定的症状列表"""
        return getattr(self, '_last_excluded', [])

    def triage(self, symptoms: List[str]) -> List[Dict[str, Any]]:
        """
        根据症状列表推荐就诊科室 V2

        V2改进：
        - F1评分替代表纯精度：balance precision and recall
        - IDF权重加权：罕见症状对应科室获得更高特异性加分
        - 组合急诊检测

        返回: [{'department': 科室名, 'score': 分数, 'matched_symptoms': [],
                'is_emergency': bool, 'precision': float, 'recall': float}]
        """
        if not symptoms:
            return []

        # 急诊检测
        has_emergency = any(s in self.EMERGENCY_SYMPTOMS for s in symptoms)
        # 组合急诊检测
        combo_emergency = False
        combo_msg = ''
        symptom_set = set(symptoms)
        for combo, threshold, message in self.EMERGENCY_COMBOS:
            if len(symptom_set & combo) >= threshold:
                combo_emergency = True
                combo_msg = message
                break

        is_emergency = has_emergency or combo_emergency

        dept_scores = []

        for dept in self.departments:
            dept_name = dept['name']
            dept_symptom_set = self.dept_symptoms.get(dept_name, set())
            matched = []

            # 匹配症状（精确匹配 + 别名匹配）
            for symptom in symptoms:
                if symptom in dept_symptom_set:
                    matched.append(symptom)
                elif symptom in self.symptoms_data:
                    # 检查症状关联的科室
                    dept_list = self.symptoms_data[symptom].get('departments', [])
                    if dept_name in dept_list and symptom not in matched:
                        matched.append(symptom)

            if not matched:
                continue

            # ── F1加权评分 V2 ──
            total_dept = max(len(dept_symptom_set), 1)
            total_user = max(len(symptoms), 1)

            # 加权 precision（IDF加权匹配症状 / IDF加权科室总症状）
            w_matched = sum(self.idf_weights.get(s, 1.0) for s in matched)
            w_total = sum(self.idf_weights.get(s, 1.0) for s in dept_symptom_set)

            precision = len(matched) / total_dept
            w_precision = w_matched / max(w_total, 1)
            recall = len(matched) / total_user

            # F1（未加权）
            f1 = (2 * precision * recall / (precision + recall)
                  ) if (precision + recall) > 0 else 0
            # 加权F1
            w_f1 = (2 * w_precision * recall / (w_precision + recall)
                    ) if (w_precision + recall) > 0 else 0

            # 最终分数：80%加权F1 + 20%未加权F1（与symptom_analyzer一致）
            final_score = w_f1 * 0.8 + f1 * 0.2

            # 急诊科加分
            if dept.get('is_emergency', False) and is_emergency:
                final_score *= 1.05

            dept_scores.append({
                'department': dept_name,
                'score': min(round(final_score * 100, 1), 100.0),
                'matched_symptoms': matched,
                'is_emergency': is_emergency,
                'precision': round(precision * 100, 1),
                'recall': round(recall * 100, 1),
                'combo_emergency_msg': combo_msg if combo_emergency else '',
            })

        dept_scores.sort(key=lambda x: x['score'], reverse=True)
        return dept_scores

    def get_severity_assessment(self, symptoms: List[str]) -> Dict[str, Any]:
        """
        评估症状严重程度 V2

        V2改进：
        - 考虑组合急诊模式
        - 更细致的严重度分级
        """
        high_count = 0
        emergency_keywords_found = []

        for symptom in symptoms:
            info = self.symptoms_data.get(symptom, {})
            if info.get('priority') == '高':
                high_count += 1
            warning = info.get('severity_warning', '')
            if any(kw in warning for kw in ('立即', '120', '拨打')):
                high_count += 1
                emergency_keywords_found.append(symptom)

        # 检查组合急诊
        combo_hit = False
        combo_msg = ''
        symptom_set = set(symptoms)
        for combo, threshold, message in self.EMERGENCY_COMBOS:
            if len(symptom_set & combo) >= threshold:
                combo_hit = True
                combo_msg = message
                high_count += 1
                break

        needs_emergency = high_count >= 1

        if needs_emergency:
            reasons = []
            if emergency_keywords_found:
                reasons.append(f'高风险症状：{"、".join(emergency_keywords_found)}')
            if combo_hit:
                reasons.append(combo_msg)
            message = '⚠️ 您的部分症状需要引起高度重视，建议尽快就医！\n' + '\n'.join(reasons)
        else:
            message = '根据目前信息，症状较常见，可预约门诊就诊'

        return {
            'high_priority_count': high_count,
            'needs_emergency': needs_emergency,
            'message': message,
            'combo_alert': combo_msg if combo_hit else '',
        }
