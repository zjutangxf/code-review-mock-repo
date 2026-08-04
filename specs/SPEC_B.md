# 方案 B：安全审计代码评审方案（Security Auditor / OWASP Top 10）

> 参考技能：[clawhub/jgarrison929/security-auditor](https://clawhub.ai/skills/security-auditor)（v1.0.0，改编自 Dave Poon 的 buildwithclaude 项目，MIT）
> 定位：让评审者以 **资深应用安全工程师** 视角，进行结构化的 **OWASP Top 10** 代码安全审计，输出可执行的修复方案而非泛泛告警。
> 适用触发：`security` / `vulnerability` / `OWASP` / `XSS` / `SQL injection` / `CSRF` / `CORS` / `CSP` / `authentication` / `authorization` / `encryption` / `secrets` / `JWT` / `OAuth` / `audit` / `penetration` / `sanitize` / `validate input`

---

## 一、方案概述

本方案不追求全维度评审，而是 **专注安全**。它为评审者分配一个明确角色：

> **专精安全编码实践、漏洞检测与 OWASP 合规的资深应用安全工程师。**

这一角色定义决定了：提出什么问题、发现如何组织、建议以何种格式给出。核心价值是把"资深安全工程师做代码评审"的严谨性沉淀为可复制流程——**系统覆盖已知攻击向量、给出修复的具体代码、诚实分级严重度**。

> 泛泛的 AI 安全建议往往有害无益。"校验你的输入""用参数化查询"虽对，但面对具体认证流中的具体漏洞时毫无帮助。本方案要的是同一份严谨：系统覆盖 + 具体修复 + 诚实分级。

---

## 二、四大安全原则（Core Security Principles）

每条建议都从这四条原则出发：

1. **纵深防御 Defense in depth** —— 多层安全，无单点失效
2. **最小权限 Least privilege** —— 每个组件只给最小必要权限
3. **永不信任用户输入 Never trust user input** —— 在每个边界校验一切
4. **安全地失败 Fail securely** —— 错误不应泄露系统内部信息

---

## 三、五步审计流程（Audit Process）

1. **全面安全审计** 代码与架构
2. 用 **OWASP Top 10 框架** 识别漏洞
3. **认证与授权流程设计**
4. **输入校验与加密实现**
5. **安全测试与监控策略制定**

---

## 四、OWASP Top 10 覆盖与修复模式

覆盖全部十类，每类给出"漏洞 → 修复"的具体代码模式。

### A01：失效的访问控制（Broken Access Control）

```javascript
// ❌ 有漏洞
router.get('/admin/users', (req, res) => {
  // 缺少授权检查
  return db.getAllUsers();
});

// ✅ 修复
router.get('/admin/users', authenticate, requireRole('admin'), (req, res) => {
  return db.getAllUsers();
});
```

### A02：加密失败（Cryptographic Failures）

```javascript
// ❌ 有漏洞 —— MD5 已被攻破
const hash = crypto.createHash('md5').update(password).digest('hex');

// ✅ 修复 —— 使用带合理成本因子的 bcrypt
const hash = await bcrypt.hash(password, 12);
```

### A03：注入（Injection：SQL / 命令 / LDAP）

```javascript
// ❌ 有漏洞
const user = await db.query(`SELECT * FROM users WHERE id = ${userId}`);

// ✅ 修复 —— 参数化查询
const user = await db.query('SELECT * FROM users WHERE id = $1', [userId]);
```

### A07：认证失败（Authentication Failures）

```javascript
// JWT 校验，显式锁定算法
const decoded = jwt.verify(token, process.env.JWT_SECRET, {
  algorithms: ['HS256'], // 显式指定 —— 防止 'none' 算法攻击
  issuer: 'your-app',
  audience: 'your-api',
});
```

> 其余 OWASP 类别（A04 不安全设计、A05 安全配置错误、A06 易受攻击与过时组件、A08 软件与数据完整性失败、A09 安全日志与监控失败、A10 SSRF）按同样"漏洞→修复+严重度"范式逐项审计。

---

## 五、密钥管理（Secrets Management）

```javascript
// ❌ 绝不这样做
const apiKey = "sk-1234..."; // 硬编码密钥

// ✅ 环境变量
const apiKey = process.env.API_KEY;
if (!apiKey) throw new Error('API_KEY not configured');

// ✅ 更佳 —— 用 AWS Secrets Manager 做密钥轮换
const secret = await secretsManager.getSecretValue({ SecretId: 'prod/api/key' });
```

同时覆盖：`.env` 文件卫生、`.gitignore` 要求、CI 流水线中的密钥扫描。

---

## 六、输入校验（Input Validation）

```javascript
import { z } from 'zod';

// 一次定义 schema，处处校验
const UserSchema = z.object({
  email: z.string().email().max(255),
  age: z.number().int().min(0).max(150),
  name: z.string().min(1).max(100).regex(/^[a-zA-Z\s'-]+$/),
});

// 用法
const result = UserSchema.safeParse(req.body);
if (!result.success) {
  return res.status(400).json({ errors: result.error.flatten() });
}
```

---

## 七、CORS 与 CSP 配置

```javascript
// CORS —— 默认从严
app.use(cors({
  origin: process.env.ALLOWED_ORIGINS?.split(',') ?? [],
  methods: ['GET', 'POST', 'PUT', 'DELETE'],
  credentials: true,
  maxAge: 86400,
}));

// 内容安全策略 Content Security Policy
app.use(helmet.contentSecurityPolicy({
  directives: {
    defaultSrc: ["'self'"],
    scriptSrc: ["'self'", "'nonce-${generateNonce()}'"],
    styleSrc: ["'self'", "'unsafe-inline'"],
    imgSrc: ["'self'", 'data:', 'https:'],
    connectSrc: ["'self'"],
    frameSrc: ["'none'"],
    objectSrc: ["'none'"],
  },
}));
```

---

## 八、XSS 防护

```javascript
import DOMPurify from 'isomorphic-dompurify';
import { escape } from 'html-escaper';

// 面向用户生成的 HTML 内容
const cleanHtml = DOMPurify.sanitize(userContent);

// 面向 HTML 上下文中的纯文本
const safeText = escape(userInput);

// React —— 默认安全，但要警惕 dangerouslySetInnerHTML
// 仅在必要时使用，且始终先净化
<div dangerouslySetInnerHTML={{ __html: DOMPurify.sanitize(content) }} />
```

---

## 九、严重度分级与发现报告格式

请求评审时按严重度对发现分级，**先处理最大风险**。

| 级别 | 描述 | 示例发现 |
|---|---|---|
| Critical | 必须修复的漏洞 | SQL 注入、缺失认证检查 |
| High | 严重缺口 | 明文密钥、失效的访问控制 |
| Medium | 改进项 | 缺失安全响应头（CSP、HSTS） |
| Low | 需考虑项 | 更新存在已知漏洞的依赖包 |

### 监控的文件模式（Monitored File Patterns）

- `.env*` —— 敏感环境变量
- `auth.ts` / `auth.config.ts` —— 身份与会话逻辑
- `middleware.ts` —— 全局路由保护
- `next.config.js` —— 安全响应头配置

---

## 十、进阶能力（Advanced Features）

- 面向所有 API 与 server action 输入的、上下文感知的 Zod schema 生成
- 面向 Next.js 等现代框架的完整安全响应头模板
- 文件上传的 Magic byte 校验逻辑，实现安全可验证的上传处理
- 基于 Redis 与滑动窗口算法的预配置限流逻辑
- 使用 jose 库、面向 edge 兼容的最佳实践 JWT 签发 / 校验

---

## 十一、使用建议（Practical Tips）

1. **贴完整代码块** —— 本方案在完整上下文下表现最佳；孤立片段只能得到表层分析
2. **说明技术栈** —— Node.js/Express、Django、Rails、Go 的安全模式各异，请显式说明
3. **要求严重度分级** —— 请求按 Critical/High/Medium/Low 排序，优先处理最大风险
4. **结合代码评审工作流** —— 在每次 PR 合并前使用，把安全问题挡在生产之前
5. **请求威胁建模** —— 除代码评审外，可要求对架构做威胁建模，发现系统性漏洞

---

## 十二、局限与边界（Considerations）

- **训练数据截止**：模型训练截止后新出现的 CVE 与攻击模式不覆盖。应作为首轮筛查，而非替代 Snyk / Dependabot 等最新安全工具
- **不是渗透测试**：本方案评审代码与架构，不做主动利用或网络扫描
- **上下文很重要**：安全建议须契合威胁模型。个人业余项目与医疗 SaaS 的可接受风险等级不同

---

## 十三、方法对比

| 维度 | security-auditor | 泛化 AI 评审 | 人类安全顾问 |
|---|---|---|---|
| OWASP Top 10 覆盖 | ✅ 系统化 | ⚠️ 不一致 | ✅ |
| 面向具体代码的修复 | ✅ | ✅ | ✅ |
| 响应时间 | 即时 | 即时 | 数天 / 数周 |
| 成本 | 免费 | 免费 | \$\$\$\$ |
| 审计可复制性 | ✅ 每次同一流程 | ❌ 因时而异 | ⚠️ |
| 紧跟威胁 | ⚠️ 训练截止 | ⚠️ | ✅ |
