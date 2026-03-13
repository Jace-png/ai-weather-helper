import re
from datetime import datetime, timedelta
from langchain_core.messages import AIMessage
from schemas.schemas import WeatherState


def create_weather_agent(weather_tools):
    """创建天气查询agent"""

    def weather_agent_node(state: WeatherState) -> WeatherState:
        """天气查询agent节点"""
        print("\n>>> 执行天气查询Agent")

        query = state.get('query', '')

        # 解析查询中的地点
        # 使用WeatherTools的extract_location方法来提取地点
        location = weather_tools.extract_location(query)
        print(f"使用工具提取的地点: {location}")

        # 解析日期
        date = datetime.now().strftime("%Y-%m-%d")
        if "明天" in query:
            date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        elif "后天" in query:
            date = (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d")

        print(f"解析结果 - 地点: {location}, 日期: {date}")

        # 获取天气数据
        weather_data = weather_tools.get_weather_by_location(location, date)

        # 只返回自己负责的字段，保留email相关字段
        return {
            "location": location,
            "date": date,
            "weather_data": weather_data,
            "status": "weather_fetched",
            "email_address": state.get("email_address", ""),
            "email_sent": state.get("email_sent", False),
            "messages": state.get("messages", []) + [
                AIMessage(content=f"已获取{location}的天气数据")
            ]
        }

    return weather_agent_node
