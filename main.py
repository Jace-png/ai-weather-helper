# -*- coding: utf-8 -*-
import traceback
from deepagents import create_deep_agent, CompiledSubAgent
from deepagents.middleware.subagents import SubAgentMiddleware
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage
from deepagents.middleware import  FilesystemMiddleware  # 手动导入默认

from tavily import TavilyClient
from config.settings import settings
from llms.zhipu_llm import LLMFactory

from agents.analysis_agent import create_analysis_agent
from agents.clothing_advice_agent import create_clothing_advice_agent
from agents.email_agent import create_email_agent
from agents.formatting_agent import create_formatting_agent
from agents.travel_advice_agent import create_travel_advice_agent
from agents.traffic_advice_subagent import create_traffic_advice_subagent
from agents.weather_agent import create_weather_agent

from sub.graph.air_quality_graph import AirQualityGraph

from schemas.schemas import WeatherState, APIConfig

from tools.email_tools import EmailTools
from tools.search_tools import WeatherTools

from prompts import WEATHER_ASSISTANT_PROMPT, LIFE_INDEX_ADVISOR_PROMPT, LIFE_INDEX_PROMPT_TEMPLATE

# 配置API密钥
TAVILY_API_KEY = settings.TAVILY_API_KEY  # 请替换为实际的Tavily API密钥
GLM_API_KEY = settings.ZAI_API_KEY  # 请替换为实际的GLM API密钥
SMTP_CONFIG = {
    "server": settings.SMTP_SERVER,
    "port": settings.SMTP_SERVER_PORT,
    "username": settings.EMAIL_SENDER,  # 请替换为实际邮箱
    "password": settings.EMAIL_PASSWORD  # 请替换为实际密码
}
checkpointer = MemorySaver()  # 或 PostgresSaver 等


# ============= 构建Graph =============
def build_weather_graph(weather_tools, email_tools, air_quality_graph=None):
    """构建完整的天气查询图"""

    # 创建LLM实例
    llm = LLMFactory(APIConfig(zhipuai_key=GLM_API_KEY, tavily_key=TAVILY_API_KEY)).create_llm()

    # 创建agent节点
    weather_agent = create_weather_agent(weather_tools)
    analysis_agent = create_analysis_agent()
    travel_advice_agent = create_travel_advice_agent()
    traffic_advice_subagent = create_traffic_advice_subagent()
    clothing_advice_agent = create_clothing_advice_agent()
    formatting_agent = create_formatting_agent()
    email_agent = create_email_agent(email_tools)

    # 生活指数分析节点
    def life_index_agent_node(state):
        """生活指数分析节点"""
        print("\n>>> 执行生活指数分析Agent")

        weather = state.get('weather_data', {})
        analysis = state.get('weather_analysis', '')
        air_quality = state.get('air_quality_data', {})
        # 从state中获取正确的地点，而不是从weather_data中
        location = state.get('location', weather.get('location', '北京'))
        date = state.get('date', weather.get('date', ''))

        # 构建生活指数查询prompt
        prompt = LIFE_INDEX_PROMPT_TEMPLATE.format(
            location=location,
            date=date,
            temperature=weather.get('temperature'),
            high_temperature=weather.get('high_temperature'),
            low_temperature=weather.get('low_temperature'),
            humidity=weather.get('humidity'),
            wind_speed=weather.get('wind_speed'),
            precipitation=weather.get('precipitation'),
            air_quality=air_quality.get('aqi', '未知'),
            air_quality_level=air_quality.get('level', '未知'),
            analysis=analysis
        )

        # 使用非流式的方式，直接调用invoke方法
        print("正在生成生活指数建议...")
        life_index_advice = ""
        # print("生成生活指数建议中...")

        try:
            # print("使用invoke方法获取生活指数建议...")
            response = llm.invoke([{"role": "user", "content": "请提供详细的生活指数和建议：\n" + prompt}])
            life_index_advice = response.content
            print(life_index_advice)
        except Exception as e:
            print("invoke方法执行失败: " + str(e))
            # 如果invoke方法也失败，使用默认值
            life_index_advice = "生活指数建议获取失败"
            print(life_index_advice)

        print("\n生活指数建议生成完成")

        # 只返回自己负责的字段，保留email相关字段
        return {
            "life_index_advice": life_index_advice,
            "email_address": state.get("email_address", ""),
            "email_sent": state.get("email_sent", False),
            "messages": state.get("messages", []) + [
                AIMessage(content="已生成生活指数建议")
            ]
        }

    # 空气质量分析节点
    def air_quality_agent_node(state):
        """空气质量分析节点"""
        if air_quality_graph:
            print("\n>>> 执行空气质量分析Agent")
            air_quality_result = air_quality_graph.invoke({
                "location": state.get('location', ''),
                "date": state.get('date', '')
            })
            # 只返回自己负责的字段，保留email相关字段
            return {
                "air_quality_data": air_quality_result.get('air_quality_data', {}),
                "air_quality_analysis": air_quality_result.get('air_quality_analysis', ''),
                "email_address": state.get("email_address", ""),
                "email_sent": state.get("email_sent", False),
                "messages": state.get("messages", []) + [
                    AIMessage(content="已完成空气质量分析")
                ]
            }
        # 如果没有空气质量图，只返回messages，保留email相关字段
        return {
            "email_address": state.get("email_address", ""),
            "email_sent": state.get("email_sent", False),
            "messages": state.get("messages", []) + [
                AIMessage(content="跳过空气质量分析")
            ]
        }

    # 构建图
    builder = StateGraph(WeatherState)

    # 添加节点
    builder.add_node("weather_agent", weather_agent)
    builder.add_node("analysis_agent", analysis_agent)
    builder.add_node("air_quality_agent", air_quality_agent_node)
    builder.add_node("life_index_agent", life_index_agent_node)
    builder.add_node("travel_advice_agent", travel_advice_agent)
    builder.add_node("traffic_advice_subagent", traffic_advice_subagent)
    builder.add_node("clothing_advice_agent", clothing_advice_agent)
    builder.add_node("formatting_agent", formatting_agent)
    builder.add_node("email_agent", email_agent)

    # 设置边
    builder.set_entry_point("weather_agent")
    builder.add_edge("weather_agent", "analysis_agent")
    builder.add_edge("analysis_agent", "air_quality_agent")
    builder.add_edge("air_quality_agent", "life_index_agent")

    # 处理出行建议和交通建议
    builder.add_edge("life_index_agent", "travel_advice_agent")
    builder.add_edge("travel_advice_agent", "traffic_advice_subagent")

    # 处理穿衣建议
    builder.add_edge("traffic_advice_subagent", "clothing_advice_agent")

    # 汇总到格式化节点
    builder.add_edge(["traffic_advice_subagent", "clothing_advice_agent"], "formatting_agent")

    builder.add_edge("formatting_agent", "email_agent")
    builder.add_edge("email_agent", END)

    return builder.compile()


