# 第 7 章　在本机看见浏览器、系统与 Java 的代理边界

浏览器打开了代理，运行在同一台机器上的 Java 客户端也会走吗？先观察两个程序各自把连接交给谁。为了不依赖公网、真实代理或抓包权限，这里用两个只监听回环地址的接收端。

## 设置是由谁读取的

操作系统可以提供代理地址、例外列表或自动配置脚本。是否读取这些值，由发请求的网络栈和有效策略决定。浏览器可能沿用系统配置，也可能有自己的设置、扩展或管理策略。PAC 是用于选择代理的脚本，一次计算可以返回代理、直连或多个候选。例如以下教学规则只为书店主机指定代理。

```js
function FindProxyForURL(url, host) {
  if (host === "books.example") return "PROXY proxy.example:3128"
  return "DIRECT"
}
```

这里 `img.books.example` 也会直连。若给代理结果追加直连候选，某些连接失败时浏览器可能回退到直连。哪些失败会触发回退由实现决定。把“代理不可用时必须停止”的需求交给这样的配置就有风险。脚本或代理例外在浏览器里生效，也不会自动改写所有进程的套接字。

以 JDK 21 为例，`java.net.useSystemProxies` 默认是 `false`，在支持的平台上可启用，且这个属性在启动时检查一次。默认选择器还可能受 `https.proxyHost`、`http.nonProxyHosts` 等属性影响。显式配置的 `HttpClient` 可以使用自己的 `ProxySelector`。第三方库有各自的约定。curl 还会读取代理环境变量及 `NO_PROXY`。排障时要记录运行中的客户端，单看桌面的开关很容易漏掉这些条件。

依据为 [Chromium 代理选择与回退](https://chromium.googlesource.com/chromium/src/+/HEAD/net/docs/proxy.md)、[JDK 21 网络属性](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/net/doc-files/net-properties.html)、[HttpClient.Builder](https://docs.oracle.com/en/java/javase/21/docs/api/java.net.http/java/net/http/HttpClient.Builder.html) 和 [curl 手册](https://curl.se/docs/manpage.html)（核对日期 2026-12-24）。

## 动手看第一跳

准备一个临时目录、两个终端、Python 3、curl 和完整的 JDK 21。命令按 POSIX shell 写。端口如被占用，换两个空闲的高端口，并在所有代码里同步修改。实验只用匿名请求，不修改系统设置。

将下面内容保存为 `observe.py`。18761 扮演网站，18762 扮演代理接收端。后者只展示请求，**不会向外转发**。两个端口都返回自己的端口号与收到的请求行。

```python
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

class Observe(BaseHTTPRequestHandler):
    def answer(self, status):
        line = f"{self.server.server_port} | {self.requestline}\n"
        body = line.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.answer(200)

    def do_CONNECT(self):
        self.answer(403)

with HTTPServer(("127.0.0.1", 18761), Observe) as site, \
     HTTPServer(("127.0.0.1", 18762), Observe) as proxy:
    Thread(target=proxy.serve_forever, daemon=True).start()
    try:
        site.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        proxy.shutdown()
```

终端一执行 `python3 observe.py` 并保持运行。终端二依次执行以下命令。先强制直连，再显式指定代理且清空绕过列表，最后只改例外。

```sh
url=http://127.0.0.1:18761/books/42
curl -q --noproxy '*' "$url"
curl -q --proxy http://127.0.0.1:18762 --noproxy '' "$url"
curl -q --proxy http://127.0.0.1:18762 --noproxy 127.0.0.1 "$url"
```

预计会看到以下三行。

```text
18761 | GET /books/42 HTTP/1.1
18762 | GET http://127.0.0.1:18761/books/42 HTTP/1.1
18761 | GET /books/42 HTTP/1.1
```

第二次收件端变了，请求行里还多了协议和主机。第三次代理地址仍在命令里，绕过列表改变了最终选择。若用浏览器简单复做，某些浏览器会隐式绕过回环地址，不能据此推断外部网站也被绕过。可在开发者工具中看请求是否真的上网、协议和远端地址，再对照接收端日志。

## 同一进程也能有两种选择

将以下内容保存为 `RouteDemo.java`。两个客户端强制使用 HTTP/1.1，使请求行便于比较。

```java
import java.net.*;
import java.net.http.*;
import java.time.Duration;

class RouteDemo {
    static void read(ProxySelector selector) throws Exception {
        try (var client = HttpClient.newBuilder()
                .version(HttpClient.Version.HTTP_1_1)
                .proxy(selector)
                .connectTimeout(Duration.ofSeconds(3))
                .build()) {
            var request = HttpRequest.newBuilder(
                    URI.create("http://127.0.0.1:18761/books/42"))
                .timeout(Duration.ofSeconds(5)).GET().build();
            var response = client.send(request, HttpResponse.BodyHandlers.ofString());
            System.out.print(response.body());
        }
    }

    public static void main(String[] args) throws Exception {
        read(HttpClient.Builder.NO_PROXY);
        read(ProxySelector.of(new InetSocketAddress("127.0.0.1", 18762)));
    }
}
```

执行 `java RouteDemo.java`。预期先后对应刚才的前两行。`NO_PROXY` 是此处传给构造器的 Java 常量，和 curl 读取的同名环境变量没有联动。若两个客户端都输出预期结果，就能确认同一 JVM 内对同一个目标也可以做不同选择。

最后，利用模拟端明确拒绝 CONNECT 的行为，观察一次有意制造的失败。

```sh
curl -q -v --noproxy '' --proxy http://127.0.0.1:18762 https://books.example/
```

终端一应出现 `CONNECT books.example:443 HTTP/1.1` 和 403，终端二报告隧道失败。这个目标无需在公网解析。实验没有完成网站 TLS，也没有测到公网出口。它验证的是客户端把什么交给了哪个本机接收端。结束时在终端一按 Ctrl+C。

实现参考 [Python http.server](https://docs.python.org/3/library/http.server.html)、[Java 单文件启动](https://docs.oracle.com/en/java/javase/21/docs/specs/man/java.html)、[ProxySelector.of](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/net/ProxySelector.html) 及 [Chrome 网络面板](https://developer.chrome.com/docs/devtools/network/reference/)（核对日期 2026-12-24）。实验接收端仅限本机教学使用。

---

上一章　[HTTP 代理与 SOCKS5 怎样代为连接](./06-proxy-protocols.md)　·　[目录](./README.md)　·　下一章　[VPN、TUN 与分流怎样改变路径](./08-vpn-tun.md)
