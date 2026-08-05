"""本次 PR 新增的演示模块（已按评审意见修复）。

用于验证「按 agentkit CLI 0.50.9 重写后的沙箱评审 workflow」是否能：
  1. 在 PR 事件触发时创建 codex 沙箱；
  2. 用两个独立 session 分别按 SPEC A、SPEC B 评审；
  3. 回帖两条评论（复审时原地更新）；
  4. 无 CRITICAL 时门禁通过。

第二版：修复首轮安全审计命中的漏洞（XSS / 命令注入 / 硬编码令牌 / eval）。
第三版：按 SPEC A 系统化评审进一步加固——run_backup 用 "--" 防 tar 选项注入，
fetch_and_exec 改为命令白名单，彻底消除任意命令执行面。
"""

import html
import os
import subprocess
from decimal import Decimal, InvalidOperation

# 允许通过 fetch_and_exec 执行的命令白名单：键为业务动作，值为完整、固定的参数列表。
# 不接收调用方传入的任意命令，从根本上消除任意命令执行面。
_ALLOWED_COMMANDS = {
    "disk_usage": ["df", "-h"],
    "uptime": ["uptime"],
}


def render_profile(username):
    # ✅ 转义用户输入后再拼入 HTML，消除 XSS
    return "<div>Welcome " + html.escape(username) + "</div>"


def run_backup(filename):
    # ✅ 列表参数不经 shell；用 "--" 终止选项解析，避免以 "-" 开头的文件名
    #    被 tar 当作选项（如 --checkpoint-action=exec=...）造成参数注入。
    if not isinstance(filename, str) or not filename:
        raise ValueError("filename must be a non-empty string")
    # 只允许指向普通文件名，拒绝路径穿越与绝对路径
    if os.path.sep in filename or filename.startswith("-") or ".." in filename:
        raise ValueError("invalid filename: %r" % filename)
    subprocess.run(["tar", "-czf", "backup.tgz", "--", filename], check=True)


def fetch_and_exec(action):
    # ✅ 只按白名单执行预定义命令，调用方无法注入任意命令
    try:
        args = _ALLOWED_COMMANDS[action]
    except KeyError:
        raise ValueError("unsupported action: %r" % action) from None
    return subprocess.check_output(args)


# ✅ 令牌来自环境变量 / 密钥库，不再硬编码
ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "")


def parse_amount(text):
    # ✅ 用 Decimal 严格解析金额，非法输入抛出明确异常，杜绝代码执行
    try:
        return Decimal(text)
    except InvalidOperation as exc:
        raise ValueError("invalid amount: %r" % text) from exc
