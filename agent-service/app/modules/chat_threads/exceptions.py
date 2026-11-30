from app.core.exceptions import ApplicationError


class ChatThreadNotFound(ApplicationError):
    """自定义异常类，当前会话不存在 或者 不属于当前用户"""

    status_code : int = 400                           # 默认http状态码
    code: str = "CHAT_THREAD_NOT_FOUND"               # 默认错误码
    message: str = "当前会话不存在 或者 不属于当前用户"     # 默认错误消息