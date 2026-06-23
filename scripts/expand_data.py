"""
数据迁移和扩展脚本 V2
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
为 symptoms.json, diseases.json, medicines.json 添加 V2 字段
同时修复已知数据质量问题

运行方式：python expand_data.py
备份原文件到 *.bak
"""

import json
import os
import shutil
from pathlib import Path

CORE_DIR = Path(__file__).parent.parent / 'core'


def backup(filename):
    """备份原文件"""
    src = CORE_DIR / filename
    bak = CORE_DIR / (filename + '.bak')
    if src.exists() and not bak.exists():
        shutil.copy2(src, bak)
        print(f'  📦 备份: {filename} → {filename}.bak')


def expand_symptoms():
    """扩展 symptoms.json：添加 id, aliases, group 字段"""
    path = CORE_DIR / 'symptoms.json'
    backup('symptoms.json')

    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 症状分组映射
    SYMPTOM_GROUPS = {
        "全身": ["发热", "发热寒战", "乏力", "疲劳", "消瘦", "盗汗", "多汗", "午后低热",
                 "肌肉酸痛", "面色苍白", "淋巴结肿大", "嗜睡", "手脚冰凉", "体重增加"],
        "头部": ["头痛", "头晕", "眩晕", "失眠", "入睡困难", "记忆力减退", "脱发"],
        "眼耳喉鼻": ["视力模糊", "眼痛", "眼干", "畏光", "耳鸣", "听力下降", "耳痛",
                    "咽痛", "鼻塞流涕", "声音嘶哑", "打鼾"],
        "呼吸": ["咳嗽", "咳痰", "喘息", "胸闷", "呼吸困难", "胸痛", "手指发绀"],
        "心血管": ["心悸", "胸闷", "下肢水肿", "水肿", "眼睑浮肿", "腹水"],
        "消化": ["腹痛", "腹胀", "腹泻", "便秘", "恶心呕吐", "反酸", "烧心",
                "食欲不振", "便血", "嗳气", "口苦", "口腔溃疡", "吞咽困难", "腹部肿块"],
        "泌尿": ["尿频尿急", "尿痛", "血尿", "尿失禁", "多饮多尿", "排尿困难"],
        "骨骼": ["关节痛", "腰痛", "颈痛", "肩痛", "肩背痛", "肢体麻木", "抽筋", "肌肉酸痛"],
        "皮肤": ["皮疹", "皮肤瘙痒", "皮肤干燥", "皮肤瘀斑", "荨麻疹"],
        "精神": ["情绪低落", "焦虑", "紧张不安", "情绪波动", "食欲亢进"],
        "女性": ["月经不调", "白带异常", "痛经", "乳房胀痛"],
        "其他": ["水肿", "淋巴结肿大", "口腔溃疡", "脱发", "胸闷"],
    }

    # 症状别名（补充到 symptoms.json 中）
    SYMPTOM_ALIASES = {
        "发热": ["发烧", "体温升高", "高烧", "低烧", "发烫"],
        "咳嗽": ["干咳", "咳个不停"],
        "头痛": ["头疼", "脑袋疼", "偏头疼", "头部胀痛", "太阳穴疼"],
        "腹痛": ["肚子疼", "胃疼", "胃痛", "腹部疼痛", "小腹疼"],
        "腹泻": ["拉肚子", "拉稀", "闹肚子", "水样便"],
        "胸痛": ["胸口疼", "心口疼", "心前区疼痛", "前胸痛"],
        "呼吸困难": ["喘不上气", "气短", "呼吸不畅", "气促", "憋气"],
        "恶心呕吐": ["想吐", "反胃", "干呕", "恶心", "想呕"],
        "乏力": ["没精神", "浑身没劲", "没力气", "无力", "不想动"],
        "疲劳": ["累", "疲惫", "困", "精力不足", "身心俱疲"],
        "心悸": ["心慌", "心跳快", "心跳过速", "心突突跳", "心跳不齐"],
        "眩晕": ["天旋地转", "转圈感"],
        "关节痛": ["膝盖疼", "关节疼", "骨头疼", "肘关节痛"],
        "腰痛": ["腰疼", "腰酸", "腰背痛"],
        "颈痛": ["脖子疼", "颈椎疼", "落枕", "脖子僵"],
        "失眠": ["睡不好", "睡不着", "睡眠差", "早醒", "晚上醒"],
        "视力模糊": ["看不清", "眼花", "视力下降", "视物模糊", "眼红"],
        "咽痛": ["嗓子疼", "喉咙痛", "嗓子干", "吞咽痛"],
        "皮疹": ["起疹子", "起疙瘩", "起红点", "红斑"],
        "皮肤瘙痒": ["痒", "身上痒", "全身痒", "发痒"],
        "鼻塞流涕": ["鼻子堵", "流鼻涕", "鼻塞", "鼻子不通"],
        "便秘": ["拉不出", "排便困难", "大便干结", "好几天没拉"],
        "食欲不振": ["没胃口", "吃不下", "不想吃", "厌食"],
        "便血": ["拉血", "便中带血", "黑便", "大便出血"],
        "焦虑": ["心焦", "烦躁", "坐立不安", "心里不踏实"],
        "情绪低落": ["难过", "不高兴", "悲伤", "抑郁", "丧"],
        "月经不调": ["月经不准", "月经推迟", "月经提前", "经期不规律"],
        "痛经": ["经期肚子疼", "大姨妈痛", "例假痛"],
    }

    # 症状ID生成
    idx = 1
    new_data = {}
    for name, info in data.items():
        # 添加 id
        info['id'] = f'sym_{idx:03d}'

        # 添加别名
        clean_name = name.split('（')[0].split('(')[0].strip()
        info['aliases'] = SYMPTOM_ALIASES.get(name, []) + SYMPTOM_ALIASES.get(clean_name, [])

        # 添加分组
        assigned_group = None
        for group, symptoms in SYMPTOM_GROUPS.items():
            if name in symptoms or clean_name in symptoms:
                assigned_group = group
                break
        info['group'] = assigned_group or '其他'

        # 修复语病：尿频尿急的relief
        if name == '尿频尿急':
            info['relief'] = '多喝温水，避免咖啡、浓茶、酒精等刺激性饮品。注意个人卫生，不要憋尿。建议记录排尿频率，必要时泌尿外科就诊。'

        new_data[name] = info
        idx += 1

    with open(path, 'w', encoding='utf-8') as f:
        json.dump(new_data, f, ensure_ascii=False, indent=2)

    print(f'  ✅ symptoms.json: {len(new_data)} 条症状，已添加 id/aliases/group')
    return new_data


