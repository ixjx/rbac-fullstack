import multiprocessing

bind = "0.0.0.0:8000"
workers = multiprocessing.cpu_count() * 2 + 1  # 推荐工作进程数
worker_class = "uvicorn.workers.UvicornWorker"  # 使用Uvicorn异步工作器
timeout = 120
keepalive = 5

# 自定义日志配置
accesslog = "-"  # 标准输出 (由Supervisor捕获)
errorlog = "-"   # 标准错误输出
# access_log_format = '%(t)s %({X-Real-IP}i)s %(h)s %(u)s %(r)s code_%(s)s size_%(B)s ms_%(D)s %(f)s'
capture_output = True  # 捕获输出
loglevel = "info"  # 日志级别

reload = False  # 使用Uvicorn时无效
