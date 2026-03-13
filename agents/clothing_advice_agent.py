from langchain_core.messages import AIMessage
from schemas.schemas import WeatherState, APIConfig
from prompts import CLOTHING_ADVICE_PROMPT_TEMPLATE
from llms.zhipu_llm import LLMFactory
from config.settings import settings


def create_clothing_advice_agent():
    """创建穿衣建议agent"""
    # 创建LLM实例
    llm = LLMFactory(APIConfig(zhipuai_key=settings.ZAI_API_KEY, tavily_key=settings.TAVILY_API_KEY)).create_llm()

    def clothing_advice_agent_node(state: WeatherState) -> WeatherState:
        """穿衣建议agent节点"""
        print("\n>>> 执行穿衣建议Agent")

        weather = state.get('weather_data', {})
        analysis = state.get('weather_analysis', '')

        # 构建穿衣建议prompt
        weather_data = f"""
- 最高温度：{weather.get('high_temperature')}
- 最低温度：{weather.get('low_temperature')}
- 温度：{weather.get('temperature')}
- 湿度：{weather.get('humidity')}
- 风速：{weather.get('wind_speed')}
- 降水概率：{weather.get('precipitation')}

天气分析：{analysis}
"""
        prompt = CLOTHING_ADVICE_PROMPT_TEMPLATE.format(weather_data=weather_data)

        print("正在生成穿衣建议...")
        print("生成穿衣建议:")
        
        # 使用非流式的方式，直接调用invoke方法
        advice = ""
        try:
            response = llm.invoke([{"role": "user", "content": prompt}])
            advice = response.content
            print(advice)
        except Exception as e:
            print(f"invoke方法执行失败: {e}")
            advice = "穿衣建议获取失败"
        
        print("\n穿衣建议生成完成")

        # 只返回自己负责的字段，避免并行执行时重复更新state字段
        return {
            "clothing_advice": advice,
            "messages": state.get("messages", []) + [
                AIMessage(content="已生成穿衣建议")
            ]
        }

    return clothing_advice_agent_node
