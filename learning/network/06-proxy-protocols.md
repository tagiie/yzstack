# 第 6 章　HTTP 代理与 SOCKS5 怎样代为连接

现在为小禾选一个正向代理。她想让浏览器访问 HTTPS 书店，还想让一个普通 TCP 客户端连接自管的库存查询服务。配置框里有 HTTP、HTTPS、SOCKS5，目标网址又以 HTTPS 开头。该选哪个，取决于客户端先对代理说什么。

## 同一个 HTTP 代理，收到的第一行可以不同

先用明文 HTTP 说明格式。浏览器直连时把路径放在请求行，主机放在 Host 头中。改用 HTTP/1.1 正向代理后，通常把完整目标 URI 放在请求行，代理据此转发。

```http
GET http://books.example/books/42 HTTP/1.1
Host: books.example
```

这时代理能读正文和路径，能代为返回缓存，也能拒绝请求。现在改回 HTTPS，使用传统 HTTP/1.1 CONNECT。

```text
浏览器 → P    CONNECT books.example:443 HTTP/1.1
              Host: books.example:443
              （空行）
P      → R    解析目标并建立到入口的 TCP 连接
P      → 浏览器  HTTP/1.1 200 Connection Established
                 （空行）
浏览器 ⇄ R    隧道里开始网站 TLS 握手，随后传送加密的 HTTP 消息
```

这里的 200 只说明 P 接受并建立了隧道。浏览器之后仍可能遇到证书错误，或通过隧道收到网站的 404。若 P 先返回 407，先检查代理认证。若 CONNECT 本身被 403 拒绝，则这次尚未开始隧道内的网站握手。网站在握手后发出的 403 属于另一阶段。

**HTTPS 代理**在这里指客户端先与代理建立 TLS，再在受保护的连接里与代理交谈。若目标也是 HTTPS，通常另有一条穿过隧道的网站 TLS。外层保护到代理的通信，包括 CONNECT 的目标信息，但 P 自己仍知道目标。使用普通 HTTP 代理连接 HTTPS 目标时，CONNECT 所写的主机名和端口对这段链路上的观察者可见。

依据见 [HTTP/1.1 请求目标格式](https://www.rfc-editor.org/rfc/rfc9112.html)、[CONNECT 与代理认证](https://www.rfc-editor.org/rfc/rfc9110.html) 和 [Chromium 对代理协议的说明](https://chromium.googlesource.com/chromium/src/+/HEAD/net/docs/proxy.md)（核对日期 2026-12-24）。

## SOCKS5 只需要知道去哪里

库存查询程序的第一条业务消息是自定义二进制数据。假设它支持 SOCKS5，代理也允许到库存服务的连接。应用先与 SOCKS5 服务完成方法协商，按选定方法认证，再发出 CONNECT 请求。以下是解码后的意思。

```text
客户端   我支持这些认证方法
代理     选择一种方法
双方     按需认证
客户端   CONNECT，地址类型为域名，stock.example，端口 7443
代理     成功，返回绑定地址与端口
双方     转送库存程序自己的字节流
```

SOCKS5 不要求理解库存消息，也不会因为做了认证就自动为业务内容提供端到端加密。业务仍需自己的安全协议。HTTP CONNECT 同样能承载获准的其他 TCP 字节流，前提是客户端会发 CONNECT，且代理允许相应目标和端口。

SOCKS5 支持把目标写成 IPv4、IPv6 或域名。若传的是域名，代理可以在它所在的环境解析。若客户端已经把名字解析成 IP，代理拿到的可能只有那个结果。区别会影响内部名称能否解析、哪一侧的解析器接触域名，以及最终命中的服务节点。

在获准的实验代理上，下面两条 curl 命令表达这个差别。使用前替换地址，`--noproxy ''` 清空本次绕过列表，避免环境变量干扰。

```sh
curl -q --noproxy '' --proxy socks5://127.0.0.1:17890 https://books.example/
curl -q --noproxy '' --proxy socks5h://127.0.0.1:17890 https://books.example/
```

第一条由 curl 解析目标，第二条请求代理按名字连接。`socks5h` 是 curl 的约定。代理自身的名字如果也要解析，仍是另一个问题。即使目标交给代理解析，浏览器预取等独立活动也可能产生本地 DNS 流量。要判断具体请求，优先看代理日志里的目标类型。

细节见 [SOCKS5 地址类型与命令](https://www.rfc-editor.org/rfc/rfc1928.html) 和 [curl 的 SOCKS、代理例外参数](https://curl.se/docs/manpage.html)（核对日期 2026-12-24）。

## 用客户端能力筛选方案

| 需求 | 先查哪项能力 | 最容易遗漏的验证 |
| --- | --- | --- |
| HTTPS 网站通过指定出口访问 | 浏览器或 SDK 是否支持 HTTP CONNECT，代理是否放行目标 | 分开记录隧道结果、站点证书、最终 HTTP 状态 |
| 库存 TCP 协议依赖代理侧的名字解析 | 客户端能否向 SOCKS5 传域名，或使用支持目标域名的 CONNECT | 代理实际收的是域名还是已解析的 IP |
| UDP 应用也要经过同一出口 | 客户端、代理和中继路径是否共同支持 UDP | 逐一核对应用协议与出口。TCP 成功不能代验 UDP |

SOCKS5 规范有 UDP ASSOCIATE，需要控制连接配合 UDP 中继。实现可以只支持其中一部分。例如 Chromium 的文档写明，Chrome 的 SOCKS5 代理对所代理的 URL 请求采用代理侧解析，只承载 TCP，不中继 UDP。传统 CONNECT 也不会自动传输 UDP，HTTP 另有 CONNECT-UDP 等专门机制。评审方案时，应让提议者写明客户端实现、代理实现、传输方式和失败后的行为。

核对日期 2026-12-24。参见 [Chromium 的 SOCKSv5 实现限制](https://chromium.googlesource.com/chromium/src/+/HEAD/net/docs/proxy.md)、[SOCKS5 的 UDP 关联](https://www.rfc-editor.org/rfc/rfc1928.html) 与 [HTTP UDP 代理扩展](https://www.rfc-editor.org/rfc/rfc9298.html)。

---

上一章　[正向代理和反向代理各替谁工作](./05-proxy-boundaries.md)　·　[目录](./README.md)　·　下一章　[在本机看见浏览器、系统与 Java 的代理边界](./07-client-lab.md)
