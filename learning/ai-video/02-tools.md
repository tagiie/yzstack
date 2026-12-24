# 02　选对生成入口和剪辑软件

听到“用可灵做五段，剪映拼起来”这样的方案，先追问两句。在哪里点生成？最终发到哪里？同一模型换个入口，计费单位、可选参数和适用协议都可能换掉。剪辑里再加一枚贴纸，整条影片可用的范围也可能变化。

## 先认清你点的是哪一层

- **模型**负责合成画面，名称一般带版本。例如 Seedance 2.0、Veo 3.1 Lite、Gen-4.5。
- **入口**决定能选哪些模型、能传什么、扣多少。即梦和 Google Flow 是创作平台。阿里云百炼还提供 API，也就是让程序提交任务的接口。个人网页会员的余额不能直接拿去估算另一个入口。
- **剪辑软件**把已选镜头排在时间线上，负责精确到帧的取舍、音量、字幕和交付。它也可能内置生成入口。例如剪映 Hub 能调用 Seedance 2.6，但你在时间线上把一张照片延长一秒，不需要为此重新生成一段视频。

**以下产品信息、价格和协议统一核对于 2026-12-24。** 链接指向官方公开资料。模型发布、网页可访问、你的账号可生成和作品可商用，是要分别确认的四件事。下面选择有明确操作资料的版本来做比较，不按榜单排名。

## 三条能走通的路线

