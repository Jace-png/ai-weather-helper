
import os
import logging
from typing import Dict, Any, List, Optional, Type, Union
from abc import ABC, abstractmethod

from langchain_core.tools import BaseTool, tool


class BaseToolFactory:
    """工具工厂基类"""

    @abstractmethod
    def create_tools(self) -> List[BaseTool]:
        """创建工具列表"""
        pass
