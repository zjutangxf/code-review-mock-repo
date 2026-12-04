"""应用核心模块。

修复 Issue #3：消除 SQL 注入、硬编码密钥、除零未处理三个问题。
"""

import os
import sqlite3


def get_user(db_path, user_id):
    """按 id 查询用户。

    使用参数化查询（占位符 + 参数元组），由驱动负责转义，
    杜绝将用户输入拼接进 SQL 字符串导致的注入。
    """
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        return cursor.fetchall()
    finally:
        conn.close()


# 密钥从环境变量读取，源码中不保留明文；未配置时为 None，由调用方决定如何处理。
API_KEY = os.environ.get("APP_API_KEY")


def divide(a, b):
    """安全除法：除数为 0 时抛出带明确信息的 ValueError。"""
    if b == 0:
        raise ValueError("除数不能为 0")
    return a / b


import os
import subprocess


def render_profile(username):
    # ❌ XSS：用户输入未转义直接拼进 HTML
    return "<div>Welcome " + username + "</div>"


def run_backup(filename):
    # ❌ 命令注入：用户输入直接进 shell
    os.system("tar -czf backup.tgz " + filename)


def fetch_and_exec(cmd):
    # ❌ 任意命令执行 + 未校验输入
    return subprocess.check_output(cmd, shell=True)
