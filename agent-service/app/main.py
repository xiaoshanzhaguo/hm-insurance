import sys
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.exceptions import ApplicationError
from app.core.logging import configure_logging, get_logger
from app.modules.chat_threads.exceptions import ChatThreadNotFound

# 日志配置
configure_logging(settings.logging.level)
# 获取日志记录器
logger = get_logger(__name__)


# 初始化生命周期钩子
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("项目启动中，正在初始化...")
    # 导入数据库管理函数
    from app.infra.database import check_database, close_database
    from app.infra.checkpointer import init_checkpointer, close_checkpointer
    from app.agents.insurance_advisor import init_insurance_agent
    from app.rag import close_rag # 导入模块就会初始化

    try:
        # 1.初始化数据库连接池
        await check_database()
        # 2.初始化Checkpointer
        checkpointer = await init_checkpointer()
        # 3.初始化Agent，并将其保存在FastAPI的全局State中，一切进入FastAPI的请求都共享这个State
        app.state.agent = await init_insurance_agent(checkpointer)

        # 初始化完成后，将控制权交给 FastAPI，让应用开始提供服务；等应用准备关闭时，再从 yield 后面继续执行。
        yield
    finally:
        logger.info("应用关闭中...")
        # 4.关闭rag(若数据库先关了，有可能rag还在用，因此会出问题，所以要先关rag，这样更安全)
        close_rag()
        # 5.关闭数据库连接池
        await close_database()
        # 6.关闭Checkpointer连接池
        await close_checkpointer()



# 初始化FastAPI
app = FastAPI(
    title=settings.app.name,
    debug=settings.app.debug,
    lifespan=lifespan
)


from app.modules.product.router import router as product_router
# 挂载router
app.include_router(product_router)

from app.modules.chat_threads.router import router as chat_thread_router
app.include_router(chat_thread_router)

from app.modules.chat.router import router as chat_router
app.include_router(chat_router)


# 测试接口，健康检查
@app.get("/health", summary="健康检测接口")
async def health_check() -> dict[str, str]:
    logger.info("健康检测接口正常调用。")
    return {"status": "ok"}

# 统一处理异常信息
@app.exception_handler(ApplicationError)
async def exception_handler(request: Request, exc: ApplicationError):
    logger.error(f"处理异常, 请求路径: {request.url}, 异常信息: {exc}")
    # JSONResponse 代表 JSON 格式的响应
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.code,   # 错误码, error_code
            "message": exc.message,    # 错误消息, error_message
        }
    )

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=False,
        loop= "asyncio:SelectorEventLoop" if sys.platform == "win32" else "auto",
    )
    # Windows 下 Psycopg 的异步连接不能运行在 ProactorEventLoop 上，必须使用 SelectorEventLoop。而当前版本的 Uvicorn 会在 Windows 下显式创建 ProactorEventLoop，从而绕过全局事件循环策略。
    # 所以，我们需要在启动 Uvicorn 时，判断当前系统是否是Windows：
    # - 如果是Windows，直接通过导入字符串 asyncio:SelectorEventLoop 指定事件循环类；
    # - Linux 环境继续使用 Uvicorn 的默认配置即可。