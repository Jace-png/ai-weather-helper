# 用户提示模板

LIFE_INDEX_PROMPT_TEMPLATE = """基于以下天气数据，提供详细的生活指数和建议：

天气数据：
- 地点：{location}
- 日期：{date}
- 温度：{temperature}
- 最高温度：{high_temperature}
- 最低温度：{low_temperature}
- 湿度：{humidity}
- 风速：{wind_speed}
- 降水概率：{precipitation}
- 空气质量：{air_quality} ({air_quality_level})

天气分析：{analysis}

请提供详细的生活指数和建议，包括：
1. 紫外线指数及防晒建议
2. 洗车指数及洗车建议
3. 运动指数及运动建议
4. 穿衣指数及穿衣建议
5. 感冒指数及健康建议
6. 旅游指数及旅游建议"""

ANALYSIS_PROMPT_TEMPLATE = """请分析以下天气数据，给出简洁的天气特点总结：

天气数据：
{weather_data}

要求：
1. 总结天气特点
2. 语言简洁明了
3. 突出重点信息
4. 适合作为邮件内容"""

TRAVEL_ADVICE_PROMPT_TEMPLATE = """基于以下天气数据，给出实用的出行建议：

天气数据：
{weather_data}

要求：
1. 提供详细的出行建议
2. 考虑天气对出行的影响
3. 给出具体的注意事项
4. 语言简洁实用"""

CLOTHING_ADVICE_PROMPT_TEMPLATE = """基于以下天气数据，给出详细的穿衣搭配建议：

天气数据：
{weather_data}

要求：
1. 提供详细的穿衣建议
2. 考虑温度、湿度等因素
3. 给出具体的搭配方案
4. 语言简洁实用"""

TRAFFIC_ADVICE_PROMPT_TEMPLATE = """基于以下天气数据，给出详细的交通出行建议：

天气数据：
{weather_data}

要求：
1. 提供详细的交通出行建议
2. 考虑天气对交通的影响
3. 给出具体的路线和交通方式建议
4. 语言简洁实用"""
