
class WeatherAssistantError(Exception):
    """天气助手自定义异常基类"""
    pass


class ConfigurationError(WeatherAssistantError):
    """配置错误"""
    pass


class ToolExecutionError(WeatherAssistantError):
    """工具执行错误"""
    pass


class GraphExecutionError(WeatherAssistantError):
    """图执行错误"""
    pass
