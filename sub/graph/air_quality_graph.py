from typing import Dict, Any
import re
from langgraph.graph import StateGraph, END
from tavily import TavilyClient

from sub.graph.base_graph import BaseSubGraph


class AirQualityState(Dict[str, Any]):
    """空气质量分析状态"""
    location: str
    date: str
    air_quality_data: Dict[str, Any]
    air_quality_analysis: str


class AirQualityGraph(BaseSubGraph):
    """空气质量分析子图"""

    def __init__(self, tavily_client: TavilyClient):
        super().__init__("air_quality")
        self.tavily = tavily_client

    def build(self) -> StateGraph:
        """构建空气质量分析子图"""
        builder = StateGraph(AirQualityState)

        # 添加节点
        builder.add_node("get_air_quality", self.get_air_quality)
        builder.add_node("analyze_air_quality", self.analyze_air_quality)

        # 设置边
        builder.set_entry_point("get_air_quality")
        builder.add_edge("get_air_quality", "analyze_air_quality")
        builder.add_edge("analyze_air_quality", END)

        return builder

    def get_air_quality(self, state: AirQualityState) -> AirQualityState:
        """获取空气质量数据"""
        location = state.get('location', '')
        date = state.get('date', '')

        print(f">>> 执行空气质量查询 - 地点: {location}")

        # 使用Tavily搜索空气质量信息
        query = f"{location} {date} 空气质量 AQI 指数 污染 等级"
        print(f"正在查询空气质量: {query}")

        try:
            result = self.tavily.search(
                query=query,
                search_depth="advanced",
                include_answer=True
            )

            answer = result.get('answer', '')
            print(f"Tavily返回空气质量数据: {answer[:200]}...")

            # 解析空气质量数据
            air_quality_data = {
                "location": location,
                "date": date,
                "raw_data": answer,
                "aqi": self._extract_aqi(answer),
                "level": self._extract_air_quality_level(answer),
                "pollutants": self._extract_pollutants(answer)
            }

            return {
                **state,
                "air_quality_data": air_quality_data
            }
        except Exception as e:
            print(f"空气质量查询失败: {e}")
            return {
                **state,
                "air_quality_data": {
                    "location": location,
                    "date": date,
                    "raw_data": f"无法获取空气质量数据: {str(e)}",
                    "aqi": "未知",
                    "level": "未知",
                    "pollutants": "未知"
                }
            }

    def analyze_air_quality(self, state: AirQualityState) -> AirQualityState:
        """分析空气质量并提供建议"""
        air_quality = state.get('air_quality_data', {})
        aqi = air_quality.get('aqi', '未知')
        level = air_quality.get('level', '未知')

        print("正在分析空气质量...")

        # 生成空气质量分析和建议
        analysis = self._generate_air_quality_analysis(air_quality)

        return {
            **state,
            "air_quality_analysis": analysis
        }

    def _extract_aqi(self, text: str) -> str:
        """提取AQI指数"""
        patterns = [
            r'AQI[：:]?\s*(\d+)',
            r'空气质量指数[：:]?\s*(\d+)',
            r'指数[：:]?\s*(\d+)',
            r'(\d+)\s*AQI'
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)

        # 尝试找任何数字
        numbers = re.findall(r'\d+', text)
        if numbers:
            return numbers[0]

        return "未知"

    def _extract_air_quality_level(self, text: str) -> str:
        """提取空气质量等级"""
        level_patterns = [
            r'(优|良|轻度污染|中度污染|重度污染|严重污染)',
            r'level\s+(\w+)',
            r'quality\s+(\w+)'
        ]

        for pattern in level_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)

        return "未知"

    def _extract_pollutants(self, text: str) -> str:
        """提取主要污染物"""
        pollutants = re.findall(r'(PM2\.5|PM10|SO2|NO2|O3|CO)', text, re.IGNORECASE)
        if pollutants:
            return ", ".join(set(pollutants))
        return "未知"

    def _generate_air_quality_analysis(self, air_quality: Dict[str, Any]) -> str:
        """生成空气质量分析和建议"""
        aqi = air_quality.get('aqi', '未知')
        level = air_quality.get('level', '未知')
        pollutants = air_quality.get('pollutants', '未知')

        analysis = f"空气质量分析：\n"
        analysis += f"- AQI指数: {aqi}\n"
        analysis += f"- 空气质量等级: {level}\n"
        analysis += f"- 主要污染物: {pollutants}\n\n"

        # 根据AQI指数提供健康建议
        try:
            aqi_value = int(aqi)
            if aqi_value <= 50:
                analysis += "**健康建议：**\n"
                analysis += "- 空气质量优，非常适合户外活动\n"
                analysis += "- 可以正常进行各种户外运动\n"
                analysis += "- 敏感人群也可正常活动"
            elif aqi_value <= 100:
                analysis += "**健康建议：**\n"
                analysis += "- 空气质量良好，适合大多数人户外活动\n"
                analysis += "- 极少数异常敏感人群应减少户外活动"
            elif aqi_value <= 150:
                analysis += "**健康建议：**\n"
                analysis += "- 空气质量轻度污染\n"
                analysis += "- 敏感人群应减少户外活动\n"
                analysis += "- 一般人群可正常活动"
            elif aqi_value <= 200:
                analysis += "**健康建议：**\n"
                analysis += "- 空气质量中度污染\n"
                analysis += "- 敏感人群应避免户外活动\n"
                analysis += "- 一般人群应减少户外活动"
            elif aqi_value <= 300:
                analysis += "**健康建议：**\n"
                analysis += "- 空气质量重度污染\n"
                analysis += "- 所有人群应避免户外活动\n"
                analysis += "- 外出时应佩戴防护口罩"
            else:
                analysis += "**健康建议：**\n"
                analysis += "- 空气质量严重污染\n"
                analysis += "- 所有人群应停止户外活动\n"
                analysis += "- 必须外出时应佩戴专业防护口罩"
        except:
            analysis += "**健康建议：**\n"
            analysis += "- 无法获取具体AQI数据\n"
            analysis += "- 请参考当地环保部门发布的空气质量信息"

        return analysis
