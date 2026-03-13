from typing import Dict, Any
# 邮件发送库
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart




class EmailTools:
    """邮件发送工具类"""

    def __init__(self, smtp_config: Dict[str, Any]):
        self.smtp_config = smtp_config

    def send_email(self, to_address: str, subject: str, body: str, is_html: bool = True) -> bool:
        """发送邮件"""
        try:
            print(f"正在发送邮件到: {to_address}")

            msg = MIMEMultipart()
            msg['From'] = self.smtp_config['username']
            msg['To'] = to_address
            msg['Subject'] = subject

            if is_html:
                msg.attach(MIMEText(body, 'html', 'utf-8'))
            else:
                msg.attach(MIMEText(body, 'plain', 'utf-8'))

            # 连接SMTP服务器并发送
            server = smtplib.SMTP_SSL(self.smtp_config['server'], self.smtp_config['port'])
            server.login(self.smtp_config['username'], self.smtp_config['password'])
            server.send_message(msg)
            server.quit()

            print("邮件发送成功")
            return True
        except Exception as e:
            print(f"邮件发送失败: {e}")
            return False
