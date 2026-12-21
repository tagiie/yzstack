# Java 静态检查｜个人使用，不改业务仓库

2026-12-19 · [本地脚本](../tools/java_changed.py) · [行动项](../actions/README.md)

**推荐做法**　将脚本放在个人工具目录，用一条命令执行编译、报告生成和范围过滤。不要反复把插件加进业务 POM 再删掉。后者容易误提交，也可能在恢复 POM 时覆盖真正的依赖变更。脚本只在主动运行时生效，不改共享 POM、settings.xml、CI 或 Git hooks。其他开发者照常编译。普通 mvn compile 不会自动调用本脚本。

| 工具 | 输入 | 能发现什么 | 个人模式 |
| --- | --- | --- | --- |
| Checkstyle | Java 源码 | 命名、导入、缩进等规则违规 | 默认 google_checks.xml，优先换成项目认可的规则 |
| SpotBugs | 编译后的字节码 | 部分空指针、资源使用等潜在缺陷 | 取主要源码位置，不能保证覆盖所有缺陷 |
| ArchUnit | 编译后的类及依赖关系 | 例如禁止控制层直接访问仓储层 | 另行试验的架构测试，本脚本不引入 |

## 0. 一次性准备

适用 Windows PowerShell、Python 3.9+（仅标准库）、Git、能直接运行 mvn compile 的 Maven Java 模块。先用项目兼容的 JDK、Maven 和制品仓库。脚本固定 Checkstyle Maven 插件 3.6.0 和 SpotBugs Maven 插件 4.10.5.0。若制品仓库或 JDK 不支持，按项目兼容版本修改个人副本。不要为了分析升级共享项目。

把 yzstack 的 tools/java_changed.py 复制到个人目录。以下第一条在 yzstack 根目录执行，之后切换到业务模块。也可直接下载脚本到同一位置。

~~~powershell
New-Item -ItemType Directory -Force "$HOME\devtools" | Out-Null
Copy-Item .\tools\java_changed.py "$HOME\devtools\java_changed.py"
$check = "$HOME\devtools\java_changed.py"
python --version
git --version
mvn -v
~~~

在有 pom.xml 和 src/main/java 的业务模块目录运行。先用 git status --short 记录现状，确认 target 已忽略。Maven 会执行项目原有的编译生命周期，报告放在本机 target，下次提交只暂存业务文件。脚本不上传源码，不自动暂存。Maven 仍可能下载依赖，日志和报告仅保存在本地。

## 1. 新项目

若整个模块由自己从零开发，全量检查本模块全部未被 Git 忽略的生产 Java 源文件。即便是新项目，也不必先接入团队 CI。

~~~powershell
$check = "$HOME\devtools\java_changed.py"
python $check --all
$LASTEXITCODE
~~~

第一次先确认规则是否与项目风格一致。修复后重跑。新建项目若已混有其他开发者的代码，直接使用下面的增量模式。

## 2. 老项目或多人维护的项目

### 只看当前未提交改动

~~~powershell
$check = "$HOME\devtools\java_changed.py"
git status --short
python $check --base HEAD
$LASTEXITCODE
~~~

比较 HEAD 与工作区最终内容，含已暂存、未暂存和未忽略的新文件。未改文件不报，同一旧文件只看右侧新增或替换行。新文件整份检查。删除行无新位置。提交后 HEAD 已前移，不能用它复查刚提交的内容。

### 看本次 Ticket 的全部改动

最简单的办法是在干净、独立的 Ticket 分支开工前记录起点，跨会话时保留该 SHA。

~~~powershell
$base = git rev-parse HEAD
# 开发、分几次提交后，在同一个 PowerShell 中运行
python $check --base $base
~~~

已经开工则用实际目标分支的共同祖先。下例假设本地已有最新 origin/main，若团队用 develop，请换成对应引用。

~~~powershell
$base = git merge-base HEAD origin/main
if ($LASTEXITCODE -ne 0) { throw "请检查目标分支" }
git diff --stat $base
python $check --base $base
git diff --cached --name-only
~~~

