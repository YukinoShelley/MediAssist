"""
健康自测引擎
提供常见疾病风险评估问卷
"""


class HealthAssessor:
    def __init__(self):
        self.assessments = self._build_assessments()

    def _build_assessments(self):
        """构建评估问卷"""
        return {
            'cold_flu': {
                'title': '感冒与流感风险自测',
                'description': '评估您是否可能患上感冒或流感',
                'questions': [
                    {'id': 'q1', 'text': '是否出现发热（体温≥37.3℃）？', 'options': [
                        {'text': '无发热', 'score': 0},
                        {'text': '37.3-38℃低热', 'score': 2},
                        {'text': '38.1-39℃中热', 'score': 3},
                        {'text': '39℃以上高热', 'score': 4}
                    ]},
                    {'id': 'q2', 'text': '是否有咳嗽症状？', 'options': [
                        {'text': '无咳嗽', 'score': 0},
                        {'text': '偶尔干咳', 'score': 1},
                        {'text': '频繁咳嗽', 'score': 2},
                        {'text': '咳嗽伴有痰', 'score': 3}
                    ]},
                    {'id': 'q3', 'text': '是否有咽痛？', 'options': [
                        {'text': '无咽痛', 'score': 0},
                        {'text': '轻微咽痛', 'score': 1},
                        {'text': '咽痛明显', 'score': 2},
                        {'text': '吞咽困难', 'score': 3}
                    ]},
                    {'id': 'q4', 'text': '是否有鼻塞或流涕？', 'options': [
                        {'text': '无', 'score': 0},
                        {'text': '轻微鼻塞', 'score': 1},
                        {'text': '明显鼻塞流涕', 'score': 2}
                    ]},
                    {'id': 'q5', 'text': '是否有全身酸痛或乏力？', 'options': [
                        {'text': '无', 'score': 0},
                        {'text': '轻微乏力', 'score': 1},
                        {'text': '明显酸痛乏力', 'score': 2},
                        {'text': '严重难以活动', 'score': 3}
                    ]},
                    {'id': 'q6', 'text': '症状出现多长时间了？', 'options': [
                        {'text': '1天内', 'score': 1},
                        {'text': '1-3天', 'score': 2},
                        {'text': '3-7天', 'score': 3},
                        {'text': '超过1周', 'score': 4}
                    ]}
                ],
                'interpretation': [
                    {'range': (0, 4), 'level': '低风险', 'suggestion': '目前症状较轻，注意休息、多饮水，观察病情变化。'},
                    {'range': (5, 9), 'level': '中风险', 'suggestion': '可能有轻度上呼吸道感染，建议多休息，必要时可服用对症药物。持续不缓解请就医。'},
                    {'range': (10, 13), 'level': '较高风险', 'suggestion': '症状较明显，建议前往呼吸内科就诊，可能需要药物治疗。'},
                    {'range': (14, 20), 'level': '高风险', 'suggestion': '症状严重，建议尽快前往医院就诊，完善相关检查。'}
                ]
            },
            'sleep_quality': {
                'title': '睡眠质量自测',
                'description': '评估您的睡眠质量',
                'questions': [
                    {'id': 'q1', 'text': '您平均需要多长时间才能入睡？', 'options': [
                        {'text': '15分钟以内', 'score': 0},
                        {'text': '15-30分钟', 'score': 1},
                        {'text': '30-60分钟', 'score': 2},
                        {'text': '超过1小时', 'score': 3}
                    ]},
                    {'id': 'q2', 'text': '您每晚平均睡眠时长是？', 'options': [
                        {'text': '7-8小时', 'score': 0},
                        {'text': '6-7小时', 'score': 1},
                        {'text': '5-6小时', 'score': 2},
                        {'text': '不足5小时', 'score': 3}
                    ]},
                    {'id': 'q3', 'text': '夜间醒来的频率？', 'options': [
                        {'text': '不醒或醒1次', 'score': 0},
                        {'text': '醒2-3次', 'score': 1},
                        {'text': '醒3次以上', 'score': 2},
                        {'text': '醒后难以再入睡', 'score': 3}
                    ]},
                    {'id': 'q4', 'text': '白天是否感到困倦？', 'options': [
                        {'text': '精力充沛', 'score': 0},
                        {'text': '偶尔困倦', 'score': 1},
                        {'text': '经常困倦', 'score': 2},
                        {'text': '严重影响工作学习', 'score': 3}
                    ]},
                    {'id': 'q5', 'text': '是否有打鼾或呼吸暂停的情况？', 'options': [
                        {'text': '没有', 'score': 0},
                        {'text': '轻微打鼾', 'score': 1},
                        {'text': '打鼾较响', 'score': 2},
                        {'text': '有人告知有呼吸暂停', 'score': 3}
                    ]},
                    {'id': 'q6', 'text': '您的情绪状态？', 'options': [
                        {'text': '稳定', 'score': 0},
                        {'text': '偶尔焦虑', 'score': 1},
                        {'text': '经常焦虑紧张', 'score': 2},
                        {'text': '持续情绪低落', 'score': 3}
                    ]}
                ],
                'interpretation': [
                    {'range': (0, 4), 'level': '睡眠质量良好', 'suggestion': '您的睡眠质量较好，继续保持良好的作息习惯。'},
                    {'range': (5, 8), 'level': '睡眠质量一般', 'suggestion': '轻度睡眠问题，建议调整作息，睡前放松，避免使用电子产品。'},
                    {'range': (9, 12), 'level': '睡眠质量较差', 'suggestion': '存在明显的睡眠问题，建议就诊神经内科或心理科。'},
                    {'range': (13, 18), 'level': '睡眠质量很差', 'suggestion': '严重睡眠障碍，强烈建议就医，可能需要进行专业治疗。'}
                ]
            },
            'stress_assessment': {
                'title': '压力水平自测',
                'description': '评估当前心理压力水平',
                'questions': [
                    {'id': 'q1', 'text': '过去一个月，您感到紧张或焦虑的频率？', 'options': [
                        {'text': '几乎没有', 'score': 0},
                        {'text': '偶尔', 'score': 1},
                        {'text': '经常', 'score': 2},
                        {'text': '几乎每天', 'score': 3}
                    ]},
                    {'id': 'q2', 'text': '是否感到难以控制生活中的重要事情？', 'options': [
                        {'text': '从不', 'score': 0},
                        {'text': '偶尔', 'score': 1},
                        {'text': '经常', 'score': 2},
                        {'text': '总是', 'score': 3}
                    ]},
                    {'id': 'q3', 'text': '是否因压力导致身体不适（头痛、胃痛等）？', 'options': [
                        {'text': '没有', 'score': 0},
                        {'text': '偶尔', 'score': 1},
                        {'text': '经常', 'score': 2},
                        {'text': '非常频繁', 'score': 3}
                    ]},
                    {'id': 'q4', 'text': '对日常活动的兴趣和乐趣？', 'options': [
                        {'text': '兴趣浓厚', 'score': 0},
                        {'text': '稍有减退', 'score': 1},
                        {'text': '明显减退', 'score': 2},
                        {'text': '几乎丧失', 'score': 3}
                    ]},
                    {'id': 'q5', 'text': '是否因压力影响工作效率或学习？', 'options': [
                        {'text': '没有影响', 'score': 0},
                        {'text': '轻微影响', 'score': 1},
                        {'text': '中等影响', 'score': 2},
                        {'text': '严重影响', 'score': 3}
                    ]},
                    {'id': 'q6', 'text': '睡眠是否因压力受到影响？', 'options': [
                        {'text': '不受影响', 'score': 0},
                        {'text': '偶尔失眠', 'score': 1},
                        {'text': '经常失眠', 'score': 2},
                        {'text': '严重失眠', 'score': 3}
                    ]}
                ],
                'interpretation': [
                    {'range': (0, 3), 'level': '压力水平正常', 'suggestion': '您目前的压力水平在正常范围内，保持良好心态。'},
                    {'range': (4, 7), 'level': '轻度压力', 'suggestion': '有轻度压力，建议适当运动、放松，与朋友交流。'},
                    {'range': (8, 11), 'level': '中度压力', 'suggestion': '压力水平偏高，建议学习压力管理技巧，必要时寻求心理咨询。'},
                    {'range': (12, 18), 'level': '高度压力', 'suggestion': '压力水平较高，强烈建议寻求专业心理帮助，全国心理援助热线：400-161-9995。'}
                ]
            }
        }

    def get_assessment_list(self):
        """获取所有评估类型列表"""
        return [
            {'id': k, 'title': v['title'], 'description': v['description']}
            for k, v in self.assessments.items()
        ]

    def get_assessment(self, assessment_id):
        """获取特定评估问卷"""
        return self.assessments.get(assessment_id)

    def evaluate(self, assessment_id, answers):
        """评估用户答案，返回结果"""
        assessment = self.assessments.get(assessment_id)
        if not assessment:
            return None

        total_score = 0
        detail = []

        for question, answer in zip(assessment['questions'], answers):
            detail.append({
                'question': question['text'],
                'selected': answer['text'],
                'score': answer['score']
            })
            total_score += answer['score']

        # 匹配解释
        interpretation = None
        for interp in assessment['interpretation']:
            low, high = interp['range']
            if low <= total_score <= high:
                interpretation = interp
                break

        if not interpretation:
            interpretation = assessment['interpretation'][-1]

        return {
            'assessment_title': assessment['title'],
            'total_score': total_score,
            'max_score': sum(q['options'][-1]['score'] for q in assessment['questions']),
            'level': interpretation['level'],
            'suggestion': interpretation['suggestion'],
            'detail': detail,
            'timestamp': __import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M')
        }