# ============= DeepAgent 主类 =============
class WeatherDeepAgent:
    """使用DeepAgent构建的天气助手"""

    def __init__(self):
        print("正在初始化天气助手...")

        # 初始化客户端
        self.tavily_client = TavilyClient(api_key=TAVILY_API_KEY)

        # 初始化工具
        self.weather_tools = WeatherTools(self.tavily_client)
        self.email_tools = EmailTools(SMTP_CONFIG)

        # 初始化空气质量分析子图
        self.air_quality_graph = AirQualityGraph(self.tavily_client)

        llm = LLMFactory(APIConfig(zhipuai_key=GLM_API_KEY, tavily_key=TAVILY_API_KEY)).create_llm()

        # 构建图
        self.graph = build_weather_graph(self.weather_tools, self.email_tools, self.air_quality_graph)

        # 使用CompiledSubAgent将graph转换为subagent
        subagent = CompiledSubAgent(
            name="WeatherSubAgent",
            description="天气查询和分析子Agent",
            runnable=self.graph
        )

        # 创建MemorySaver作为checkpointer
        checkpointer = MemorySaver()
        
        # 使用create_deep_agent创建deepagent，直接使用subagents参数
        self.agent = create_deep_agent(
            model=llm,
            checkpointer=checkpointer,  # 主代理持久化
            subagents=[subagent],
            system_prompt=WEATHER_ASSISTANT_PROMPT
        )

        print("天气助手初始化完成")

    def process_request(self, query, email):
        """处理用户请求"""
        try:
            print("\n开始处理请求: " + query)
            print("接收邮箱: " + email)

            # 构建初始状态，包含messages字段
            initial_state = {
                "messages": [
                    {"role": "user", "content": query + "，邮箱地址：" + email}
                ]
            }

            print("开始执行工作流...")
            # 使用self.agent（deepagent）获取结果
            # 将initial_state作为输入参数传递
            print("deepagent输入: " + str(initial_state))
            # 添加config参数，包含thread_id
            config = {"configurable": {"thread_id": "weather_query_thread"}}
            result = self.agent.invoke(initial_state, config=config)
            print("使用self.agent成功获取结果")
            print("工作流执行完成")

            # 处理返回结果
            # 检查结果是否包含messages
            if 'messages' in result:
                # 获取最后一条消息作为结果
                last_message = result['messages'][-1]
                return {
                    "success": True,
                    "message": "✅ 天气报告已生成并发送到您的邮箱",
                    "data": {
                        "response": last_message.content,
                        "email": email
                    }
                }
            else:
                return {
                    "success": False,
                    "message": "❌ 处理失败: 无法获取响应结果",
                    "data": {
                        "error": "无法获取响应结果",
                        "email": email
                    }
                }

        except Exception as e:
            print("系统错误: " + str(e))
            traceback.print_exc()
            return {
                "success": False,
                "message": "❌ 系统错误: " + str(e),
                "data": None
            }


