# 术语速查 · 容易混在一起的词

[学习首页](README.md) · [设计评审](review.md)

| 看到这些词 | 先把问题分开 | 回读 |
|---|---|---|
| HTML / CSS / JS / TS | 结构、外观、运行时行为、开发时类型约束 | [前端 02](frontend/02.md) |
| DOM / Layout / Paint | 页面对象、尺寸位置、生成绘制指令 | [前端 03](frontend/03.md) |
| props / 派生值 | 父层传入的数据、由已有状态算出的结果 | [前端 04](frontend/04.md) |
| DOM / Vue / React | 浏览器文档对象，与组织界面更新的工具 | [前端 04](frontend/04.md) |
| Router / Store | 地址对应什么页面，多个组件共享什么数据 | [前端 05](frontend/05.md) |
| Node / npm / Vite / dist | 工具的运行环境、依赖与脚本入口、构建工具、输出目录 | [前端 06](frontend/06.md) |
| 操作编号 / 幂等 | 如何识别同一意图、重复到达时如何只产生一次业务效果 | [前端 07](frontend/07.md) |
| HTTP / Fetch / Axios | 通信语义、浏览器接口、请求库 | [前端 07](frontend/07.md) |
| SSE / WebSocket | 服务端持续推送，或双向通信 | [前端 07](frontend/07.md) |
| Origin / CORS | 谁在发起脚本请求，跨源时是否允许读取 | [前端 08](frontend/08.md) |
| SPA / MPA / CSR / SSR / SSG | 页面怎么切换，首屏内容何时生成 | [前端 09](frontend/09.md) |
| 资源基址 / 路由基址 | 文件从哪里下载、地址从哪里开始匹配组件 | [前端 10](frontend/10.md) |
| Proxy / Redirect | 入口代为请求，或让浏览器重新访问 | [前端 11](frontend/11.md) |
| DNS / CDN | 找到服务地址，就近交付可缓存内容 | [前端 12](frontend/12.md) |
| 容器 / 进程 / 端口 | 运行边界、执行中的程序、网络服务的连接位置 | [前端 13](frontend/13.md) |
| no-cache / no-store | 复用前核对、要求不要保存响应 | [前端 14](frontend/14.md) |
| ETag / 304 | 内容版本标识，验证后可沿用缓存的响应 | [前端 14](frontend/14.md) |
| Authentication / Authorization | 确认主体，判断允许的动作和资源 | [登录 01](auth/01.md) |
| Cookie / Session | 浏览器存取与发送机制，应用会话状态 | [登录 03](auth/03.md) |
| Bearer / JWT | 持有即可使用的语义，一种令牌格式 | [登录 04](auth/04.md) |
| iss / sub / aud / exp | 谁签发、关于谁、给谁用、何时到期 | [登录 05](auth/05.md) |
| Access / Refresh | 调用资源，或申请续期 | [登录 06](auth/06.md) |
| BFF / HttpOnly | 后端代管凭证，限制脚本直接读取 Cookie | [登录 07](auth/07.md) |
| Hash / Encryption / Signature | 摘要、保密、来源与完整性 | [登录 08](auth/08.md) |
| CA / TLS / HTTPS | 证书信任、受保护的传输、使用安全传输的 HTTP | [登录 09](auth/09.md) |
| OAuth / OIDC / SSO | 委托授权、身份认证、免重复登录体验 | [登录 12](auth/12.md) |
| state / nonce / PKCE | 回调关联、身份声明关联、授权码兑换绑定 | [登录 11](auth/11.md) |
| XSS / CSRF | 页面执行不可信内容、浏览器被诱导携带身份发请求 | [登录 14](auth/14.md) |
