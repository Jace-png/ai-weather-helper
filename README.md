# AI天气助手系统

## 项目功能

AI天气助手系统是一个基于DeepAgent和LangGraph构建的智能天气查询助手，具有以下功能：

1. **天气查询**：通过Tavily API获取指定地点的天气信息，包括温度、湿度、风速、降水概率等
2. **温度分析**：同时考虑最高温度和最低温度，提供准确的天气分析
3. **空气质量分析**：获取并分析指定地点的空气质量数据
4. **生活指数建议**：基于天气数据提供紫外线、洗车、运动、穿衣、感冒、旅游等生活指数建议
5. **出行建议**：提供基于天气情况的出行建议
6. **交通建议**：提供交通出行相关的建议
7. **穿衣建议**：根据天气情况提供穿衣搭配建议
8. **邮件发送**：将天气报告以HTML格式发送到用户指定的邮箱

## 项目结构

```
weather-helper/
├── agents/               # 各种Agent实现
│   ├── analysis_agent.py        # 天气分析Agent
│   ├── clothing_advice_agent.py # 穿衣建议Agent
│   ├── email_agent.py           # 邮件发送Agent
│   ├── formatting_agent.py      # 消息格式化Agent
│   ├── travel_advice_agent.py   # 出行建议Agent
│   ├── traffic_advice_subagent.py # 交通建议子Agent
│   └── weather_agent.py         # 天气查询Agent
├── config/               # 配置文件
│   ├── settings.py      # 系统设置
│   └── error.py         # 错误定义
├── llms/                 # LLM相关代码
│   └── zhipu_llm.py      # 智谱GLM模型工厂
├── prompts/              # 提示模板
├── schemas/              # 数据模型
│   └── schemas.py        # 状态和配置模型
├── sub/                  # 子图
│   └── graph/            # 子图实现
│       └── air_quality_graph.py # 空气质量分析子图
├── tools/                # 工具类
│   ├── email_tools.py    # 邮件发送工具
│   └── search_tools.py   # 搜索工具（天气和空气质量）
├── main.py               # 主程序
└── README.md             # 项目说明
```

## 配置要求

1. **环境变量配置**：
   - `ZAI_API_KEY`：智谱AI API密钥
   - `TAVILY_API_KEY`：Tavily API密钥
   - `OPEN_API_BASE`：智谱AI API基础URL
   - `EMAIL_SENDER`：发送邮件的邮箱地址
   - `EMAIL_PASSWORD`：发送邮件的邮箱密码
   - `DEFAULT_EMAIL`：默认接收邮件的邮箱地址

2. **依赖包安装**：
   - Python 3.11+
   - deepagents
   - langgraph
   - langchain-core
   - langchain-openai
   - tavily-python
   - python-dotenv

## 如何使用

1. **安装依赖**：
   ```bash
   pip install deepagents langgraph langchain-core langchain-openai tavily-python python-dotenv
   ```

2. **配置环境变量**：
   创建 `.env` 文件，填写以下内容：
   ```
   ZAI_API_KEY=your-zhipuai-api-key
   TAVILY_API_KEY=your-tavily-api-key
   OPEN_API_BASE=your-open-api-base
   EMAIL_SENDER=your-email@example.com
   EMAIL_PASSWORD=your-email-password
   DEFAULT_EMAIL=default-email@example.com
   ```

3. **运行程序**：
   ```bash
   python main.py
   ```

4. **使用流程**：
   - 程序启动后，会提示输入天气查询请求（例如："北京今天天气怎么样"）
   - 然后提示输入接收邮件的邮箱地址
   - 程序会自动执行天气查询、分析、生成建议，并将结果发送到指定邮箱

## 技术特点

1. **基于DeepAgent**：使用DeepAgent构建智能助手，支持子Agent集成
2. **基于LangGraph**：使用LangGraph构建状态管理和工作流
3. **模块化设计**：各功能模块解耦，易于扩展和维护
4. **多Agent协作**：多个专业Agent协同工作，提供全面的天气服务
5. **HTML邮件**：生成美观的HTML格式天气报告
6. **错误处理**：完善的错误处理机制，确保系统稳定运行

## 注意事项

1. 确保API密钥配置正确，否则无法获取天气数据和生成分析
2. 确保邮箱配置正确，否则无法发送邮件
3. 程序需要网络连接，以获取天气和空气质量数据
4. 首次运行时，可能需要安装额外的依赖包