# ============= 使用示例 =============
def main():
    """主函数 - 使用示例"""

    print("=" * 60)
    print("🌤️  AI天气助手系统")
    print("=" * 60)

    # 检查配置
    print("\n📋 配置检查:")
    if TAVILY_API_KEY != "your-tavily-api-key":
        print("  ✅ Tavily API 已配置")
    else:
        print("  ⚠️  Tavily API 未配置 - 将使用模拟数据")

    if GLM_API_KEY != "your-glm-api-key":
        print("  ✅ GLM API 已配置")
    else:
        print("  ⚠️  GLM API 未配置 - 将使用模拟建议")

    if SMTP_CONFIG['username'] != "your-email@qq.com":
        print("  ✅ 邮箱配置已设置")
    else:
        print("  ⚠️  邮箱未配置 - 邮件功能将不可用")

    # print("\n按回车键继续...")
    # input()  # 注释掉用户输入，让程序自动执行
    print("\n自动继续执行...")

    try:
        # 创建天气助手实例
        weather_assistant = WeatherDeepAgent()

        print("\n" + "=" * 50)
        print("✅ 欢迎使用AI天气助手！")
        print("正在处理天气查询请求...")
        print("=" * 50)

        print("\n" + "-" * 40)
        # 使用用户输入的查询和邮箱
        query = input("请输入天气查询请求（例如：北京今天天气怎么样）: ")
        email = input("请输入接收邮件的邮箱地址: ")

        # 检查输入是否为空
        if not query:
            print("❌ 错误：天气查询请求不能为空")
            return
        if not email:
            print("❌ 错误：邮箱地址不能为空")
            return

        print("📝 查询: " + query)
        print("📧 邮箱: " + email)
        print("\n⏳ 正在处理您的请求，请稍候...")
        print("-" * 40)

        # 处理请求
        result = weather_assistant.process_request(query, email)

        print("\n" + "=" * 40)
        print(result['message'])
        if result.get('data'):
            if result['success']:
                print("📍 地点: " + str(result['data'].get('location', '未知')))
                print("📅 日期: " + str(result['data'].get('date', '未知')))
                weather = result['data'].get('weather', {})
                print("🌡️ 温度: " + str(weather.get('temperature', '未知')))
                print("⬆️ 最高温度: " + str(weather.get('high_temperature', '未知')))
                print("⬇️ 最低温度: " + str(weather.get('low_temperature', '未知')))
                print("📊 天气概况: " + str(result['data'].get('analysis', '未知')))

                # 显示空气质量分析
                air_quality = result['data'].get('air_quality', {})
                if air_quality:
                    print("🌬️ 空气质量: " + str(air_quality.get('aqi', '未知')) + " (" + str(air_quality.get('level', '未知')) + ")")
                    print("🔍 空气质量分析: " + str(result['data'].get('air_quality_analysis', '未知')))

                # 显示交通出行建议
                traffic_advice = result['data'].get('traffic_advice', '')
                if traffic_advice:
                    print("🚦 交通出行建议: " + traffic_advice)

                # 显示生活指数建议
                life_index_advice = result['data'].get('life_index_advice', '')
                if life_index_advice:
                    print("📊 生活指数建议: " + life_index_advice)
            else:
                if result['data'].get('location'):
                    print("📍 地点: " + str(result['data'].get('location')))
                    print("📅 日期: " + str(result['data'].get('date')))
        print("=" * 40)
        print("\n程序执行完成，即将退出...")

    except Exception as e:
        print("\n❌ 初始化失败: " + str(e))
        print("\n请检查:")
        print("1. API密钥是否正确配置")
        print("2. 网络连接是否正常")
        print("3. 依赖包是否安装完整")


if __name__ == "__main__":
    main()
