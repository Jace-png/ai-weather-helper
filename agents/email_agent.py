from datetime import datetime
from langchain_core.messages import AIMessage
from schemas.schemas import WeatherState


def create_email_agent(email_tools):
    """创建邮件发送agent"""

    def email_agent_node(state: WeatherState) -> WeatherState:
        """邮件发送agent节点"""
        print("\n>>> 执行邮件发送Agent")
        print(state)

        email = state.get('email_address', '')

        print(f"邮箱地址: {email}")

        # 验证邮箱
        if '@' not in email or '.' not in email:
            print(f"邮箱地址无效: {email}")
            return {
                **state,
                "email_sent": False,
                "error_message": "无效的邮箱地址",
                "messages": state.get("messages", []) + [
                    {"role": "assistant", "content": f"邮箱地址 {email} 无效"}
                ]
            }

        # 发送邮件 - 生成简洁的主题
        location = state.get('location', '')
        date = state.get('date', '')

        # 从location中提取地点名称（去除"今天的天气怎么样"、"今日"等后缀）
        location_clean = location.replace('今天的天气怎么样', '').replace('天气怎么样', '').replace('的天气',
                                                                                                    '').replace('今天',
                                                                                                                '').replace(
            '今日', '').strip()
        if not location_clean:
            location_clean = location

        # 解析日期
        try:
            date_obj = datetime.strptime(date, "%Y-%m-%d")
            date_str = date_obj.strftime("%m月%d日")
        except:
            date_str = date

        subject = f"🌤️ {location_clean}天气 ({date_str})"
        success = email_tools.send_email(
            to_address=email,
            subject=subject,
            body=state.get('formatted_message', ''),
            is_html=True
        )

        if success:
            print(f"邮件已成功发送到 {email}")
            # 只返回自己负责的字段
            return {
                "email_sent": True,
                "messages": state.get("messages", []) + [
                    AIMessage(content=f"邮件已发送到 {email}")
                ]
            }
        else:
            print("邮件发送失败")
            # 只返回自己负责的字段
            return {
                "email_sent": False,
                "error_message": "邮件发送失败，请检查邮箱配置",
                "messages": state.get("messages", []) + [
                    AIMessage(content="邮件发送失败")
                ]
            }

    return email_agent_node
