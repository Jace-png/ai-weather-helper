from typing import Dict, Any
from langgraph.graph import StateGraph, END
from tavily import TavilyClient

from sub.graph.base_graph import BaseSubGraph


class NestedState(Dict[str, Any]):
    """嵌套图状态"""
    location: str
    date: str
    main_result: str
    subgraph1_result: str
    subgraph2_result: str


class SubGraph1(BaseSubGraph):
    """子图1 - 天气分析"""

    def __init__(self, tavily_client: TavilyClient):
        super().__init__("subgraph1")
        self.tavily = tavily_client

    def build(self) -> StateGraph:
        """构建子图1"""
        builder = StateGraph(NestedState)

        # 添加节点
        builder.add_node("analyze_weather", self.analyze_weather)

        # 设置边
        builder.set_entry_point("analyze_weather")
        builder.add_edge("analyze_weather", END)

        return builder

    def analyze_weather(self, state: NestedState) -> NestedState:
        """分析天气"""
        location = state.get('location', '')
        date = state.get('date', '')

        print(f">>> 执行子图1 - 天气分析: {location}")

        # 使用Tavily搜索天气信息
        query = f"{location} {date} 天气 温度 湿度 风速"
        print(f"正在查询天气: {query}")

        try:
            result = self.tavily.search(
                query=query,
                search_depth="advanced",
                include_answer=True
            )

            answer = result.get('answer', '')
            print(f"子图1返回天气数据: {answer[:150]}...")

            return {
                **state,
                "subgraph1_result": f"天气分析结果: {answer[:200]}..."
            }
        except Exception as e:
            print(f"子图1执行失败: {e}")
            return {
                **state,
                "subgraph1_result": f"无法获取天气数据: {str(e)}"
            }


class SubGraph2(BaseSubGraph):
    """子图2 - 交通分析"""

    def __init__(self, tavily_client: TavilyClient):
        super().__init__("subgraph2")
        self.tavily = tavily_client

    def build(self) -> StateGraph:
        """构建子图2"""
        builder = StateGraph(NestedState)

        # 添加节点
        builder.add_node("analyze_traffic", self.analyze_traffic)

        # 设置边
        builder.set_entry_point("analyze_traffic")
        builder.add_edge("analyze_traffic", END)

        return builder

    def analyze_traffic(self, state: NestedState) -> NestedState:
        """分析交通"""
        location = state.get('location', '')
        date = state.get('date', '')

        print(f">>> 执行子图2 - 交通分析: {location}")

        # 使用Tavily搜索交通信息
        query = f"{location} {date} 交通状况 拥堵 路况"
        print(f"正在查询交通: {query}")

        try:
            result = self.tavily.search(
                query=query,
                search_depth="advanced",
                include_answer=True
            )

            answer = result.get('answer', '')
            print(f"子图2返回交通数据: {answer[:150]}...")

            return {
                **state,
                "subgraph2_result": f"交通分析结果: {answer[:200]}..."
            }
        except Exception as e:
            print(f"子图2执行失败: {e}")
            return {
                **state,
                "subgraph2_result": f"无法获取交通数据: {str(e)}"
            }


class NestedGraph(BaseSubGraph):
    """嵌套图 - 包含子图的主图"""

    def __init__(self, tavily_client: TavilyClient):
        super().__init__("nested_graph")
        self.tavily = tavily_client
        # 初始化子图
        self.subgraph1 = SubGraph1(tavily_client)
        self.subgraph2 = SubGraph2(tavily_client)

    def build(self) -> StateGraph:
        """构建嵌套图"""
        builder = StateGraph(NestedState)

        # 添加节点
        builder.add_node("init", self.init_state)
        builder.add_node("run_subgraph1", self.run_subgraph1)
        builder.add_node("run_subgraph2", self.run_subgraph2)
        builder.add_node("combine_results", self.combine_results)

        # 设置边
        builder.set_entry_point("init")
        builder.add_edge("init", "run_subgraph1")
        builder.add_edge("run_subgraph1", "run_subgraph2")
        builder.add_edge("run_subgraph2", "combine_results")
        builder.add_edge("combine_results", END)

        return builder

    def init_state(self, state: NestedState) -> NestedState:
        """初始化状态"""
        print(">>> 执行主图 - 初始化状态")
        return {
            **state,
            "main_result": "初始化完成"
        }

    def run_subgraph1(self, state: NestedState) -> NestedState:
        """运行子图1"""
        print(">>> 执行主图 - 运行子图1")
        # 调用子图1
        subgraph1_result = self.subgraph1.invoke(state)
        return {
            **state,
            "subgraph1_result": subgraph1_result.get("subgraph1_result", "子图1执行失败")
        }

    def run_subgraph2(self, state: NestedState) -> NestedState:
        """运行子图2"""
        print(">>> 执行主图 - 运行子图2")
        # 调用子图2
        subgraph2_result = self.subgraph2.invoke(state)
        return {
            **state,
            "subgraph2_result": subgraph2_result.get("subgraph2_result", "子图2执行失败")
        }

    def combine_results(self, state: NestedState) -> NestedState:
        """合并结果"""
        print(">>> 执行主图 - 合并结果")
        
        subgraph1_result = state.get("subgraph1_result", "无")
        subgraph2_result = state.get("subgraph2_result", "无")

        combined_result = f"主图结果:\n"
        combined_result += f"1. 天气分析: {subgraph1_result}\n"
        combined_result += f"2. 交通分析: {subgraph2_result}\n"
        combined_result += "所有子图执行完成"

        return {
            **state,
            "main_result": combined_result
        }
