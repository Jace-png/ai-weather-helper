from langchain_core.messages import AIMessage
from schemas.schemas import WeatherState, APIConfig
from prompts import TRAVEL_ADVICE_PROMPT_TEMPLATE
from llms.zhipu_llm import LLMFactory
from config.settings import settings


def create_travel_advice_agent():
    """创建出行建议agent"""
    # 创建LLM实例
    llm = LLMFactory(APIConfig(zhipuai_key=settings.ZAI_API_KEY, tavily_key=settings.TAVILY_API_KEY)).create_llm()

    def travel_advice_agent_node(state: WeatherState) -> WeatherState:
        """出行建议agent节点"""
        print("\n>>> 执行出行建议Agent")

        weather = state.get('weather_data', {})
        analysis = state.get('weather_analysis', '')

        # 构建出行建议prompt
        weather_data = f"""
- 地点：{weather.get('location')}
- 最高温度：{weather.get('high_temperature')}
- 最低温度：{weather.get('low_temperature')}
- 温度：{weather.get('temperature')}
- 湿度：{weather.get('humidity')}
- 风速：{weather.get('wind_speed')}
- 降水概率：{weather.get('precipitation')}

天气分析：{analysis}
"""
        prompt = TRAVEL_ADVICE_PROMPT_TEMPLATE.format(weather_data=weather_data)

        print("正在生成出行建议...")
        print("生成出行建议:")
        
        advice = ""
        try:
            response = llm.invoke([{"role": "user", "content": prompt}])
            advice = response.content
            print(advice)
        except Exception as e:
            print(f"invoke方法执行失败: {e}")
            advice = "出行建议获取失败"
        
        print("\n出行建议生成完成")

        # 只返回自己负责的字段，保留email相关字段
        return {
            "travel_advice": advice,
            "email_address": state.get("email_address", ""),
            "email_sent": state.get("email_sent", False),
            "messages": state.get("messages", []) + [
                AIMessage(content="已生成出行建议")
            ]
        }

    return travel_advice_agent_node
