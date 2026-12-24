# 登录、认证与授权

假设明天要给一个 Java 网站加登录。你需要能画出第一次登录和下一次访问，解释选中的办法靠谁证明身份，说明放弃其他方案的原因，还能指出换手机、毕业或离职后会发生什么。

**第一次读，从[接到一个登录需求](start.md)开始。** 全书跟着小林的书架走，从一家图书站逐步扩展到多所学校。最后用[三个选型案例](design.md)检验自己的判断。

| 手上的任务 | 建议先读 |
|---|---|
| 给个人网站选注册和登录方式 | [常用入口](methods.md) → [会话](01.md) → [通行密钥与恢复](passkey.md) |
| 接统一身份平台 | [委托授权](oauth.md) → [OIDC](04.md) → [三种单点登录](sso.md) → [域环境](directory.md) |
| 理解数字证书与 Java 报错 | [签名](keys.md) → [证书链与 HTTPS](cert.md) → [双向认证和 UKey](mtls.md) |
| 评审一个 API 方案 | [权限](02.md) → [令牌](03.md) → [服务身份](service.md) → [失效](05.md) |

## 一　从登录按钮到业务权限

[01　接到一个登录需求，先做哪几个决定？](start.md)

[02　密码、短信、邮箱，究竟验证了什么？](methods.md)

[03　登录一次，为什么翻到下一页还认得我？](01.md)

[04　已经认出小林，为什么还要拒绝续借？](02.md)

## 二　信任从哪里来

[05　密码能比对，消息能验签，分别靠什么？](keys.md)

[06　浏览器凭什么相信这就是图书站？](cert.md)

[07　插上 UKey 后，系统怎么认出馆员？](mtls.md)

## 三　应用之间怎样传递身份和授权

[08　换成 Token，服务器就不用查会话了吗？](03.md)

[09　允许导入书单，究竟把什么权力交给了谁？](oauth.md)

[10　用学校账号登录，图书站怎么知道你是谁？](04.md)

## 四　接入企业和学校

[11　同样是单点登录，OIDC、CAS、SAML 怎么选？](sso.md)

[12　上班开机后，为什么打开网页就能认出我？](directory.md)

## 五　跨设备登录与无人值守的程序

[13　手机上点确认，为什么电脑能登录？](qr.md)

[14　指纹、动态口令与 Passkey，丢了手机怎么办？](passkey.md)

[15　凌晨两点没有用户在线，谁在调用接口？](service.md)

## 六　验证方案是否兑现承诺

[16　点了退出，旧凭证什么时候才失效？](05.md)

[17　从个人网站到多校平台，怎样做一次选型？](design.md)

## 按问题查原始资料

- 登录与恢复　[NIST 身份验证指南](https://pages.nist.gov/800-63-4/sp800-63b.html) · [FIDO 通行密钥](https://fidoalliance.org/passkeys/) · [WebAuthn](https://www.w3.org/TR/webauthn-2/) · [OWASP 会话管理](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- 证书　[X.509 证书路径](https://www.rfc-editor.org/rfc/rfc5280.html) · [TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446.html) · [Java JSSE](https://docs.oracle.com/en/java/javase/21/security/java-secure-socket-extension-jsse-reference-guide.html)
- 授权与身份　[OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749.html) · [安全实践](https://www.rfc-editor.org/rfc/rfc9700.html) · [JWT](https://www.rfc-editor.org/rfc/rfc8725.html) · [设备授权](https://www.rfc-editor.org/rfc/rfc8628.html) · [OIDC Core](https://openid.net/specs/openid-connect-core-1_0.html)
- 平台接入　[Google](https://developers.google.com/identity/openid-connect/openid-connect) · [GitHub](https://docs.github.com/en/apps/oauth-apps/using-oauth-apps/authorizing-oauth-apps) · [微信开放平台](https://open.weixin.qq.com/) · [CAS](https://apereo.github.io/cas/development/protocol/CAS-Protocol-Specification.html) · [SAML](https://learn.microsoft.com/en-us/entra/identity-platform/single-sign-on-saml-protocol)
- 组织目录　[Kerberos](https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview) · [LDAP](https://www.rfc-editor.org/rfc/rfc4511.html) · [SCIM](https://www.rfc-editor.org/rfc/rfc7644.html)

[全部科目](../)
