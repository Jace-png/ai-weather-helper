from langchain_openai import ChatOpenAI

from config.settings import settings
from config.error import ConfigurationError
from schemas.schemas import APIConfig


class LLMFactory:
    """LLM工厂类"""

    def __init__(self, api_config: APIConfig):
        self.api_config = api_config

    def create_llm(self, temperature: float = 0.1, model_name: str = "glm-5") -> ChatOpenAI:
        """
        创建智谱GLM模型实例

        Args:
            temperature: 温度参数
            model_name: 模型名称

        Returns:
            初始化的大语言模型
        """
        if not self.api_config.zhipuai_key:
            raise ConfigurationError("未设置ZHIPUAI_API_KEY环境变量")

        return ChatOpenAI(
            temperature=temperature,
            model=model_name,
            openai_api_key=settings.ZAI_API_KEY,
            openai_api_base=settings.OPEN_API_BASE
        )
