"""Quick verification of all V2 fixes"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.triage_engine import TriageEngine
from engine.symptom_analyzer import SymptomAnalyzer
from core.data_service import data_service

data_service.load_all()
te = TriageEngine(data_service.departments, data_service.symptoms)
sa = SymptomAnalyzer(data_service.symptoms, data_service.diseases)

passed = 0
failed = 0

def check(name, condition):
    global passed, failed
    if condition:
        passed += 1
        print(f'  ✅ {name}')
    else:
        failed += 1
        print(f'  ❌ {name}')

# Negation tests
print('=== Negation ===')
s = te.extract_symptoms('无发热无咳嗽')
e = te.get_excluded_symptoms()
check('multi negation "无发热无咳嗽"', '发热' in e and '咳嗽' in e)

s = te.extract_symptoms('我没有发烧但是有咳嗽')
e = te.get_excluded_symptoms()
check('cross-clause "我没有发烧但是有咳嗽"', '发热' in e and '咳嗽' in s)

s = te.extract_symptoms('不是头痛是肚子疼')
e = te.get_excluded_symptoms()
check('negation+correction "不是头痛是肚子疼"', '头痛' in e and '腹痛' in s)

# Emergency tests
print('\n=== Emergency ===')
r = sa.analyze(['发热', '乏力'])
check('fever alone NOT emergency', r['urgency_level'] != 'emergency')

r = sa.analyze(['发热', '发热寒战'])
check('fever+rigors IS emergency', r['urgency_level'] == 'emergency')

r = sa.analyze(['胸痛', '出汗', '恶心呕吐'])
check('chest pain+sweat+nausea combo emergency', len(r['combo_alerts']) > 0)

# Algorithm tests
print('\n=== Algorithm ===')
r = sa.analyze(['头痛', '发热', '咳嗽'])
scores = {d['name']: d['score'] for d in r['possible_diseases'][:3]}
check('top diseases have scores', all(v > 0 for v in scores.values()))

# Triage F1 test
results = te.triage(['头痛', '发热', '咳嗽'])
check('triage returns results', len(results) > 0)
check('triage scores in [0,100]', all(0 <= r['score'] <= 100 for r in results))

# Context engine
print('\n=== Context ===')
from engine.context_engine import ContextEngine
ce = ContextEngine()
ctx = ce.get_contextual_adjustments(['月经不调', '乳房胀痛'])
check('demographic profiles detected', len(ctx['demographic_boost']) > 0)

# Data integrity
print('\n=== Data ===')
check('symptoms have IDs', all('id' in v for v in data_service.symptoms.values()))
check('diseases have prevalence', all('prevalence' in d for d in data_service.diseases[:10]))
check('medicines have indications', all('indications' in m for m in data_service.medicines[:10]))

print(f'\n{"="*40}')
print(f'Results: {passed} passed, {failed} failed')
