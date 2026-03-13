from typing import  Any, Optional
from abc import ABC, abstractmethod
from langgraph.graph import StateGraph

from config.error import GraphExecutionError

class BaseSubGraph(ABC):
    """子图基类"""

    def __init__(self, name: str):
        self.name = name
        self.graph: Optional[StateGraph] = None

    @abstractmethod
    def build(self) -> StateGraph:
        """构建子图"""
        pass

    def compile(self) -> Any:
        """编译子图"""
        if not self.graph:
            self.graph = self.build()
        return self.graph.compile()

    def invoke(self, state: Any) -> Any:
        """调用子图"""
        try:
            compiled = self.compile()
            result = compiled.invoke(state)
            return result
        except Exception as e:
            raise GraphExecutionError(f"子图 {self.name} 执行失败: {str(e)}")