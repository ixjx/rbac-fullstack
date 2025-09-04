## 安装supervisor

```shell
pip install supervisor 

echo_supervisord_conf > /etc/supervisord.conf
添加
[include] 
files = /etc/supervisord.d/*.conf

创建目录
sudo mkdir /etc/supervisord.d

sudo vi /etc/supervisord.d/cmdb.conf
[program:cmdb]
directory = /data/cmdb_backend  ; 工作目录
command = /home/monitor/miniconda3/envs/cmdb/bin/gunicorn -c gunicorn_conf.py main:app ; 入口配置
user = monitor  ; 建议使用非root用户
autostart = true
autorestart = true
stopasgroup = true  ; 停止主进程时包括子进程
killasgroup = true
startretries = 5
 
stdout_logfile = /data/cmdb_backend/log/access.log  ; Gunicorn访问日志
stdout_logfile_maxbytes = 50MB  ; 日志轮转大小
stdout_logfile_backups = 10     ; 保留旧日志份数
stderr_logfile = /data/cmdb_backend/log/error.log
stderr_logfile_maxbytes = 50MB
stderr_logfile_backups = 10

; 环境变量
environment = 
    PATH="/home/monitor/miniconda3/envs/cmdb/bin:%(ENV_PATH)s"
```

## 设置supervisord开机启动

```shell
sudo vi /usr/lib/systemd/system/supervisord.service
[Unit] 
Description=Supervisor daemon

[Service] 
Type=forking 
ExecStart=/usr/bin/supervisord -c /etc/supervisord.conf 
ExecStop=/usr/bin/supervisorctl shutdown 
ExecReload=/usr/bin/supervisorctl reload 
KillMode=process 
Restart=on-failure 
RestartSec=42s

[Install] 
WantedBy=multi-user.target

sudo systemctl enable supervisord
sudo systemctl start supervisord
```

## 启动fastapi

```shell
sudo supervisorctl start cmdb


常用命令
supervisorctl status 查看进程运行状态
supervisorctl start 进程名 启动进程
supervisorctl stop 进程名 关闭进程
supervisorctl restart 进程名 重启进程
supervisorctl reload 重新加载配置并重启所有进程
supervisorctl update 更新配置而不重启所有进程
supervisorctl shutdown 关闭supervisord
supervisorctl clear 进程名 清空进程日志
supervisorctl 进入到交互模式下。使用help查看所有命令
```