**范围由差异决定，不按作者识别。** 混入其他开发者提交会一起检查。优先一票一分支。脚本把改名或移动当成新路径，整文件格式化也会扩大差异。纯改名建议独立提交后重设起点。不要为了过检查清理整个旧文件。

## 3. 命令背后发生什么

脚本依次调用以下目标，使用生成报告的 goal，避免按全仓历史告警直接失败。下面的命令仅供排障，手工执行时可能显示旧问题。

~~~powershell
mvn -B compile org.apache.maven.plugins:maven-checkstyle-plugin:3.6.0:checkstyle com.github.spotbugs:spotbugs-maven-plugin:4.10.5.0:spotbugs "-Dcheckstyle.config.location=google_checks.xml" "-Dcheckstyle.output.format=xml" "-Dspotbugs.xmlOutput=true"
~~~

读取 target/checkstyle-result.xml 和 target/spotbugsXml.xml，配合 git diff -U0 计算的行范围过滤。日常只看终端摘要。Maven 原始日志路径在终端首行，含全量信息。退出码 0 表示范围内无命中或无改动，1 表示有命中，2 表示执行不完整。旧项目试用时三者均只影响本次本地命令，不会自动阻止 Git 提交。

### 必须知道的限制

- **过滤报告不等于只分析改动行。** 两个插件需要文件或类上下文。旧代码照样可能出现在原始 XML 中。项目原本编译失败、已有门禁失败、解析不了旧语法或依赖缺失时，不能把结果当作通过。
- 行命中与新增缺陷是两种口径。改一行可能触发旧行上的空指针，也可能只是碰到已有问题。普通修改只按 SpotBugs 主位置起始行和 Checkstyle 行号筛选。无可映射源码路径的缺陷可能漏掉。高风险改动可另外在独立工作树对基线和当前代码以相同版本及规则生成报告，对比缺陷类型、类、方法及上下文，不用绝对行号判断是否新增。这是可选复核，不加入默认阻断。
- 默认仅覆盖标准 src/main/java 和 target 布局，不覆盖测试源码、生成代码或自定义输出。多模块先按项目规定准备依赖，再进入各个变更模块分别运行。若只能从根构建，先在根目录用上面的 Maven 命令生成报告，再进入各模块执行 python $check --base HEAD --reports-only；此模式不校验报告新鲜度，务必先确认刚刚生成。
- 如果担心残留字节码，在独立工作区按项目惯例做干净构建后再跑。不要修改共享构建来绕过已有检查。

## 4. 本地首次验收

在临时分支做一次，不提交故意制造的错误。

1. 确认原项目能编译，选择有旧告警的文件，保留旧行不动。
2. 在另一个方法故意加一个违规局部变量名，例如 bad_name。运行增量命令，确认命中新行且不列旧行。
3. 在临时新类的方法里写入 String value = null; return value.length(); 并让方法返回 int。确认 SpotBugs 的实际告警位置。若没命中，查原始 XML，区分工具没检出和脚本过滤。
4. 仅撤销试验改动，保留一处正常业务变更再跑，确认旧告警不阻塞。检查 git status 和暂存清单，确认没有额外 POM、报告或脚本。
5. 记录使用的 JDK、Maven、插件版本和本地结果。这里的验证通过后再勾选行动项。

## 5. 真实运行测试是否进库

可共享、可复现的回归测试值得随代码提交。固定时钟、随机种子和数据，隔离账号、端口与状态，测试后清理；依赖专用服务或凭据的用例用独立集成测试环境执行。先在干净检出和团队 CI 上证明能复现。本地一次通过不能保证别人也通过。后续失败时先查同一环境下基线能否通过，再区分真实回归、预期变更、环境差异和不稳定测试。

## 验证记录与参考

2026-12-19 在临时 Git 项目使用模拟 XML 验证了增量过滤。全量 5 条，增量 3 条，排除了同一旧文件未改行上的两条。当前环境无法解析 Maven 镜像域名，尚未完成真实插件联调。

- [Checkstyle Maven 报告目标及参数](https://maven.apache.org/plugins/maven-checkstyle-plugin/checkstyle-mojo.html)
- [SpotBugs Maven 报告目标及参数](https://spotbugs.github.io/spotbugs-maven-plugin/spotbugs-mojo.html)
