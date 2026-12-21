# Java 本地静态检查 · Git / Gerrit 与 SVN

在 Git Bash 中按项目选一个脚本。两个脚本相互独立，只需下载一个。默认检查本地未提交改动，旧项目建议先预览范围。

| 工作副本 | 点击下载源码，按原文件名保存 | 默认基准 |
| --- | --- | --- |
| Git / Gerrit | [java_changed.py](https://raw.githubusercontent.com/yyz737242939-ai/yzstack/main/tools/java_changed.py) | 当前 HEAD |
| SVN | [java_changed_svn.py](https://raw.githubusercontent.com/yyz737242939-ai/yzstack/main/tools/java_changed_svn.py) | 工作副本中各文件的 BASE |

## 先试一次

在个人目录下创建 devtools 文件夹，把选好的脚本放进去。已下载整个 yzstack 的用户也可以从仓库根目录复制。

~~~bash
mkdir -p "$HOME/devtools"
# 仅在已下载整个仓库时，从 yzstack 根目录执行下一行
cp tools/java_changed*.py "$HOME/devtools/"
~~~

切换到同时包含 pom.xml 和 src/main/java 的业务模块目录。下面两段二选一，在同一个 Git Bash 窗口执行。预览只需要 Python 3.9+ 和对应的命令行客户端，不会启动 Maven。

Git Bash 赋值写成 `check=...`，等号两侧不留空格。新开终端后重新执行对应的预览段。出现 `Unknown option: --list-only` 时，用 `ls -l "$check"` 核对脚本路径。

### Git / Gerrit

~~~bash
check="$HOME/devtools/java_changed.py"
git status --short
python "$check" --list-only
~~~

### SVN

~~~bash
check="$HOME/devtools/java_changed_svn.py"
svn status src/main/java
python "$check" --list-only
~~~

预览中 `A.java: 12-15, 23` 表示检查第 12 到 15 行及第 23 行。`whole file` 表示整个文件。确认范围正确后再正式运行。

### 两套工具共用的正式检查命令

~~~bash
mvn -v
python "$check"
echo "$?"
~~~

| 看到什么 | 如何处理 |
| --- | --- |
| 0，In-scope findings: 0 | 本次范围没有命中告警 |
| 0，Analysis skipped 或 Scope only | 没有可检查的新行，或只做了预览。没有执行分析 |
| 1，列出文件、行号和告警 | 查看对应代码，修复后重跑 |
| 2，CHECK INCOMPLETE | 检查工作副本、基准、Maven 日志和 XML。不能视为通过 |

## 两套工具如何划定范围

- Git 版默认等同于 `--base HEAD`。合并看已暂存与未暂存的最终工作区内容，另计未忽略的新文件。若只提交暂存区，先确认它和工作区一致。还没有首次提交时使用 `--all`。
- SVN 版按本地 `svn status --xml --verbose` 识别状态，对修改文件读取 `svn cat -r BASE`，按行比较，忽略 CRLF 与 LF 差异。不执行 update，不依赖 Git。新增、替换和未纳管的 Java 文件整份检查。未纳管目录会递归扫描，其中可能包含原本想忽略的文件。仅属性变更不产生新行。冲突、缺失或外部工作副本请先单独核对。提交后 BASE 会改变，SVN 版不接受 Git 的 `--base`。
- 两者均只显示新增或替换行上的告警。删除行没有当前行号。整文件格式化、移动文件或混入他人改动会扩大范围。新文件纳入检查并不会自动加入版本管理。

## 环境和影响

**推荐做法**　将脚本放在个人工具目录，用一条命令执行编译、报告生成和范围过滤。不要反复把插件加进业务 POM 再删掉。后者容易误提交，也可能在恢复 POM 时覆盖真正的依赖变更。脚本只在主动运行时生效，不改共享 POM、settings.xml、CI 或 Git hooks。其他开发者照常编译。普通 mvn compile 不会自动调用本脚本。

| 工具 | 输入 | 能发现什么 | 个人模式 |
| --- | --- | --- | --- |
| Checkstyle | Java 源码 | 命名、导入、缩进等规则违规 | 默认 google_checks.xml，优先换成项目认可的规则 |
| SpotBugs | 编译后的字节码 | 部分空指针、资源使用等潜在缺陷 | 取主要源码位置，不能保证覆盖所有缺陷 |
| ArchUnit | 编译后的类及依赖关系 | 例如禁止控制层直接访问仓储层 | 另行试验的架构测试，本脚本不引入 |

### 正式运行前

适用 Git Bash、Python 3.9+（仅标准库）、对应的 Git 或 SVN 命令行客户端、能直接运行 mvn compile 的 Maven Java 模块。先用项目兼容的 JDK、Maven 和制品仓库。脚本固定 Checkstyle Maven 插件 3.6.0 和 SpotBugs Maven 插件 4.10.5.0。若制品仓库或 JDK 不支持，按项目兼容版本修改个人副本。不要为了分析升级共享项目。

确认 target 已忽略。脚本执行模块原有编译生命周期，Maven 可能下载依赖。日志和报告留在本机。提交前检查工作副本状态。

## 常用选项

| 命令 | 用途 |
| --- | --- |
| `python "$check" --all` | 全量检查当前模块的生产 Java 文件，适合新项目 |
| `python "$check" --reports-only` | 仅过滤已有报告，须自行确认 XML 是刚生成的 |
| `python "$check" --all --list-only` | 只列出全量范围，不跑 Maven |

### Git 专用 · 跨多次提交复查 Ticket

最简单的办法是在干净、独立的 Ticket 分支开工前记录起点，跨会话时保留该 SHA。

~~~bash
base=$(git rev-parse HEAD)
# 开发、分几次提交后，在同一个 Git Bash 中运行
python "$check" --base "${base:?请先记录起点}"
~~~

已经开工则用实际目标分支的共同祖先。下例假设本地已有最新 origin/main，若团队用 develop，请换成对应引用。

~~~bash
if base=$(git merge-base HEAD origin/main); then
  git diff --stat "$base"
  git diff --cached --name-only
  python "$check" --base "$base"
else
  echo "请检查目标分支" >&2
fi
~~~

**范围由差异决定，不按作者识别。** 混入其他开发者提交会一起检查。优先一票一分支。脚本把改名或移动当成新路径，整文件格式化也会扩大差异。纯改名建议独立提交后重设起点。不要为了过检查清理整个旧文件。

## 分析命令与排障

脚本依次调用以下目标，使用生成报告的 goal，避免按全仓历史告警直接失败。下面的命令仅供排障，手工执行时可能显示旧问题。

~~~bash
mvn -B compile org.apache.maven.plugins:maven-checkstyle-plugin:3.6.0:checkstyle com.github.spotbugs:spotbugs-maven-plugin:4.10.5.0:spotbugs "-Dcheckstyle.config.location=google_checks.xml" "-Dcheckstyle.output.format=xml" "-Dspotbugs.xmlOutput=true"
~~~

读取 target/checkstyle-result.xml 和 target/spotbugsXml.xml，按 Git 或 SVN 的差异行过滤。日常只看终端摘要。Maven 原始日志路径在终端的 Local Maven log 行，含全量信息。退出码 0 表示范围内无命中或无改动，1 表示有命中，2 表示执行不完整。旧项目试用时三者均只影响本次本地命令，不会自动阻止 Git 提交。

### 必须知道的限制

- **过滤报告不等于只分析改动行。** 两个插件需要文件或类上下文。旧代码照样可能出现在原始 XML 中。项目原本编译失败、已有门禁失败、解析不了旧语法或依赖缺失时，不能把结果当作通过。
- 行命中与新增缺陷是两种口径。改一行可能触发旧行上的空指针，也可能只是碰到已有问题。普通修改只按 SpotBugs 主位置起始行和 Checkstyle 行号筛选。无可映射源码路径的缺陷可能漏掉。高风险改动可另外在独立工作树对基线和当前代码以相同版本及规则生成报告，对比缺陷类型、类、方法及上下文，不用绝对行号判断是否新增。这是可选复核，不加入默认阻断。
- 默认仅覆盖标准 src/main/java 和 target 布局，不覆盖测试源码、生成代码或自定义输出。多模块先按项目规定准备依赖，再进入各个变更模块分别运行。若只能从根构建，先在根目录用上面的 Maven 命令生成报告，再进入各模块执行 python "$check" --reports-only；此模式不校验报告新鲜度，务必先确认刚刚生成。
- 如果担心残留字节码，在独立工作区按项目惯例做干净构建后再跑。不要修改共享构建来绕过已有检查。

## 本地首次验收

在临时 Git 分支或独立 SVN 工作副本做一次，不提交故意制造的错误。

1. 确认原项目能编译，选择有旧告警的文件，保留旧行不动。
2. 在另一个方法故意加一个违规局部变量名，例如 bad_name。运行增量命令，确认命中新行且不列旧行。
3. 在临时新类的方法里写入 String value = null; return value.length(); 并让方法返回 int。确认 SpotBugs 的实际告警位置。若没命中，查原始 XML，区分工具没检出和脚本过滤。
4. 仅撤销试验改动，保留一处正常业务变更再跑，确认旧告警不阻塞。检查 git status 或 svn status，确认没有额外 POM、报告或脚本。
5. 记录使用的 JDK、Maven、插件版本和本地结果。这里的验证通过后再勾选行动项。


## 常见问题

- 提示找不到 svn 时，在 Git Bash 执行 `svn --version`。只有图形客户端时，确认已安装命令行组件并加入 PATH，重开终端。
- 找不到模块时，确认当前目录有 pom.xml 和 src/main/java。脚本保存在个人目录，执行位置是业务模块。
- 预览有文件但正式运行失败时，先看 Local Maven log 中第一条构建错误。检查 JDK、插件仓库和依赖，再核实两个 XML 文件及其时间。Checkstyle 报告缺少范围内的文件也会报检查不完整。
- SVN 大范围改动时每个修改文件会读取一次 BASE。相同内容重复出现时，行号划分可能与客户端界面略有不同。

## 真实运行测试是否进库

可共享、可复现的回归测试值得随代码提交。固定时钟、随机种子和数据，隔离账号、端口与状态，测试后清理；依赖专用服务或凭据的用例用独立集成测试环境执行。先在干净检出和团队 CI 上证明能复现。本地一次通过不能保证别人也通过。后续失败时先查同一环境下基线能否通过，再区分真实回归、预期变更、环境差异和不稳定测试。

## 验证记录与参考

本次用临时 Git 仓库、模拟 SVN 命令输出和两份模拟 XML 验证了范围预览、增量和全量过滤、纯删除等场景。真实 SVN 客户端、Windows 和 Maven 插件联调待验证。

- [Checkstyle Maven 报告目标及参数](https://maven.apache.org/plugins/maven-checkstyle-plugin/checkstyle-mojo.html)
- [SpotBugs Maven 报告目标及参数](https://spotbugs.github.io/spotbugs-maven-plugin/spotbugs-mojo.html)
