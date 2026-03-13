from langchain_core.messages import AIMessage
from schemas.schemas import WeatherState


def create_formatting_agent():
    """创建格式化agent（不使用LLM，直接格式化）"""

    def formatting_agent_node(state: WeatherState) -> WeatherState:
        """格式化agent节点"""
        print("\n>>> 执行消息格式化Agent")

        weather = state.get('weather_data', {})
        travel_advice = state.get('travel_advice', '暂无建议')
        traffic_advice = state.get('traffic_advice', '暂无建议')
        clothing_advice = state.get('clothing_advice', '暂无建议')
        life_index_advice = state.get('life_index_advice', '暂无建议')
        analysis = state.get('weather_analysis', '')
        air_quality_data = state.get('air_quality_data', {})
        air_quality_analysis = state.get('air_quality_analysis', '')

        # 根据温度确定主题（同时使用最高温度和最低温度）
        high_temp = weather.get('high_temperature', '20°C')
        low_temp = weather.get('low_temperature', '20°C')

        def extract_temp(temp_str):
            try:
                return int(''.join(filter(str.isdigit, temp_str.split('-')[0])))
            except:
                return 20

        high_value = extract_temp(high_temp)
        low_value = extract_temp(low_temp)

        # 计算平均温度，综合判断
        avg_temp = (high_value + low_value) / 2

        # 判断逻辑：同时考虑最高温和最低温
        if high_value > 30:
            theme_color = "#ff6b6b"
            theme_icon = "🔥"
            theme_text = "炎热"
        elif high_value > 28 or avg_temp > 25:
            theme_color = "#ff6b6b"
            theme_icon = "☀️"
            theme_text = "炎热"
        elif low_value < 0 or avg_temp < 5:
            theme_color = "#6b9fff"
            theme_icon = "❄️"
            theme_text = "寒冷"
        elif low_value < 5 or avg_temp < 10:
            theme_color = "#6b9fff"
            theme_icon = "❄️"
            theme_text = "寒冷"
        elif avg_temp < 18:
            theme_color = "#6bc96b"
            theme_icon = "🌤️"
            theme_text = "凉爽"
        else:
            theme_color = "#ffd966"
            theme_icon = "⛅"
            theme_text = "温暖"

        # 构建美观的HTML，使用通用的HTML元素
        # 空气质量分析部分
        air_quality_html = ""
        if air_quality_analysis:
            air_quality_html = f"""
        <div class="analysis-section">
            <h2 class="section-title">
                <span class="emoji">🌬️</span> 空气质量分析
            </h2>
            <div class="section-content">
                {air_quality_analysis}
            </div>
        </div>
"""

        # 构建HTML，注意转义CSS中的花括号
        formatted_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            line-height: 1.6;
            color: #2c3e50;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f7fa;
        }}
        .container {{
            background-color: white;
            border-radius: 24px;
            overflow: hidden;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }}
        .header {{
            background: linear-gradient(135deg, {theme_color}15, {theme_color}30);
            padding: 30px 20px;
            text-align: center;
            border-bottom: 3px solid {theme_color};
        }}
        .header h1 {{
            margin: 0;
            font-size: 28px;
            color: {theme_color};
            font-weight: 600;
        }}
        .weather-icon {{
            font-size: 64px;
            margin: 15px 0 10px;
        }}
        .date-info {{
            color: #7f8c8d;
            font-size: 16px;
            margin-bottom: 20px;
        }}
        .weather-summary {{
            background-color: #f8f9fa;
            padding: 15px;
            margin: 0 20px 20px;
            border-radius: 16px;
            color: {theme_color};
            font-weight: 500;
        }}
        .weather-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 15px;
            padding: 20px;
        }}
        .weather-item {{
            background: linear-gradient(135deg, {theme_color}08, {theme_color}15);
            padding: 20px;
            border-radius: 16px;
            text-align: center;
        }}
        .weather-label {{
            font-size: 14px;
            color: #7f8c8d;
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 5px;
        }}
        .weather-value {{
            font-size: 24px;
            font-weight: 700;
            color: {theme_color};
        }}
        .analysis-section {{
            padding: 20px;
            border-bottom: 1px solid #ecf0f1;
        }}
        .section-title {{
            font-size: 20px;
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        .section-content {{
            background-color: #f8f9fa;
            padding: 20px;
            border-radius: 16px;
            color: #34495e;
            line-height: 1.8;
            border-left: 4px solid {theme_color};
        }}
        .advice-section {{
            padding: 20px;
        }}
        .advice-card {{
            background-color: white;
            border: 1px solid #ecf0f1;
            border-radius: 16px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.02);
        }}
        .advice-card h3 {{
            color: {theme_color};
            font-size: 18px;
            margin-top: 0;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid {theme_color}20;
        }}
        .advice-card p {{
            margin: 0;
            white-space: pre-line;
            color: #34495e;
        }}
        .footer {{
            background-color: #f8f9fa;
            padding: 20px;
            text-align: center;
            color: #7f8c8d;
            font-size: 14px;
            border-top: 1px solid #ecf0f1;
        }}
        .emoji {{
            font-size: 24px;
            margin-right: 8px;
            vertical-align: middle;
        }}
        @media (max-width: 480px) {{
            .weather-grid {{
                grid-template-columns: 1fr;
            }}
            .header h1 {{
                font-size: 24px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🌤️ 每日天气报告</h1>
            <div class="weather-icon">{theme_icon}</div>
            <div class="date-info">{weather.get('date', '未知日期')} · {theme_text}天气</div>
        </div>

        <div class="weather-summary">
            📊 今日天气概况：{analysis[:100]}...
        </div>

        <div class="weather-grid">
            <div class="weather-item">
                <div class="weather-label">
                    <span>🌡️</span> 温度
                </div>
                <div class="weather-value">{weather.get('temperature', '未知')}</div>
            </div>
            <div class="weather-item">
                <div class="weather-label">
                    <span>⬆️</span> 最高温度
                </div>
                <div class="weather-value">{weather.get('high_temperature', '未知')}</div>
            </div>
            <div class="weather-item">
                <div class="weather-label">
                    <span>⬇️</span> 最低温度
                </div>
                <div class="weather-value">{weather.get('low_temperature', '未知')}</div>
            </div>
            <div class="weather-item">
                <div class="weather-label">
                    <span>💧</span> 湿度
                </div>
                <div class="weather-value">{weather.get('humidity', '未知')}</div>
            </div>
            <div class="weather-item">
                <div class="weather-label">
                    <span>💨</span> 风速
                </div>
                <div class="weather-value">{weather.get('wind_speed', '未知')}</div>
            </div>
            <div class="weather-item">
                <div class="weather-label">
                    <span>☔</span> 降水概率
                </div>
                <div class="weather-value">{weather.get('precipitation', '未知')}</div>
            </div>
        </div>

        <div class="analysis-section">
            <h2 class="section-title">
                <span class="emoji">📋</span> 天气分析
            </h2>
            <div class="section-content">
                {analysis}
            </div>
        </div>

{air_quality_html}

        <div class="advice-section">
            <div class="advice-card">
                <h3>🚗 出行建议</h3>
                <p>{travel_advice}</p>
            </div>

            <div class="advice-card">
                <h3>🚦 交通出行建议</h3>
                <p>{traffic_advice}</p>
            </div>

            <div class="advice-card">
                <h3>👔 穿衣建议</h3>
                <p>{clothing_advice}</p>
            </div>

            <div class="advice-card">
                <h3>📊 生活指数建议</h3>
                <p>{life_index_advice}</p>
            </div>
        </div>

        <div class="footer">
            <p>✨ 祝您度过愉快的一天！</p>
            <p style="font-size: 12px; margin-top: 10px;">本报告由AI天气助手生成 · 数据仅供参考</p>
        </div>
    </div>
</body>
</html>"""

        # 只返回自己负责的字段，保留email相关字段
        return {
            "formatted_message": formatted_html,
            "email_address": state.get("email_address", ""),
            "email_sent": state.get("email_sent", False),
            "messages": state.get("messages", []) + [
                AIMessage(content="消息格式化完成")
            ]
        }

    return formatting_agent_node