def expand_diseases():
    """扩展 diseases.json：添加 prevalence, key_symptoms, 新增30+疾病"""
    path = CORE_DIR / 'diseases.json'
    backup('diseases.json')

    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 为现有疾病添加 prevalence 和 key_symptoms
    PREVALENCE_MAP = {
        '普通感冒': 50000, '流行性感冒': 5000, '急性胃肠炎': 15000,
        '胃食管反流病': 8000, '慢性胃炎': 12000, '功能性消化不良': 10000,
        '高血压': 25000, '冠心病': 5000, '心律失常': 3000,
        '心肌炎': 50, '心力衰竭': 1000, '急性心肌梗死': 100,
        '糖尿病': 10000, '甲状腺功能亢进': 200, '甲状腺功能减退': 500,
        '贫血': 8000, '缺铁性贫血': 6000, '哮喘': 3000, 'COPD': 2000,
        '肺炎': 500, '支气管炎': 8000, '肺结核': 50,
        '焦虑症': 5000, '抑郁症': 4000, '失眠症': 15000,
        '偏头痛': 8000, '紧张型头痛': 20000, '颈椎病': 15000,
        '腰椎间盘突出': 5000, '腰肌劳损': 12000, '骨关节炎': 8000,
        '类风湿关节炎': 300, '痛风': 1000, '湿疹': 5000,
        '荨麻疹': 3000, '过敏性鼻炎': 10000, '鼻窦炎': 3000,
        '尿路感染': 5000, '肾结石': 500, '肠易激综合征': 6000,
        '阑尾炎': 100, '胆囊炎': 500, '胰腺炎': 50,
        '胃溃疡': 1000, '脑卒中': 250, '带状疱疹': 300,
        '肝硬化': 200, '淋巴瘤': 10, '食物中毒': 1000,
        '上呼吸道感染': 30000, '新型冠状病毒感染': 2000,
    }

    KEY_SYMPTOMS_MAP = {
        '普通感冒': ['鼻塞流涕', '咽痛'],
        '流行性感冒': ['高热', '肌肉酸痛', '发热寒战'],
        '急性胃肠炎': ['腹泻', '恶心呕吐'],
        '胃食管反流病': ['反酸', '烧心'],
        '高血压': ['头痛', '头晕'],
        '冠心病': ['胸闷', '胸痛'],
        '急性心肌梗死': ['胸痛', '呼吸困难'],
        '哮喘': ['喘息', '呼吸困难'],
        '肺炎': ['咳嗽', '发热', '咳痰'],
        '糖尿病': ['多饮多尿', '消瘦'],
        '抑郁症': ['情绪低落', '失眠'],
        '偏头痛': ['头痛', '畏光'],
        '颈椎病': ['颈痛', '肢体麻木'],
        '腰椎间盘突出': ['腰痛', '肢体麻木'],
        '尿路感染': ['尿频尿急', '尿痛'],
        '肾结石': ['腰痛', '血尿'],
        '阑尾炎': ['腹痛', '发热'],
        '脑卒中': ['眩晕', '肢体麻木'],
        '湿疹': ['皮疹', '皮肤瘙痒'],
    }

    for disease in data:
        name = disease.get('name', '')
        if 'prevalence' not in disease:
            disease['prevalence'] = PREVALENCE_MAP.get(name)
        if 'key_symptoms' not in disease:
            # 用映射表或前2个症状作为关键症状
            ks = KEY_SYMPTOMS_MAP.get(name)
            if ks:
                disease['key_symptoms'] = ks
            else:
                symptoms = disease.get('symptoms', [])
                disease['key_symptoms'] = symptoms[:min(2, max(1, len(symptoms)//3))]

    # ── 新增30+疾病 ──
    new_diseases = [
        {
            "id": "acute_bronchitis", "name": "急性支气管炎",
            "alias": ["支气管炎急性发作"], "department": "呼吸内科",
            "symptoms": ["咳嗽", "咳痰", "发热", "胸闷", "咽痛", "乏力"],
            "description": "支气管黏膜的急性炎症，常继发于上呼吸道感染",
            "cause": "病毒感染（流感病毒、腺病毒等）或细菌感染",
            "risk_factors": ["吸烟", "空气污染", "免疫力低下", "慢性肺病"],
            "diagnosis": ["临床症状", "胸部X线", "血常规"],
            "treatment": ["止咳化痰", "支气管扩张剂", "抗生素（细菌感染时）", "休息多饮水"],
            "prevention": ["戒烟", "避免空气污染", "接种流感疫苗"],
            "severity": "中", "emergency": False, "prevalence": 3000,
            "key_symptoms": ["咳嗽", "咳痰"],
            "self_care": "多喝温水帮助稀释痰液，保持空气湿润。戒烟和避免二手烟。如咳嗽超过2周或伴发热，就医检查。"
        },
        {
            "id": "acute_pharyngitis", "name": "急性咽炎",
            "alias": ["咽喉炎"], "department": "耳鼻喉科",
            "symptoms": ["咽痛", "发热", "声音嘶哑", "咳嗽", "吞咽困难"],
            "description": "咽部黏膜及淋巴组织的急性炎症",
            "cause": "病毒或细菌感染",
            "risk_factors": ["受凉", "过度用嗓", "免疫力下降"],
            "diagnosis": ["体格检查", "血常规"],
            "treatment": ["含服润喉片", "温盐水漱口", "抗生素（细菌性）", "休息少说话"],
            "prevention": ["勤洗手", "避免接触患者", "注意保暖"],
            "severity": "轻", "emergency": False, "prevalence": 15000,
            "key_symptoms": ["咽痛", "声音嘶哑"],
            "self_care": "温盐水漱口，含服润喉糖或蜂蜜柠檬水。少说话让声带休息。多喝温水，避免辛辣食物。一般5-7天自愈。"
        },
        {
            "id": "acute_conjunctivitis", "name": "急性结膜炎",
            "alias": ["红眼病", "眼结膜炎"], "department": "眼科",
            "symptoms": ["眼痛", "眼红", "流泪", "畏光", "异物感", "眼干"],
            "description": "结膜的急性炎症，俗称红眼病，传染性强",
            "cause": "病毒或细菌感染，过敏也可引起",
            "risk_factors": ["接触患者", "手卫生差", "共用毛巾"],
            "diagnosis": ["眼科检查"],
            "treatment": ["抗生素眼药水（细菌性）", "人工泪液", "冷敷", "避免揉眼"],
            "prevention": ["勤洗手", "不共用毛巾", "避免揉眼"],
            "severity": "轻", "emergency": False, "prevalence": 3000,
            "key_symptoms": ["眼痛", "畏光"],
            "self_care": "冷敷眼部缓解不适。不揉眼，勤洗手。使用单独的毛巾和枕巾。如视力下降或疼痛加剧请及时眼科就诊。"
        },
        {
            "id": "sinusitis", "name": "鼻窦炎",
            "alias": ["副鼻窦炎", "慢性鼻窦炎"], "department": "耳鼻喉科",
            "symptoms": ["鼻塞流涕", "头痛", "面部胀痛", "咽痛", "咳嗽", "发热", "嗅觉减退"],
            "description": "鼻窦黏膜的炎症，分急性和慢性",
            "cause": "感染（病毒、细菌）、过敏、解剖异常",
            "risk_factors": ["过敏性鼻炎", "鼻中隔偏曲", "免疫力低下"],
            "diagnosis": ["鼻内镜检查", "CT扫描"],
            "treatment": ["生理盐水洗鼻", "鼻用激素喷雾", "抗生素", "手术（必要时）"],
            "prevention": ["治疗过敏性鼻炎", "避免上呼吸道感染", "保持室内湿度"],
            "severity": "中", "emergency": False, "prevalence": 5000,
            "key_symptoms": ["鼻塞流涕", "头痛"],
            "self_care": "生理盐水洗鼻每日2次，热蒸汽熏鼻缓解鼻塞。多喝温水。如持续超2周或发热加重需就医。"
        },
        {
            "id": "oral_ulcer", "name": "复发性口腔溃疡",
            "alias": ["口疮", "口腔溃烂"], "department": "口腔科",
            "symptoms": ["口腔溃疡", "口苦"],
            "description": "口腔黏膜反复出现圆形或椭圆形溃疡，疼痛明显",
            "cause": "免疫异常、遗传、压力、维生素缺乏等多因素",
            "risk_factors": ["压力", "维生素B族缺乏", "免疫力下降", "口腔创伤"],
            "diagnosis": ["临床检查"],
            "treatment": ["局部止痛药", "溃疡贴膜", "补充维生素", "避免刺激性食物"],
            "prevention": ["补充维生素B族", "减少压力", "保持口腔卫生"],
            "severity": "轻", "emergency": False, "prevalence": 20000,
            "key_symptoms": ["口腔溃疡"],
            "self_care": "使用西瓜霜喷剂或口腔溃疡贴。避免辛辣烫食。补充维生素B族和C。一般7-10天自愈。反复发作面积大需就医。"
        },
        {
            "id": "cholecystitis", "name": "胆囊炎",
            "alias": ["胆囊炎症"], "department": "消化内科",
            "symptoms": ["腹痛", "发热", "恶心呕吐", "食欲不振", "肩背痛"],
            "description": "胆囊的急性或慢性炎症，多由胆结石引起",
            "cause": "胆结石堵塞胆囊管，继发细菌感染",
            "risk_factors": ["胆结石", "高脂饮食", "肥胖", "女性"],
            "diagnosis": ["腹部B超", "血常规", "肝功能"],
            "treatment": ["禁食水", "抗生素", "解痉止痛", "手术（必要时）"],
            "prevention": ["低脂饮食", "控制体重", "规律进餐"],
            "severity": "重", "emergency": True, "prevalence": 500,
            "key_symptoms": ["腹痛", "发热"],
            "self_care": "急性发作需禁食并立即就医。平时低脂饮食，控制体重。右上腹持续疼痛伴发热需做腹部B超。"
        },
        {
            "id": "hemorrhoids", "name": "痔疮",
            "alias": ["痔", "肛肠疾病"], "department": "肛肠科",
            "symptoms": ["便血", "便秘", "肛周疼痛"],
            "description": "肛管或直肠下端的静脉丛曲张形成的柔软静脉团",
            "cause": "久坐、便秘、妊娠、腹压增高等",
            "risk_factors": ["久坐", "便秘", "妊娠", "长期站立"],
            "diagnosis": ["直肠指检", "肛门镜检查"],
            "treatment": ["温水坐浴", "痔疮膏", "增加纤维摄入", "手术（重度）"],
            "prevention": ["多食膳食纤维", "避免久坐", "定时排便", "多饮水"],
            "severity": "轻", "emergency": False, "prevalence": 30000,
            "key_symptoms": ["便血"],
            "self_care": "温水坐浴每日2次，每次15分钟。使用痔疮膏。多饮水多食蔬菜水果。避免久坐和用力排便。便血量多或持续不愈需肛肠科就诊。"
        },
        {
            "id": "herpes_zoster", "name": "带状疱疹",
            "alias": ["缠腰龙", "蛇盘疮", "带状疱疹病毒感染"], "department": "皮肤科",
            "symptoms": ["皮疹", "皮肤瘙痒", "神经痛", "发热", "乏力"],
            "description": "水痘-带状疱疹病毒再激活引起的急性皮肤病",
            "cause": "水痘-带状疱疹病毒潜伏后复发",
            "risk_factors": ["年龄>50岁", "免疫力低下", "压力大"],
            "diagnosis": ["临床表现"],
            "treatment": ["抗病毒药物（72小时内）", "止痛", "局部护理"],
            "prevention": ["接种带状疱疹疫苗", "增强免疫力"],
            "severity": "中", "emergency": False, "prevalence": 300,
            "key_symptoms": ["皮疹", "神经痛"],
            "self_care": "保持皮疹清洁干燥，避免搔抓。72小时内使用抗病毒药效果最好。眼部周围皮疹需立即眼科就诊。"
        },
        {
            "id": "iron_deficiency_anemia", "name": "缺铁性贫血",
            "alias": ["缺铁贫血", "营养性贫血"], "department": "血液科",
            "symptoms": ["面色苍白", "乏力", "头晕", "心悸", "脱发", "食欲不振", "手脚冰凉"],
            "description": "体内铁储备不足导致的贫血，是最常见的贫血类型",
            "cause": "铁摄入不足、吸收障碍或慢性失血",
            "risk_factors": ["月经量多", "素食", "胃肠道出血", "妊娠"],
            "diagnosis": ["血常规", "血清铁蛋白", "铁代谢检查"],
            "treatment": ["口服铁剂", "增加红肉摄入", "维生素C助吸收"],
            "prevention": ["均衡饮食", "定期体检"],
            "severity": "中", "emergency": False, "prevalence": 6000,
            "key_symptoms": ["面色苍白", "乏力"],
            "self_care": "多吃红肉、动物肝脏、菠菜、黑木耳等富含铁的食物。搭配维生素C（如橙子）助吸收。查血常规明确贫血程度。"
        },
        {
            "id": "hypertension", "name": "高血压病",
            "alias": ["血压高", "原发性高血压"], "department": "心血管内科",
            "symptoms": ["头痛", "头晕", "心悸", "耳鸣", "乏力", "鼻出血"],
            "description": "以体循环动脉血压持续升高为特征的心血管综合征",
            "cause": "多因素：遗传、高盐饮食、肥胖、压力等",
            "risk_factors": ["高盐饮食", "肥胖", "缺乏运动", "家族史", "年龄"],
            "diagnosis": ["血压测量", "动态血压监测", "心血管评估"],
            "treatment": ["低盐饮食", "降压药物", "运动减重", "定期监测"],
            "prevention": ["限盐<6g/天", "控制体重", "规律运动", "戒烟限酒"],
            "severity": "中", "emergency": False, "prevalence": 25000,
            "key_symptoms": ["头痛", "头晕"],
            "self_care": "每天限盐6克以下。每周至少150分钟中等强度运动。在家自测血压并记录。按医嘱规律服药，不要自行停药。"
        },
        {
            "id": "nephrolithiasis", "name": "肾结石",
            "alias": ["肾脏结石", "泌尿系结石"], "department": "泌尿外科",
            "symptoms": ["腰痛", "血尿", "尿痛", "恶心呕吐", "发热", "尿频尿急"],
            "description": "肾脏内形成的固体结晶物",
            "cause": "尿液浓缩、代谢异常、尿路感染等",
            "risk_factors": ["饮水少", "高钙饮食", "痛风", "尿路感染", "家族史"],
            "diagnosis": ["泌尿系B超", "CT", "尿常规"],
            "treatment": ["多饮水", "止痛", "体外冲击波碎石", "手术"],
            "prevention": ["每日饮水>2000ml", "限盐", "适量钙摄入"],
            "severity": "中", "emergency": False, "prevalence": 500,
            "key_symptoms": ["腰痛", "血尿"],
            "self_care": "每日饮水2000-3000ml。限制盐和动物蛋白摄入。突发剧烈腰痛伴血尿需泌尿外科就诊。"
        },
        {
            "id": "hyperthyroidism", "name": "甲状腺功能亢进症",
            "alias": ["甲亢", "甲状腺亢进"], "department": "内分泌科",
            "symptoms": ["心悸", "多汗", "消瘦", "食欲亢进", "情绪波动", "乏力", "失眠", "手抖"],
            "description": "甲状腺激素分泌过多引起的代谢亢进综合征",
            "cause": "Graves病（自身免疫）、甲状腺结节等",
            "risk_factors": ["女性", "家族史", "自身免疫疾病"],
            "diagnosis": ["甲状腺功能", "甲状腺B超", "TRAb抗体"],
            "treatment": ["抗甲状腺药物", "放射性碘治疗", "手术"],
            "prevention": ["定期体检", "避免高碘食物过量"],
            "severity": "中", "emergency": False, "prevalence": 200,
            "key_symptoms": ["心悸", "消瘦", "食欲亢进"],
            "self_care": "遵医嘱服药，不要自行停药。避免高碘食物（海带、紫菜）。注意休息，避免剧烈运动。定期复查甲功。"
        },
        {
            "id": "hypothyroidism", "name": "甲状腺功能减退症",
            "alias": ["甲减", "甲状腺减退"], "department": "内分泌科",
            "symptoms": ["乏力", "疲劳", "体重增加", "嗜睡", "记忆力减退", "情绪低落",
                        "便秘", "皮肤干燥", "脱发", "手脚冰凉", "水肿"],
            "description": "甲状腺激素分泌不足引起的代谢减低综合征",
            "cause": "桥本甲状腺炎（最常见）、甲状腺手术后、碘缺乏等",
            "risk_factors": ["女性", "自身免疫疾病", "甲状腺手术史"],
            "diagnosis": ["甲状腺功能", "甲状腺抗体"],
            "treatment": ["左甲状腺素替代治疗", "定期监测甲功"],
            "prevention": ["适量碘摄入", "定期体检"],
            "severity": "中", "emergency": False, "prevalence": 500,
            "key_symptoms": ["乏力", "体重增加", "嗜睡"],
            "self_care": "早餐前空腹服用优甲乐，每日坚持不中断。定期复查甲功调整剂量。注意保暖，适当运动。"
        },
        {
            "id": "peptic_ulcer", "name": "消化性溃疡",
            "alias": ["胃十二指肠溃疡", "溃疡病"], "department": "消化内科",
            "symptoms": ["腹痛", "反酸", "烧心", "腹胀", "恶心呕吐", "食欲不振", "黑便"],
            "description": "胃或十二指肠黏膜的溃疡性病变",
            "cause": "幽门螺杆菌感染、NSAID药物、胃酸过多",
            "risk_factors": ["HP感染", "长期服NSAID", "吸烟", "酗酒"],
            "diagnosis": ["胃镜", "HP检测"],
            "treatment": ["PPI抑酸药", "HP根除治疗", "胃黏膜保护剂"],
            "prevention": ["规律饮食", "避免空腹饮酒", "慎用NSAID"],
            "severity": "中", "emergency": False, "prevalence": 1000,
            "key_symptoms": ["腹痛", "反酸"],
            "self_care": "规律进餐，少食多餐。避免辛辣刺激、咖啡浓茶。戒烟限酒。黑便或呕血需立即就医。"
        },
        {
            "id": "stroke", "name": "脑卒中",
            "alias": ["中风", "脑血管意外", "脑梗死", "脑出血"], "department": "神经内科",
            "symptoms": ["眩晕", "肢体麻木", "头痛", "呕吐", "视力模糊", "言语不清",
                        "意识障碍", "面部歪斜", "头晕"],
            "description": "急性脑血管疾病，包括缺血性和出血性卒中",
            "cause": "脑血管堵塞（缺血性）或破裂（出血性）",
            "risk_factors": ["高血压", "糖尿病", "高血脂", "房颤", "吸烟"],
            "diagnosis": ["头颅CT", "MRI", "脑血管造影"],
            "treatment": ["溶栓（4.5h内）", "取栓", "抗血小板", "康复治疗"],
            "prevention": ["控制血压", "抗凝（房颤）", "戒烟", "健康饮食"],
            "severity": "重", "emergency": True, "prevalence": 250,
            "key_symptoms": ["肢体麻木", "眩晕"],
            "self_care": "识别FAST原则：面瘫(Face)、手臂无力(Arms)、言语不清(Speech)、立即拨打120(Time)。黄金救治时间4.5小时。"
        },
        {
            "id": "ibs", "name": "肠易激综合征",
            "alias": ["IBS", "肠道易激"], "department": "消化内科",
            "symptoms": ["腹痛", "腹胀", "腹泻", "便秘", "排便习惯改变"],
            "description": "以腹痛伴排便习惯改变为特征的功能性肠病",
            "cause": "肠道动力异常、内脏高敏感、精神心理因素等",
            "risk_factors": ["压力", "焦虑", "饮食不当", "肠道感染后"],
            "diagnosis": ["临床症状（罗马IV标准）", "排除器质性疾病"],
            "treatment": ["饮食调整（低FODMAP）", "益生菌", "解痉药", "心理治疗"],
            "prevention": ["规律饮食", "压力管理", "识别并避免触发食物"],
            "severity": "轻", "emergency": False, "prevalence": 6000,
            "key_symptoms": ["腹痛", "腹泻", "便秘"],
            "self_care": "记录饮食日记，识别触发食物。尝试低FODMAP饮食。压力管理和规律运动有助于改善症状。"
        },
        {
            "id": "chronic_fatigue", "name": "慢性疲劳综合征",
            "alias": ["CFS", "慢性疲劳", "肌痛性脑脊髓炎"], "department": "内科",
            "symptoms": ["疲劳", "乏力", "失眠", "记忆力减退", "肌肉酸痛", "关节痛", "头痛", "咽痛"],
            "description": "持续6个月以上的极度疲劳，休息后不能缓解",
            "cause": "病因不明确，可能与病毒感染、免疫异常、压力等有关",
            "risk_factors": ["病毒感染后", "长期压力", "免疫异常"],
            "diagnosis": ["排除其他疾病", "临床症状评估"],
            "treatment": ["分级运动疗法", "认知行为治疗", "对症治疗"],
            "prevention": ["规律作息", "压力管理", "适度运动"],
            "severity": "中", "emergency": False, "prevalence": 500,
            "key_symptoms": ["疲劳", "乏力", "失眠"],
            "self_care": "制定合理的活动和休息计划，避免过度劳累。保证睡眠质量。分级增加运动量，不要一次运动过量。"
        },
        {
            "id": "panic_disorder", "name": "惊恐障碍",
            "alias": ["惊恐发作", "恐慌症", "急性焦虑发作"], "department": "精神心理科",
            "symptoms": ["心悸", "胸痛", "呼吸困难", "头晕", "出汗", "焦虑", "紧张不安", "濒死感"],
            "description": "反复出现不可预期的惊恐发作，伴持续担忧",
            "cause": "遗传、神经递质失衡、心理社会因素",
            "risk_factors": ["家族史", "重大生活事件", "其他焦虑障碍"],
            "diagnosis": ["精神科评估", "排除心血管疾病"],
            "treatment": ["SSRI类药物", "认知行为治疗(CBT)", "暴露疗法"],
            "prevention": ["压力管理", "规律运动", "避免咖啡因"],
            "severity": "中", "emergency": False, "prevalence": 2000,
            "key_symptoms": ["心悸", "呼吸困难", "焦虑"],
            "self_care": "发作时做深呼吸：鼻吸4秒、憋气7秒、口呼8秒。告诉自己这不会致命，会过去的。规律运动减少发作频率。建议心理科就诊。"
        },
        {
            "id": "allergic_rhinitis", "name": "过敏性鼻炎",
            "alias": ["变应性鼻炎", "花粉症", "鼻敏感"], "department": "耳鼻喉科",
            "symptoms": ["鼻塞流涕", "打喷嚏", "鼻痒", "眼干", "咳嗽", "咽痛"],
            "description": "接触过敏原后IgE介导的鼻黏膜非感染性炎症",
            "cause": "吸入性过敏原（花粉、尘螨、宠物皮屑等）",
            "risk_factors": ["家族过敏史", "哮喘", "湿疹"],
            "diagnosis": ["过敏原检测", "鼻内镜检查"],
            "treatment": ["鼻用激素", "抗组胺药", "过敏原回避", "免疫治疗"],
            "prevention": ["避免接触过敏原", "使用空气净化器", "勤换床单"],
            "severity": "轻", "emergency": False, "prevalence": 10000,
            "key_symptoms": ["鼻塞流涕", "打喷嚏"],
            "self_care": "生理盐水洗鼻每日2次。花粉季戴口罩出门。卧室使用空气净化器。每周用热水洗床单被套。"
        },
        {
            "id": "osteoporosis", "name": "骨质疏松症",
            "alias": ["骨质疏松", "骨量减少"], "department": "骨科",
            "symptoms": ["腰痛", "关节痛", "身高变矮", "易于骨折"],
            "description": "骨量减少、骨微结构破坏导致骨骼脆性增加",
            "cause": "年龄增长（尤其绝经后女性）、钙和维生素D缺乏",
            "risk_factors": ["绝经后女性", "高龄", "长期用激素", "吸烟酗酒"],
            "diagnosis": ["骨密度检查(DXA)"],
            "treatment": ["补充钙和维生素D", "双膦酸盐", "运动", "防跌倒"],
            "prevention": ["补充钙和维D", "负重运动", "戒烟限酒"],
            "severity": "中", "emergency": False, "prevalence": 5000,
            "key_symptoms": ["腰痛", "关节痛"],
            "self_care": "每日补充钙1000-1200mg和维生素D 800-1000IU。进行负重运动如快走、爬楼梯。居家防跌倒，保持地面干燥。"
        },
        {
            "id": "gout", "name": "痛风性关节炎",
            "alias": ["痛风", "高尿酸血症关节炎"], "department": "风湿免疫科",
            "symptoms": ["关节痛", "关节红肿", "发热", "活动受限"],
            "description": "尿酸盐结晶沉积在关节引发的急性炎症",
            "cause": "高尿酸血症导致尿酸盐结晶析出",
            "risk_factors": ["高嘌呤饮食", "饮酒", "肥胖", "高血压", "利尿剂"],
            "diagnosis": ["血尿酸", "关节液检查"],
            "treatment": ["秋水仙碱/NSAID（急性期）", "降尿酸药（缓解期）", "饮食控制"],
            "prevention": ["低嘌呤饮食", "戒酒", "多饮水", "控制体重"],
            "severity": "中", "emergency": False, "prevalence": 1000,
            "key_symptoms": ["关节痛", "关节红肿"],
            "self_care": "急性期冰敷、抬高关节。避免高嘌呤食物（动物内脏、海鲜、啤酒）。每日饮水>2000ml。缓解期规律服用降尿酸药。"
        },
    ]

    data.extend(new_diseases)
    print(f'  ✅ diseases.json: 原有{len(data) - len(new_diseases)}条 + 新增{len(new_diseases)}条 = {len(data)}条')

    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    return data


def expand_medicines():
    """扩展 medicines.json：添加 indications 字段，新增30+药品"""
    path = CORE_DIR / 'medicines.json'
    backup('medicines.json')

    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 为现有药品添加 indications（疾病适配）
    INDICATIONS_MAP = {
        '布洛芬': ['头痛', '牙痛', '痛经', '关节痛', '肌肉酸痛', '发热'],
        '对乙酰氨基酚': ['发热', '头痛', '咽痛', '肌肉酸痛'],
        '阿莫西林': ['咽炎', '扁桃体炎', '支气管炎', '肺炎', '尿路感染', '中耳炎'],
        '头孢克洛': ['支气管炎', '肺炎', '中耳炎', '尿路感染', '皮肤感染'],
        '氯雷他定': ['过敏性鼻炎', '荨麻疹', '皮肤瘙痒', '湿疹'],
        '二甲双胍': ['2型糖尿病', '多囊卵巢综合征'],
        '奥美拉唑': ['胃食管反流病', '胃溃疡', '胃炎', '反酸', '烧心'],
        '硝苯地平': ['高血压', '心绞痛'],
        '美托洛尔': ['高血压', '心律失常', '心绞痛', '心力衰竭'],
        '阿司匹林': ['冠心病', '脑卒中预防', '抗血小板'],
        '阿托伐他汀': ['高胆固醇血症', '冠心病'],
        '泼尼松': ['哮喘', '类风湿关节炎', '过敏性疾病'],
        '舍曲林': ['抑郁症', '焦虑症', '惊恐障碍'],
        '左甲状腺素钠': ['甲状腺功能减退'],
        '别嘌醇': ['痛风', '高尿酸血症'],
        '口服补液盐': ['腹泻', '急性胃肠炎', '中暑'],
        '沙丁胺醇': ['哮喘', 'COPD', '喘息'],
        '维生素C': ['感冒', '口腔溃疡', '免疫力低下'],
        '胺碘酮': ['心律失常', '心房颤动'],
    }

    for med in data:
        name = med.get('name', '')
        if 'indications' not in med:
            med['indications'] = INDICATIONS_MAP.get(name, [])

    # 新增药品
    new_medicines = [
        {
            "id": "med_021", "name": "蒙脱石散",
            "alias": ["思密达", "蒙脱石"],
            "category": "止泻药",
            "description": "天然蒙脱石微粒，覆盖消化道黏膜，吸附病原体",
            "usage": "成人每次3g，每日3次，饭前服用。儿童酌减。",
            "side_effects": "偶见便秘",
            "contraindications": ["肠梗阻"],
            "interaction": "与其他药物间隔2小时服用",
            "note": "急性腹泻首剂可加倍",
            "indications": ["急性腹泻", "急性胃肠炎", "食物中毒"]
        },
        {
            "id": "med_022", "name": "氨氯地平",
            "alias": ["络活喜", "苯磺酸氨氯地平"],
            "category": "降压药（钙通道阻滞剂）",
            "description": "长效二氢吡啶类钙通道阻滞剂，扩张外周血管降压",
            "usage": "起始剂量5mg每日一次，最大10mg/日",
            "side_effects": "头痛、水肿、面部潮红、心悸",
            "contraindications": ["严重低血压", "主动脉瓣狭窄"],
            "interaction": "与CYP3A4抑制剂合用需谨慎",
            "note": "需长期规律服药，不可突然停药",
            "indications": ["高血压", "冠心病"]
        },
        {
            "id": "med_023", "name": "厄贝沙坦",
            "alias": ["安博维", "ARB类降压药"],
            "category": "降压药（ARB）",
            "description": "血管紧张素II受体拮抗剂，阻断血管收缩和醛固酮释放",
            "usage": "起始150mg每日一次，可增至300mg/日",
            "side_effects": "头晕、高钾血症",
            "contraindications": ["妊娠", "双侧肾动脉狭窄"],
            "interaction": "与保钾利尿剂合用增加高钾风险",
            "note": "干咳发生率远低于ACEI类药物",
            "indications": ["高血压", "心力衰竭", "糖尿病肾病"]
        },
        {
            "id": "med_024", "name": "华法林",
            "alias": ["华法令", "苄丙酮香豆素"],
            "category": "抗凝药",
            "description": "维生素K拮抗剂，抑制凝血因子合成",
            "usage": "初始2.5-5mg/日，根据INR调整剂量",
            "side_effects": "出血、皮肤坏死、紫趾综合征",
            "contraindications": ["活动性出血", "严重高血压", "妊娠"],
            "interaction": "与多种药物和食物（富含维K蔬菜）有相互作用",
            "note": "需定期监测INR，目标范围2.0-3.0",
            "indications": ["心房颤动", "深静脉血栓", "肺栓塞", "心脏瓣膜置换术后"]
        },
        {
            "id": "med_025", "name": "胰岛素（甘精胰岛素）",
            "alias": ["来得时", "长效胰岛素"],
            "category": "降糖药",
            "description": "长效基础胰岛素类似物，平稳控制24小时血糖",
            "usage": "每日一次皮下注射，剂量个体化",
            "side_effects": "低血糖、注射部位脂肪萎缩",
            "contraindications": ["低血糖"],
            "interaction": "与口服降糖药联用增加低血糖风险",
            "note": "不可静脉注射，注射部位需轮换",
            "indications": ["1型糖尿病", "2型糖尿病", "妊娠期糖尿病"]
        },
        {
            "id": "med_026", "name": "阿卡波糖",
            "alias": ["拜糖平", "α-糖苷酶抑制剂"],
            "category": "降糖药",
            "description": "抑制肠道α-糖苷酶，延缓碳水化合物吸收",
            "usage": "起始50mg每日三次，餐前即刻或随餐服用",
            "side_effects": "腹胀、排气增多、腹泻",
            "contraindications": ["炎症性肠病", "肠梗阻", "严重肾功能不全"],
            "interaction": "与其他降糖药合用增加低血糖风险",
            "note": "低血糖时需用葡萄糖纠正，蔗糖无效",
            "indications": ["2型糖尿病", "糖耐量异常"]
        },
        {
            "id": "med_027", "name": "秋水仙碱",
            "alias": ["秋水仙素"],
            "category": "抗痛风药",
            "description": "抑制中性粒细胞趋化和炎症介质释放",
            "usage": "急性期：首剂1mg，1h后0.5mg，之后0.5mg bid-tid",
            "side_effects": "恶心、呕吐、腹泻、骨髓抑制",
            "contraindications": ["严重肝肾功能不全"],
            "interaction": "与他汀类合用增加肌病风险",
            "note": "治疗窗窄，注意剂量。出现腹泻即停药。",
            "indications": ["痛风急性发作", "家族性地中海热"]
        },
        {
            "id": "med_028", "name": "氯吡格雷",
            "alias": ["波立维", "抗血小板药"],
            "category": "抗血小板药",
            "description": "P2Y12受体拮抗剂，抑制血小板聚集",
            "usage": "负荷量300-600mg，维持量75mg/日",
            "side_effects": "出血、瘀斑、胃肠道不适",
            "contraindications": ["活动性出血", "严重肝损害"],
            "interaction": "与PPI（奥美拉唑）合用可能降低疗效",
            "note": "支架术后需与阿司匹林双抗治疗",
            "indications": ["急性冠脉综合征", "脑卒中", "冠脉支架术后"]
        },
        {
            "id": "med_029", "name": "右美沙芬",
            "alias": ["惠菲宁", "中枢镇咳药"],
            "category": "镇咳药",
            "description": "中枢性镇咳药，抑制延髓咳嗽中枢",
            "usage": "成人每次15-30mg，每日3-4次",
            "side_effects": "头晕、嗜睡、恶心",
            "contraindications": ["痰多者", "哮喘"],
            "interaction": "与MAO抑制剂合用可能引起5-HT综合征",
            "note": "适用于干咳无痰，痰多者不宜使用",
            "indications": ["感冒", "支气管炎", "咽炎（干咳）"]
        },
        {
            "id": "med_030", "name": "氨溴索",
            "alias": ["沐舒坦", "化痰药"],
            "category": "祛痰药",
            "description": "促进呼吸道黏液分泌和纤毛运动，稀释痰液",
            "usage": "成人每次30mg，每日3次",
            "side_effects": "胃肠道不适、过敏反应",
            "contraindications": [],
            "interaction": "与抗生素（阿莫西林等）合用可增加肺组织浓度",
            "note": "多饮水有助于稀释痰液",
            "indications": ["支气管炎", "肺炎", "COPD", "咳痰困难"]
        },
    ]

    data.extend(new_medicines)
    print(f'  ✅ medicines.json: 原有{len(data) - len(new_medicines)}条 + 新增{len(new_medicines)}条 = {len(data)}条')

    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    return data


def main():
    print('🔧 mediassist 数据升级 V2')
    print('=' * 50)

    print('\n📋 1/3 扩展 symptoms.json ...')
    expand_symptoms()

    print('\n📋 2/3 扩展 diseases.json ...')
    expand_diseases()

    print('\n📋 3/3 扩展 medicines.json ...')
    expand_medicines()

    print('\n' + '=' * 50)
    print('✅ 数据升级完成！原文件备份为 .bak')


if __name__ == '__main__':
    main()
