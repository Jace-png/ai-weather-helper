from langchain_core.messages import AIMessage
from schemas.schemas import WeatherState, APIConfig
from prompts import ANALYSIS_PROMPT_TEMPLATE
from llms.zhipu_llm import LLMFactory
from config.settings import settings


def create_analysis_agent():
    """创建分析agent"""
    # 创建LLM实例
    llm = LLMFactory(APIConfig(zhipuai_key=settings.ZAI_API_KEY, tavily_key=settings.TAVILY_API_KEY)).create_llm()

    def analysis_agent_node(state: WeatherState) -> WeatherState:
        """分析agent节点"""
        print("\n>>> 执行天气分析Agent")

        weather = state.get('weather_data', {})
        # print("--weather---------")
        # print(weather)

        # 构建天气分析prompt
        weather_data = f"""
地点：{weather.get('location')}
日期：{weather.get('date')}
最高温度：{weather.get('high_temperature')}
最低温度：{weather.get('low_temperature')}
温度：{weather.get('temperature')}
湿度：{weather.get('humidity')}
风速：{weather.get('wind_speed')}
降水概率：{weather.get('precipitation')}
详细数据：{weather.get('raw_data')}
"""
        prompt = ANALYSIS_PROMPT_TEMPLATE.format(weather_data=weather_data)

        print("正在调用GLM-5进行分析...")
        print("生成分析结果:")
        
        # 使用非流式的方式，直接调用invoke方法
        response_content = ""
        try:
            response = llm.invoke([{"role": "user", "content": prompt}])
            response_content = response.content
            print(response_content)
        except Exception as e:
            print(f"invoke方法执行失败: {e}")
            response_content = "天气分析获取失败"
        
        print("\n分析完成")

        # 只返回自己负责的字段，保留email相关字段
        return {
            "weather_analysis": response_content,
            "email_address": state.get("email_address", ""),
            "email_sent": state.get("email_sent", False),
            "messages": state.get("messages", []) + [
                AIMessage(content="已完成天气分析")
            ]
        }

    return analysis_agent_node
