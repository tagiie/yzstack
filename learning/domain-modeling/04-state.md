# 04　给每条历史找对主人

假设 AI 给出一张表，主键是条码，状态依次为可借、借出、逾期、争议中、已预约。周三小周拿走了 C17，周四小林才对上周的逾期发起申诉。现在把 C17 改为“争议中”，柜台还能看出书在小周手里吗？

要找出状态属于谁，可以问一句，**同一时刻，这两件事能同时为真吗？** 可以同时为真的事实，硬塞进同一个互斥枚举就会丢信息。

## 先画一笔预约

```mermaid
stateDiagram-v2
  state "排队中" as Waiting
  state "保留中" as Held
  state "已领取" as Collected
  state "已取消" as Cancelled
  state "已过期" as Expired
  [*] --> Waiting
  Waiting --> Held: 分配到一册
  Waiting --> Cancelled: 主动退出
  Held --> Cancelled: 截止前取消
  Held --> Expired: 到达截止后清理
  Held --> Collected: 截止前核对通过
```

排队中与保留中属于非终态。检查重复预约前要先处理到期。已过期的 R5 不能回到队首，重新预约会得到新编号。即使一开始就有书，仍可在同一事务中经历排队和分配，外部只看到保留结果。

一条箭头还缺少执行条件。把“已领取”写成一个 Java 方法，评审时就能逐项指出拒绝理由。下面是预约对象内部片段，调用者已通过身份校验。

```java
void collect(ReaderId reader, CopyId scanned, Instant now) {
    if (status != HELD) throw new NotHeld();
    if (!owner.equals(reader)) throw new WrongReader();
    if (!heldCopy.equals(scanned)) throw new WrongCopy();
    if (!now.isBefore(expiresAt)) throw new HoldExpired();
    status = COLLECTED;
}
```

如果读者拿来同版的 C18，也必须拒绝。排队时同版可替代，保留后已经指定了实物。允许柜台换册将产生一条需要另行讨论的规则。

## 再把同一时刻横切一刀

| 观察对象 | 周一投箱后，回执已到 | 周二验收分配后 | 小周领取后 |
| --- | --- | --- | --- |
| C17 的实物状态 | 待验收 | 已保留给 R5 | 已借出 |
| R5 的进度 | 排队中 | 保留中 | 已领取 |
| L8 的历史 | 已归还，按时 | 不变 | 不变 |
| 新借阅 L9 | 尚不存在 | 尚不存在 | 借阅中 |

如果验收时回执还没到，馆员可先以验收时间登记归还并放行完好实物，认定依据标为暂定。补传或复核时按原借阅和证据时间匹配，不能按“条码最新一笔”覆盖 L9。

逾期也要分开问。当前是否超期，取决于借阅尚未结束、当前时间已过到期点，以及证据是否齐全。历史上是否迟还，取决于最终认定时间是否晚于到期点。证据待核时，界面显示待核对。即便为了检索缓存判断结果，也要能从原始事实重新计算。

## 身份和取值

两笔预约即使读者、版次都相同，只要一次已取消、一次刚建立，就是两个需要分别追踪的**实体**。实体靠身份延续。反过来，两个领取窗口只要起止时刻相同，就能按值互换。这样的概念适合做**值对象**。

```java
record PickupWindow(Instant start, Instant end) {
    PickupWindow {
        if (!start.isBefore(end)) throw new IllegalArgumentException();
    }
    boolean contains(Instant at) {
        return !at.isBefore(start) && at.isBefore(end);
    }
}
```

若改用这个值对象，就由它统一判断窗口，替换前面方法中的截止比较。窗口可以替换，过去发放窗口的记录仍可留存。是否要保留历史和是否需要独立身份是两个问题。

现在让两台柜台同时执行那段 Java。两边都看见 HELD，两边都能通过判断。对象内的规则已经完整，系统仍可能借出两次。

[下一章 · 从并发事故推导聚合](05-consistency.md)
