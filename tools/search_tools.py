import re
from typing import Dict, Any
from datetime import datetime
from tavily import TavilyClient


class WeatherTools:
    """天气相关的工具类"""

    def __init__(self, tavily_client: TavilyClient):
        self.tavily = tavily_client
        # 常见城市列表，用于地点识别
        self.common_cities = [
            "北京", "上海", "广州", "深圳", "杭州", "南京", "成都", "重庆", "武汉", "西安",
            "天津", "苏州", "郑州", "长沙", "沈阳", "青岛", "宁波", "东莞", "无锡", "福州",
            "厦门", "哈尔滨", "济南", "大连", "昆明", "合肥", "南宁", "南昌", "贵阳", "太原",
            "石家庄", "乌鲁木齐", "兰州", "西宁", "银川", "呼和浩特", "拉萨", "海口", "三亚"
        ]

    def get_weather_by_location(self, location: str, date: str = None) -> Dict[str, Any]:
        """通过Tavily API获取天气信息"""
        try:
            if date:
                query = f"{location} {date} 天气预报 最高温度 最低温度 温度范围 湿度 风速 降水概率"
            else:
                query = f"{location} 今天天气预报 最高温度 最低温度 温度范围 湿度 风速 降水概率"

            print(f"正在查询: {query}")

            # 使用Tavily搜索天气信息
            result = self.tavily.search(
                query=query,
                search_depth="advanced",
                include_answer=True
            )

            answer = result.get('answer', '')
            print(f"Tavily返回: {answer[:200]}...")

            # 解析搜索结果
            temp_data = self._extract_temperature_range(answer)
            weather_info = {
                "location": location,
                "date": date or datetime.now().strftime("%Y-%m-%d"),
                "raw_data": answer,
                "temperature": temp_data["temperature"],
                "high_temperature": temp_data["high"],
                "low_temperature": temp_data["low"],
                "humidity": self._extract_humidity(answer),
                "wind_speed": self._extract_wind_speed(answer),
                "precipitation": self._extract_precipitation(answer)
            }

            return weather_info
        except Exception as e:
            print(f"天气查询失败: {e}")
            return {
                "location": location,
                "date": date or datetime.now().strftime("%Y-%m-%d"),
                "raw_data": f"无法获取天气数据: {str(e)}",
                "temperature": "未知",
                "high_temperature": "未知",
                "low_temperature": "未知",
                "humidity": "未知",
                "wind_speed": "未知",
                "precipitation": "未知",
                "error": str(e)
            }

    def _extract_temperature_range(self, text: str) -> dict:
        """提取温度范围信息（最高温度和最低温度）"""
        result = {"high": "未知", "low": "未知", "temperature": "未知"}

        # 模式1: 1-4°C, 2~5°C, 10-20度
        pattern1 = r'(\d+)[-~到至](\d+)[°度]?C?'
        match = re.search(pattern1, text, re.IGNORECASE)
        if match:
            low = match.group(1)
            high = match.group(2)
            result["low"] = f"{low}°C"
            result["high"] = f"{high}°C"
            result["temperature"] = f"{low}-{high}°C"
            return result

        # 模式2: 最高温度XX°C，最低温度XX°C
        pattern2_high = r'最高[温度气温]?[：:]?\s*(\d+)[°度]?C?'
        pattern2_low = r'最低[温度气温]?[：:]?\s*(\d+)[°度]?C?'
        match_high = re.search(pattern2_high, text, re.IGNORECASE)
        match_low = re.search(pattern2_low, text, re.IGNORECASE)
        if match_high and match_low:
            result["high"] = f"{match_high.group(1)}°C"
            result["low"] = f"{match_low.group(1)}°C"
            result["temperature"] = f"{match_low.group(1)}-{match_high.group(1)}°C"
            return result

        # 模式3: high of XX and low of XX (顺序可能不同)
        pattern3a = r'high(?:est)?\s+(?:of\s+)?(\d+)[°度]?C?.*?low(?:est)?\s+(?:of\s+)?(\d+)[°度]?C?'
        pattern3b = r'low(?:est)?\s+(?:of\s+)?(\d+)[°度]?C?.*?high(?:est)?\s+(?:of\s+)?(\d+)[°度]?C?'

        match = re.search(pattern3a, text, re.IGNORECASE)
        if match:
            high = match.group(1)
            low = match.group(2)
            result["high"] = f"{high}°C"
            result["low"] = f"{low}°C"
            result["temperature"] = f"{low}-{high}°C"
            return result

        match = re.search(pattern3b, text, re.IGNORECASE)
        if match:
            low = match.group(1)
            high = match.group(2)
            result["low"] = f"{low}°C"
            result["high"] = f"{high}°C"
            result["temperature"] = f"{low}-{high}°C"
            return result

        # 模式4: 只有一个温度值
        pattern4 = r'(\d+)[°度]C?'
        match = re.search(pattern4, text)
        if match:
            temp = match.group(1)
            result["temperature"] = f"{temp}°C"
            result["high"] = f"{temp}°C"
            result["low"] = f"{temp}°C"
            return result

        # 默认值
        result["temperature"] = "20°C"
        result["high"] = "20°C"
        result["low"] = "20°C"
        return result

    def _extract_humidity(self, text: str) -> str:
        """提取湿度信息"""
        patterns = [
            r'湿度[：:]?\s*(\d+)%',
            r'湿度[：:]?\s*(\d+)[%\s]',
            r'(\d+)%'
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return f"{match.group(1)}%"

        return "60%"  # 默认值

    def _extract_wind_speed(self, text: str) -> str:
        """提取风速信息"""
        patterns = [
            r'风速[：:]?\s*(\d+)[级级]',
            r'(\d+)[级级]风',
            r'风[力力][：:]?\s*(\d+)[级级]'
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return f"{match.group(1)}级"

        return "2级"  # 默认值

    def _extract_precipitation(self, text: str) -> str:
        """提取降水概率"""
        patterns = [
            r'降水[概率]?[：:]?\s*(\d+)%',
            r'降雨[概率]?[：:]?\s*(\d+)%',
            r'下雨[概率]?[：:]?\s*(\d+)%',
            r'(\d+)%\s*降水'
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return f"{match.group(1)}%"

        return "10%"  # 默认值

    def extract_location(self, query: str) -> str:
        """从查询中提取地点"""
        # 首先尝试从常见城市列表中匹配
        for city in self.common_cities:
            if city in query:
                return city
        
        # 然后尝试使用正则表达式匹配城市名
        city_pattern = r'([\u4e00-\u9fa5]{2,}(?:市|区|县)?)'
        cities = re.findall(city_pattern, query)
        if cities:
            return cities[0]
        
        # 默认返回北京
        return "北京"
