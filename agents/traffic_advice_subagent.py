from langchain_core.messages import AIMessage
from schemas.schemas import WeatherState
from prompts import TRAFFIC_ADVICE_PROMPT_TEMPLATE

# 全局LLM实例，避免每次都重新创建
from llms.zhipu_llm import LLMFactory
from schemas.schemas import APIConfig
from config.settings import settings

# 创建LLM实例
llm = LLMFactory(APIConfig(zhipuai_key=settings.ZAI_API_KEY, tavily_key=settings.TAVILY_API_KEY)).create_llm()


def create_traffic_advice_subagent():
    """创建交通出行建议子agent"""

    def traffic_advice_subagent_node(state: WeatherState) -> dict:
        """交通出行建议子agent节点"""
        print("\n>>> 执行交通出行建议SubAgent")

        weather = state.get('weather_data', {})
        analysis = state.get('weather_analysis', '')
        
        # 构建交通出行建议prompt
        weather_data = f"""
- 地点：{weather.get('location')}
- 最高温度：{weather.get('high_temperature')}
- 最低温度：{weather.get('low_temperature')}
- 温度：{weather.get('temperature')}
- 湿度：{weather.get('humidity')}
- 风速：{weather.get('wind_speed')}
- 降水概率：{weather.get('precipitation')}
- 空气质量：{state.get('air_quality_data', {}).get('aqi', '未知')} ({state.get('air_quality_data', {}).get('level', '未知')})

天气分析：{analysis}
"""
        prompt = TRAFFIC_ADVICE_PROMPT_TEMPLATE.format(weather_data=weather_data)

        print("正在生成交通出行建议...")
        print("生成交通出行建议:")
        
        # 使用流式响应
        traffic_advice = ""
        for chunk in llm.stream([{"role": "user", "content": prompt}]):
            if hasattr(chunk, 'content') and chunk.content:
                traffic_advice += chunk.content
                print(chunk.content, end="", flush=True)
        
        print("\n交通出行建议生成完成")

        # 只返回自己负责的字段，避免并行执行时重复更新state字段
        return {
            "traffic_advice": traffic_advice,
            "messages": state.get("messages", []) + [
                AIMessage(content="已生成交通出行建议")
            ]
        }

    return traffic_advice_subagent_node
