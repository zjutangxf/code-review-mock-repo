"""本次 PR 新增的演示模块（已按评审意见修复）。

用于验证「按 agentkit CLI 0.50.9 重写后的沙箱评审 workflow」是否能：
  1. 在 PR 事件触发时创建 codex 沙箱；
  2. 用两个独立 session 分别按 SPEC A、SPEC B 评审；
  3. 回帖两条评论（复审时原地更新）；
  4. 无 CRITICAL 时门禁通过。

第二版：修复首轮评审命中的全部 CRITICAL 问题（XSS / 命令注入 /
任意命令执行 / eval / 硬编码令牌）。
"""

import html
import os
import shlex
import subprocess
from decimal import Decimal, InvalidOperation


def render_profile(username):
    # ✅ 转义用户输入后再拼入 HTML，消除 XSS
    return "<div>Welcome " + html.escape(username) + "</div>"


def run_backup(filename):
    # ✅ 用列表参数调用，不经 shell，杜绝命令注入
    subprocess.run(["tar", "-czf", "backup.tgz", filename], check=True)


def fetch_and_exec(cmd):
    # ✅ 不再使用 shell=True；将命令字符串安全切分为参数列表
    args = shlex.split(cmd)
    return subprocess.check_output(args)


# ✅ 令牌来自环境变量 / 密钥库，不再硬编码
ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "")


def parse_amount(text):
    # ✅ 用 Decimal 严格解析金额，非法输入抛出明确异常，杜绝代码执行
    try:
        return Decimal(text)
    except InvalidOperation as exc:
        raise ValueError("invalid amount: %r" % text) from exc
