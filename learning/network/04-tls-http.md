# 第 4 章　连上以后，怎样确认对方并拿到页面

小禾听说有一个新入口，决定把网址里的 `books.example` 换成 IP 试试。结果原网址可用，换成 IP 却出现证书错误。如果想确认“这个入口能不能为书店服务”，这个实验同时改了太多条件。

## 固定身份，单独换地址

同一个入口 IP 可以承载许多域名。回到原来的 HTTPS 请求，假设新建 TCP 成功，使用常见的 TLS 1.3 完整握手，服务器用证书认证，暂不考虑会话恢复。

1. 浏览器发出 ClientHello，带上支持的参数和密钥协商材料。它通常用 SNI 扩展告诉入口想访问 `books.example`，并用 ALPN 提出可接受的应用协议，例如 `h2` 和 `http/1.1`。
2. 入口选择参数，双方导出握手密钥。服务器在加密的后续握手中确认应用协议，发送证书链并对握手上下文签名，证明持有相应私钥。双方用 Finished 消息校验握手是否一致。
3. 浏览器要检查信任链、有效期和服务身份等条件。证书中允许的 DNS 名称要与网址主机名匹配。成功后，正常的 HTTP 请求和响应受到会话密钥提供的机密性与完整性保护。

这里有三个不同的问题。IP 决定把连接送往哪里，SNI 让入口有机会选对证书，客户端的身份校验决定是否接受对方。直接写 IP 时，期望身份变成 IP，证书需要相应的 IP 地址标识。仅改 HTTP 的 `Host` 头也修不好握手，因为到发送这个头时，握手校验已经完成。

可查 [TLS 1.3 握手](https://www.rfc-editor.org/rfc/rfc8446.html)、[SNI](https://www.rfc-editor.org/rfc/rfc6066.html)、[ALPN](https://www.rfc-editor.org/rfc/rfc7301.html) 和 [服务身份校验](https://www.rfc-editor.org/rfc/rfc9525.html)（核对日期 2026-12-24）。

在允许直连的自管实验环境，将示例域名、路径和 IP 成对换成自己控制的地址，先执行基线，再指定一个入口。两次都禁用 curl 的配置文件与显式代理，保留正常证书校验。每行命令启动一个新进程。

```sh
curl -q --noproxy '*' -4 -v --max-time 10 'https://books.example/books/42?view=short'
curl -q --noproxy '*' -4 -v --max-time 10 --resolve books.example:443:203.0.113.80 'https://books.example/books/42?view=short'
```

`--resolve` 给指定的主机和端口提供地址，网址中的身份保持不变。第一条若明确报名字解析失败，第二条成功，就有了检查该客户端解析路径的理由。若第一条连到另一个 IP 且证书失败，第二条成功，也可能是两个节点证书部署不一致。保留实际连接地址再下结论。这里的直连仍受路由、NAT 和 VPN 影响。不要用关闭证书校验来消除本来要测的条件。详细参数见 [curl 官方手册](https://curl.se/docs/manpage.html)（核对日期 2026-12-24）。

## HTTPS 里面到底说了什么

假设 ALPN 协商到 HTTP/1.1。去掉无关字段，把两端加密前后的应用消息分别写出来。下面的响应体用关闭连接标记结束。

```http
GET /books/42?view=short HTTP/1.1
Host: books.example
Accept: text/html

```

```http
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
ETag: "book42-v7"
Cache-Control: max-age=60
Connection: close

<h1>海边的灯</h1>
```

方法是 GET，目标资源由主机、路径和查询等信息确定。服务端可能先按主机选站点，再按路径匹配处理器。HTTP/2 和 HTTP/3 用帧传输，在相应的伪首部中表达方法、路径、`:authority` 等信息，日志仍可按这些语义阅读。

在缓存允许复用且请求匹配的前提下，20 秒后再看同一页可能直接使用新鲜副本。过期后客户端可以发 `If-None-Match: "book42-v7"`。如果表示未变，服务端可回 304，客户端沿用本地正文。**没有网络请求、收到 304、收到带正文的 200，是三种不同观测。** 首屏 HTML 又可能引用封面域名和库存 API，一次打开页面可能涉及多个目标。

消息与缓存详见 [HTTP 语义](https://www.rfc-editor.org/rfc/rfc9110.html)、[HTTP/1.1 消息格式](https://www.rfc-editor.org/rfc/rfc9112.html)、[缓存与再验证](https://www.rfc-editor.org/rfc/rfc9111.html)（核对日期 2026-12-24）。

## 把书号从入口追到 Java

现在可以把前四章的记录拼在同一张纸上。以下是一次直接访问且需要回源的推演，约定书店入口 R 把请求交给 Java 服务 J。

| 时刻 | 本次新出现的事实 | 此时仍然未知 |
| --- | --- | --- |
| 解析完成 | 候选里有 `203.0.113.80` | 哪个候选能接通 |
| 路由选择 | 去该 IPv4 地址走 `wlan0`，下一跳 `192.168.10.1` | 网关是否会放行 |
| TCP 握手完成 | 入口看到 `198.51.100.27:62001` 连到 TCP 443 | 对方是否具备书店身份 |
| TLS 校验通过 | 客户端接受 `books.example` 的身份，协商到 HTTP/1.1 | 有没有第 42 号书 |
| 入口收到 GET | R 读到主机、路径和查询，分配请求编号 | J 会不会完成处理 |
| J 查到书并响应 | R 把正文回给浏览器，浏览器解析 HTML | 页面引用的封面是否也能取到 |

所以，如果失败的那次 App 请求连 TCP 握手都没完成，去 Java 里给书号 42 加断点不会有结果。若入口已记录同一编号且在等 J，继续换 DNS 也很难解释这次等待。

## 把“慢”变成一条时间线

对相同的匿名直连测试目标，用 curl 记录从开始计时的多个累计值。下面限定为一次新建的 HTTPS over TCP 请求，不跟随跳转。

```sh
curl -q --noproxy '*' -4 --http1.1 -sS -o /dev/null --max-time 10 \
  -w 'peer=%{remote_ip} dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} first=%{time_starttransfer} total=%{time_total} status=%{http_code}\n' \
  'https://books.example/books/42?view=short'
```

假设依次是 0.012、0.052、0.098、0.498、0.522 秒，状态 200。相减后得到解析约 12 毫秒，后续建连约 40 毫秒，TLS 约 46 毫秒，握手完成到首字节约 400 毫秒，余下传输约 24 毫秒。第四段包括请求传输、排队、处理和返回传播。要知道是否花在 Java 或数据库，还得把同一请求的入口与应用耗时对上。若走代理或复用连接，时间点对应的工作会改变，失败时未完成的阶段也可能显示零。

字段见 [curl 的 write-out 定义](https://curl.se/docs/manpage.html)（核对日期 2026-12-24）。排障只用匿名测试请求，分享日志前去除 Cookie、授权头、查询中的隐私数据和可识别地址。

---

上一章　[从一次丢包理解 TCP、UDP 与 QUIC](./03-transport.md)　·　[目录](./README.md)　·　下一章　[正向代理和反向代理各替谁工作](./05-proxy-boundaries.md)
