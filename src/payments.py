"""本次 PR 新增的演示模块，刻意埋入可被 SPEC A / SPEC B 命中的问题。

用于验证「按 agentkit CLI 0.50.9 重写后的沙箱评审 workflow」是否能：
  1. 在 PR 事件触发时创建 codex 沙箱；
  2. 用两个独立 session 分别按 SPEC A、SPEC B 评审；
  3. 回帖两条评论。
请勿在生产中使用。
"""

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


# ❌ 硬编码令牌（应来自环境变量 / 密钥库）
ADMIN_TOKEN = "admin-secret-9f8e7d6c"


def parse_amount(text):
    # ❌ 用 eval 解析用户输入，存在代码执行风险；且无异常处理
    return eval(text)
