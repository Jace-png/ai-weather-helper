from tavily import TavilyClient
import traceback
from config.settings import settings
from sub.graph.nested_graph import NestedGraph

# 配置API密钥
TAVILY_API_KEY = settings.TAVILY_API_KEY


def test_nested_graph():
    """测试嵌套图"""
    print("=" * 60)
    print("🧪 测试嵌套图功能")
    print("=" * 60)

    # 初始化Tavily客户端
    tavily_client = TavilyClient(api_key=TAVILY_API_KEY)

    # 创建嵌套图实例
    nested_graph = NestedGraph(tavily_client)

    # 构建初始状态
    initial_state = {
        "location": "北京",
        "date": "2026-03-11",
        "main_result": "",
        "subgraph1_result": "",
        "subgraph2_result": ""
    }

    print(f"\n测试参数:")
    print(f"📍 地点: {initial_state['location']}")
    print(f"📅 日期: {initial_state['date']}")
    print("\n⏳ 开始执行嵌套图...")

    try:
        # 执行嵌套图
        result = nested_graph.invoke(initial_state)

        print("\n" + "=" * 50)
        print("✅ 嵌套图执行成功!")
        print("=" * 50)

        # 打印结果
        print(f"\n主图结果:")
        print(result.get("main_result", "无结果"))

        print(f"\n子图1结果:")
        print(result.get("subgraph1_result", "无结果"))

        print(f"\n子图2结果:")
        print(result.get("subgraph2_result", "无结果"))

        print("\n" + "=" * 50)
        print("测试完成")
        print("=" * 50)

    except Exception as e:
        print(f"\n❌ 嵌套图执行失败: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    test_nested_graph()
