# code-review-mock-repo

用于验证 **AgentKit Sandbox + Codex** 自动 PR 代码评审的公开模拟仓库。

当有 PR 事件时，`.github/workflows/codex-sandbox-review.yml` 会在 GitHub Runner 内安装 AgentKit CLI、创建云端沙箱，并在沙箱里用 Codex 分别按两套评审方案对 PR diff 评审，最后回帖 **2 条评论**：

- 一条基于 [SPEC A](./specs/SPEC_A.md)：系统化代码评审
- 一条基于 [SPEC B](./specs/SPEC_B.md)：安全审计（OWASP Top 10）

## 目录结构

```
code-review-mock-repo/
├── README.md
├── .github/workflows/codex-sandbox-review.yml   # PR 触发的评审 workflow
├── specs/
│   ├── SPEC_A.md                                # 方案 A：系统化代码评审
│   └── SPEC_B.md                                # 方案 B：安全审计
└── src/app.py                                    # 刻意埋点的示例代码
```

## 一次性推送到 GitHub（需你本机已登录 gh 或有 token）

```bash
# 方式一：GitHub CLI（推荐）
gh repo create code-review-mock-repo --public --source=. --remote=origin --push

# 方式二：先在网页建空仓库，再关联推送
git remote add origin https://github.com/<你的用户名>/code-review-mock-repo.git
git branch -M main
git push -u origin main
```

## 配置 Secrets（火山引擎 / 方舟凭证）

```bash
gh secret set VOLCENGINE_ACCESS_KEY --body "<火山引擎 AK>"
gh secret set VOLCENGINE_SECRET_KEY --body "<火山引擎 SK>"
gh secret set MODEL_API_KEY         --body "<方舟模型 API Key>"
gh secret set AGENTKIT_TOS_BUCKET   --body "agentkit-platform-<accountid>"   # 可选：产物持久化
```

## 触发一次评审

```bash
git checkout -b demo/trigger-review
# 改动 src/app.py 后
git commit -am "demo: trigger codex sandbox review"
git push -u origin demo/trigger-review
gh pr create --fill
```

打开 **Actions** 确认 workflow 运行成功，回到 PR 查看 2 条自动评审评论。

> ⚠️ 注意：Fork 发起的 PR 拿不到 Secrets，请在**同一仓库内开分支**发 PR。
