#!/usr/bin/env python3
"""SSH 到测试虚拟机（rucheng@127.0.0.1:2222 密码 ruucheng）。
用法: ssh-run.py <command...>            在 VM 里执行命令，打印 stdout/stderr
      ssh-run.py -g <remote> <local>      从 VM 下载文件
      ssh-run.py -p <local> <remote>      上传文件到 VM
"""
import sys, paramiko

HOST, PORT, USER, PW = "127.0.0.1", 2222, "rucheng", "rucheng"
c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, port=PORT, username=USER, password=PW, timeout=15, look_for_keys=False, allow_agent=False)

if sys.argv[1] == "-g":
    with c.open_sftp() as sftp:
        sftp.get(sys.argv[2], sys.argv[3])
        print("downloaded", sys.argv[3])
elif sys.argv[1] == "-p":
    with c.open_sftp() as sftp:
        sftp.put(sys.argv[2], sys.argv[3])
        print("uploaded", sys.argv[3])
else:
    cmd = " ".join(sys.argv[1:])
    stdin, stdout, stderr = c.exec_command(cmd, timeout=120)
    out = stdout.read().decode(errors="replace")
    err = stderr.read().decode(errors="replace")
    rc = stdout.channel.recv_exit_status()
    print(out, end="")
    if err:
        print("--stderr--\n" + err, end="")
    print("--rc=%d--" % rc)
c.close()
