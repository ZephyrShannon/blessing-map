import secrets
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from app.core.config import settings


def generate_verification_token():
    return secrets.token_urlsafe(32)


def send_verification_email(email: str, token: str) -> bool:
    try:
        verification_url = f"http://localhost:3004/verify-email?token={token}"
        
        msg = MIMEMultipart()
        msg['From'] = settings.SMTP_FROM_EMAIL
        msg['To'] = email
        msg['Subject'] = '验证您的邮箱地址'
        
        html_content = f"""
        <html>
        <body>
            <h2>欢迎注册祝福地图</h2>
            <p>请点击下面的链接验证您的邮箱地址：</p>
            <p><a href="{verification_url}">{verification_url}</a></p>
            <p>如果您没有注册，请忽略此邮件。</p>
            <p>此链接将在24小时后失效。</p>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(html_content, 'html'))
        
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.send_message(msg)
        
        return True
    except Exception as e:
        print(f"发送邮件失败: {e}")
        return False