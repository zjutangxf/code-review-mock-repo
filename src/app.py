"""Demo module with intentional issues to trigger the Codex sandbox review.

刻意埋入若干可被 SPEC A（系统化评审）与 SPEC B（安全审计）命中的问题，
用于验证 PR 评审 workflow 是否生效。请勿在生产中使用。
"""

import sqlite3


def get_user(db_path, user_id):
    # ❌ SQL 注入：直接把用户输入拼进 SQL 字符串（应使用参数化查询）
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    query = "SELECT * FROM users WHERE id = %s" % user_id
    cursor.execute(query)
    return cursor.fetchall()


# ❌ 硬编码密钥（应来自环境变量或密钥库）
API_KEY = "sk-1234567890abcdef"


def divide(a, b):
    # ❌ 缺少对 b == 0 的边界处理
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
