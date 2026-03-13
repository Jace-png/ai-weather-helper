from dataclasses import dataclass, fields, is_dataclass
from typing import Dict, Any, TypedDict, List


class WeatherState(TypedDict):
    """天气助手的整体状态"""
    query: str
    location: str
    date: str
    weather_data: Dict[str, Any]
    weather_analysis: str
    travel_advice: str
    traffic_advice: str
    clothing_advice: str
    air_quality_data: Dict[str, Any]
    air_quality_analysis: str
    life_index_advice: str
    formatted_message: str
    email_address: str
    email_sent: bool
    error_message: str
    status: str
    messages: List[Dict[str, str]]


# --- 基类定义 ---
@dataclass
class BaseModel:
    """
    所有状态和配置类的基类。
    自动实现 to_dict 方法，无需在子类中重复编写。
    """

    def to_dict(self) -> Dict[str, Any]:
        """
        将 Dataclass 实例的所有字段转换为字典。
        支持嵌套的 Dataclass（如果嵌套对象也有 to_dict 方法，则调用它，否则尝试直接转换）。
        """
        result = {}
        # 确保当前对象是 Dataclass
        if not is_dataclass(self) or not hasattr(self, '__dataclass_fields__'):
            return result

        for field in fields(self):
            value = getattr(self, field.name)
            # 递归处理嵌套的 BaseModel 对象
            if isinstance(value, BaseModel):
                result[field.name] = value.to_dict()
            # 处理 BaseModel 对象的列表
            elif isinstance(value, list) and value and all(isinstance(item, BaseModel) for item in value):
                result[field.name] = [item.to_dict() for item in value]
            else:
                result[field.name] = value
        return result


@dataclass
class APIConfig(BaseModel):
    """API配置数据类"""
    zhipuai_key: str
    tavily_key: str

    def validate(self) -> bool:
        return bool(self.zhipuai_key and self.tavily_key)