| 手里的条件 | 先选这条路 | 第一次只做什么 |
| --- | --- | --- |
| 中国大陆，有可用的即梦额度 | [即梦](https://jimeng.jianying.com/) 的 Seedance 首尾帧 → [剪映专业版](https://www.jianying.com/web/professional) | 把 S03 的两张定位照放入首尾帧，选 6 秒，先看扣分 |
| 年满 18 岁，在 Flow 支持地区且有额度 | [Google Flow](https://flow.google.com/) 的 Veo 3.1 Lite → [DaVinci Resolve](https://www.blackmagicdesign.com/cn/products/davinciresolve/) | Video → Frames，首尾各一张，输出数量选 1，6 秒 |
| 不想付费、不能上传或模型不开放 | 手机照片 → 本地剪辑 → 需要时再替换一个镜头 | 用第 6 章的五张移船照片拼出 S03，不调用云模型 |

先用自己的空桌照片测试导入和导出。若某一按钮出现会员标志、需要绑卡、开启试用续费或显示费用超出预算，到这里就停。用第三条路能练完整套剪辑和验收。

### 国内怎么选

#### 即梦与剪映

[即梦用户协议第 2.2、9 条](https://lf9-cdn-tos.draftstatic.com/obj/ies-hotsoon-draft/vco/17620dba-f821-4a18-85f9-b8b11f73304a.html)（2026-12-10 生效）限定该服务在中国大陆提供。输入要有权使用，相关权益在法律允许范围内归用户或依法享有权利的人。输入、输出涉及服务和模型优化许可，公开发布还涉及推广及其他用户再创作。不要拿未获上传许可的素材试机。

[即梦会员活动页](https://jimeng.jianying.com/tools/jimeng-mobile-membership-offer)列出 Seedance 2.5，也展示过“随心生成”首月 33 元、次月 69 元、每月 725 积分的活动。活动页的限时畅用有具体模型、期限和清晰度限制，不能据此推算任意一条片都免费。本课沿用有[官方操作手册的 2.0](https://jimeng.jianying.com/tutorials/seedance-2-0)，支持 4–15 秒、首尾帧和多模态参考。若列表已换版，只在新版本能选相同输入方式和时长时照搬。手册对写实真人脸上传有明确限制，练习只拍物品。

[剪映 Hub 的 Seedance 2.6 页面](https://www.jianying.com/pc/models/seedance-2-6/)展示了多参考图和直接进入时间线的做法。该页未给出通用单价，生成、会员素材和导出权益分开查。中文桌面端适合先上手裁剪、识别字幕。按[剪映素材许可第 3.2、3.5 条](https://sf1-cdn-tos.douyinstatic.com/obj/ies-hotsoon-draft/vco/f72e9cd9-cc19-4db7-ba74-0794833ce854.html)，无特殊标记的素材通常仅限个人用途，商用标记也有用途和地域边界，默认授权限中国大陆，另有约定的看具体条款。混用取最窄范围。哪怕主画面全是自己拍的，也要单看模板、字体、特效和贴纸。

#### 万相与百炼

要批量比较同一组首尾帧，或手头已有一段想修改的实拍，可看[万相 2.7 图生视频](https://help.aliyun.com/zh/model-studio/wan-image-to-video-guide)和[视频编辑](https://help.aliyun.com/zh/model-studio/wan-video-editing-api-reference)。前者支持首帧、首尾帧、续写，后者接收已有视频。北京与新加坡有不同计价表和部署范围。以华北 2（北京）720P 为例，wan2.7-i2v 成功输出每秒 0.6 元，wan2.7-videoedit 输入和输出各按每秒 0.6 元计，这两项表列无免费额度。见[百炼模型价格](https://help.aliyun.com/zh/model-studio/model-pricing)和[服务协议第 7.4–7.6 条](https://terms.alicdn.com/legal-agreement/terms/common_platform_service/20230728213935489/20230728213935489.html)。自有及关联方模型有附条件的权益约定，商业使用前仍要评估侵权风险。新手无需开通 API。

#### 可灵与第三方入口

[快手于 2026-10-17 公布的 Kling 4.0 能力](https://ir.kuaishou.com/zh-hans/news-releases/news-release-details/kelingaixinyidaimoxingklin1g-40zhengshishangxian)包括多项参考、多关键帧和最长 30 秒生成。若想指定船经过的中间位置，可把它列为候选。公告不能证明可灵国内每个账号都开放，也没有给出通用扣费和商用许可。未核实自有站套餐前，不把它写入固定报价。

同名模型也能在境外的 [Adobe Firefly 模型列表](https://helpx.adobe.com/firefly/web/work-with-audio-and-video/work-with-video/generate-videos-using-kling.html)中见到。[合作模型表](https://helpx.adobe.com/creative-cloud/apps/generative-ai/non-adobe-models-in-adobe-products.html)给出的 Kling 4.0 文生/图生 **720p 带音频**为每秒 35 个 Adobe 生成式点数。该数字不能用来估算可灵自有站。[Firefly 常见问题](https://helpx.adobe.com/firefly/web/get-started/learn-the-basics/adobe-firefly-faq.html)列有地区限制，中国大陆不作为可用路线。Firefly 功能的商用说明有例外，合作模型还需自行判断是否适合项目，不能把 Adobe 自研模型的承诺套给合作模型。

### 海外怎么选

#### Google Flow

[地区及语言清单](https://support.google.com/flow/answer/16353544?hl=en)要求 18 岁以上，美国、新加坡在列，中国大陆未列。根据[模型功能表](https://support.google.com/flow/answer/16352836?hl=en)，Veo 3.1 Lite 可做 4、6、8 秒的文生、首帧或首尾帧视频，参考素材模式限 8 秒，不提供视频编辑与延长。若要编辑一段已有动作，可在可用地区查看 Omni Flash 1.2。[积分页](https://support.google.com/flow/answer/16526234?hl=en)列出非订阅用户每天 50 点，高峰期可能无法生成视频。Lite 一般档每条 10 点，Ultra 为 5 点，特殊低优先级另计。Omni Flash 1.2 在 10 秒以内的 720p 生成或编辑按每秒 3 点计。[使用说明](https://support.google.com/flow/answer/16353333?hl=en)写明 Google 对相关原创生成内容不主张所有权，使用仍受服务条款约束，并有 SynthID 隐形水印。

#### Runway

已有 Standard 或以上账号、只想拿一张照片试运动，可以用网页 [Gen-4.5](https://help.runwayml.com/hc/en-us/articles/46974685288467-Creating-with-Gen-4-5)，文生或图生，720p，2–10 秒，24 或 25 帧/秒，基础费率每秒 12 点。它的图生入口只按一张起始图设计本课练习。[价格页](https://runwayml.com/pricing)列出免费档一次性 125 点、Standard 每月 625 点，免费点数不解锁所有模型。[商用说明](https://help.runwayml.com/hc/en-us/articles/21668707517587-Can-I-use-the-content-I-made-in-Runway-for-commercial-purposes)允许商业使用自己创作的内容。另查[服务条款](https://runwayml.com/terms-of-use)的所在地和资格要求，未查到覆盖所有地区的正面清单，不承诺特定地区可开通。

#### DaVinci Resolve

[官方中文培训和下载页](https://www.blackmagicdesign.com/cn/products/davinciresolve/training)提供 Mac、Windows、Linux 版。Resolve 21 有免费版，中国站 Studio 21 标价 2,500 元。练习用免费版手动剪片、加字幕即可。正式采用前按所在地和操作系统验证下载、许可与编解码支持，特别是能否导入手机素材、能否输出带声 MP4。购买 Studio 也不会转让外部素材的版权。

### 旧教程里找不到的入口

看到旧教程推荐 Sora 时，可以跳过注册环节。[OpenAI 停服说明](https://help.openai.com/en/articles/20001152-what-to-know-about-the-sora-discontinuation)记录，网页和应用已于 2026-04-26 停用，API 已于 2026-09-24 停用。

## 用 S03 做一次纸面报价

成片需要 5 秒。假设每次只出一个 6 秒候选，生成两次均成功，第二条才可用。按上面的示例档位，Flow Lite 普通档用 20 点，Runway Gen-4.5 用 144 点，百炼北京万相图生用 7.2 元。若在百炼改一段已有的 6 秒视频，输入和输出各 6 秒，**一次**编辑就是 7.2 元。各家积分无法直接相加或比较。

先记下入口、模型、档位、候选数量、预计扣费和余额，再问“有几秒能放到时间线上”。万相例子花 7.2 元，剪进 5 秒，实际每秒 1.44 元。若全废，就记录本轮花费和零可用秒，别把分母写成生成总时长。预算紧时，做一遍 S03 已经足够发现很多问题。

---

[上一章 · 把一个念头剪成 24 秒](01-story.md)　/　[回到目录](README.md)　/　[下一章 · 给模型看什么](03-inputs.md)
