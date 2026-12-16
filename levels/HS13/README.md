# HS13 · 第 13 关高分 TAS

**8608 分，6 命，SR 03:15.830。** [下载完整输入](8608-v18/HS13-8608-264Hz-v18.tas) · [分段和实机证据](8608-v18/README.md) · [半程输入](research/partials/README.md) · [继续接路线](research/handoff/README.md)

v18 为 264 Hz、固定方向，全程无 Shift 转向。收齐 25 颗分数球和第 2、3、4 节的 3 颗命球。路线使用第一节盘底触发和正常的球体重叠分离，未采用纸球卡缝穿模远弹。后续研究继续遵守这一限制。展示版换向要另做等价性检查。此次对照发现变球后仍有极小的速度差，固定视角输入保留为成绩基准。

[插件与模拟器来源、版本和设置](../../docs/replay.md) · [奇偶帧、暂停与换向实测](research/input-checks.md) · [路线优化方法](../../docs/method.md)

## 在游戏中播放

1. 准备 Ballance Player 0.3.9（x86）与[官方 BML+ 0.3.14](https://github.com/doyaGu/BallanceModLoaderPlus/releases/tag/v0.3.14)。建议使用独立副本。安装前关闭游戏并保留已有配置。
2. 将一份 [TASSupport R3 对应源码构建的插件](https://github.com/hzyhhzy/BallanceMods/blob/0758469194e1d7322c705967aa6188b7c84b4869/TASSupport/README.md) 放到 `ModLoader/Mods/TASSupport.bmodp`。保留官方 BMLPlus.dll。移开其他 TAS、CK 排序或转向修复插件，避免重复处理。
3. 参考 [TASSupport.cfg](playback/TASSupport.cfg) 设置 `ModLoader/Configs/TASSupport.cfg`。旧配置会保留显式关闭的选项。保持 `LegacyMode`、`PlayThroughSettlement`、`Replay.Enabled`、`StableContacts`、`ResetPlayerForces`、`GuardPrecision` 开启，`LosslessTurns264` 关闭。
4. 将 [HS13-8608-264Hz-v18.tas](8608-v18/HS13-8608-264Hz-v18.tas) 放进 `ModLoader/TASRecords/`，通过 TASSupport 选择该输入回放第 13 关。等到结算。常规观看配置不会自动退出，也不负责桌面隔离或静音。
5. 查看 `ModLoader.log`。标准模式有 `CK order 1`、`reset input forces 1`、`x87 guard 1`。结算日志应出现 `TAS settled at 195829.547 ms with 6108 energy and 6 lives.`。6108 是基础能量，另外加上 6 × 200 命球奖励和 1300 关卡奖励。

[实机检查摘要](8608-v18/evidence/player-r3.json) 列出核验时各文件的 SHA-256。已验证的 R3 插件二进制摘要为 `b79b48139aac3a800708c85b7e96a66ec9065a65ba5b8f2ac59087e7a32e6207`。自行编译的二进制可能因工具链变化而有不同哈希。运行环境和插件需单独准备。

## 兼容性边界

| 环境 | 已有证据 |
| --- | --- |
| 0.3.14 + 标准 R3 | 通过原版游戏结算。两个显式开启结算回放的 R2 样本也得到相同结果 |
| 0.3.14 + R2 关闭稳定措施 | 六个对照样本都得 8608。速度在第 53221 或 53222 帧开始不同，冲线晚 1 至 6 帧。无法据此承诺任意一次都能复现 |
| 0.3.4 模拟对照 | v18 在第 23552 帧发生物理分叉，第 35217 帧 Game Over。早期计时列差异可忽略，物理差异影响通关 |

新开局、跨版本前缀和第四节更快的旧前缀是独立实验。它们各自的已测范围见[研究笔记](research/README.md)。当前没有已验收的三环境同分成品。
