# HS13 · 第 13 关高分 TAS

**8616 分，6 命，SR 03:12.019。** [下载 Mpair 回放版](8616-Mpair/HS13-8616-Mpair-264Hz-plus48.tas) · [分段与实机证据](8616-Mpair/README.md) · [五节复盘](research/README.md) · [纸球算法](research/paper.md)

Mpair 使用 264 Hz，固定朝向，收齐 25 颗分数球以及第 2、3、4 节的 3 颗命球。第一节沿用盘底触发和游戏原有的重叠分离，排除纸球卡在缝隙里因穿模远弹的走法。

## 在游戏中播放

1. 准备 Ballance Player 0.3.9（x86）与[官方 BML+ 0.3.14](https://github.com/doyaGu/BallanceModLoaderPlus/releases/tag/v0.3.14)。建议使用独立副本，先保留已有配置。
2. 将一份 [TASSupport R3 对应源码构建的插件](https://github.com/hzyhhzy/BallanceMods/blob/0758469194e1d7322c705967aa6188b7c84b4869/TASSupport/README.md) 放到 `ModLoader/Mods/TASSupport.bmodp`。保留官方 BMLPlus.dll。移开其他 TAS、CK 排序或转向修复插件，避免重复处理。
3. 参考 [TASSupport.cfg](playback/TASSupport.cfg) 设置 `ModLoader/Configs/TASSupport.cfg`。保持 `LegacyMode`、`PlayThroughSettlement`、`Replay.Enabled`、`StableContacts`、`ResetPlayerForces`、`GuardPrecision` 开启，`LosslessTurns264` 关闭。旧配置里显式设置的 0 仍会生效。
4. 将 [HS13-8616-Mpair-264Hz-plus48.tas](8616-Mpair/HS13-8616-Mpair-264Hz-plus48.tas) 放进 `ModLoader/TASRecords/`，通过 TASSupport 选择该输入，回放第 13 关并等到结算。最后 48 帧是留给较晚冲线分支的空输入。
5. 查看 `ModLoader.log`。标准模式有 `CK order 1`、`reset input forces 1`、`x87 guard 1`。本次 R3 日志为 `TAS settled at 192018.938 ms with 6116 energy and 6 lives.`。总分为 6116 + 6 × 200 + 1300 = **8616**。

[实机摘要](8616-Mpair/evidence/player-r3.json) 列出文件哈希。R3 插件的已验 SHA-256 为 `b79b48139aac3a800708c85b7e96a66ec9065a65ba5b8f2ac59087e7a32e6207`。自行编译可能产生不同二进制。插件和游戏需要单独准备。常规观看配置不会自动退出，也不负责桌面隔离或静音。

## 七次实机回放

| BML+ | 组合 | 次数 | 冲线帧 | 总分 |
| --- | --- | ---: | --- | ---: |
| 0.3.14 | 标准 R3 | 1 | 52456 | 8616 |
| 0.3.14 | VirtualCK PR 测试构建 | 1 | 52456 | 8616 |
| 0.3.4 | 旧回放插件，加 CK 接触排序 | 1 | 52456 | 8616 |
| 0.3.4 | 旧回放插件，无 CK 排序 | 2 | 52458、52460 | 8616 |
| 0.3.14 | R3 关闭稳定措施 | 2 | 52460、52457 | 8616 |

以上使用相同的操作。R3 关闭稳定措施的两次使用无额外空帧的分析版，其余使用回放版。[每次实测](8616-Mpair/evidence/playbacks.json) 给出输入和插件哈希、首差、冲线与计分来源。旧版 0.3.4 使用结算事件和实录能量、命数核分。

三个稳定配置各自对上对应的模拟轨迹。两个版本之间，第 922 帧起有计时差异，第 52138 帧起有物理差异，最后仍同帧冲线。关掉稳定措施的四次也从第 52138 帧开始偏离各自的参考，冲线晚 1 至 4 帧。样本支持跨环境同分，不能保证每一次都走完全相同的路线。复核请优先用标准 R3。

## 其他资料

- [TW3 变木球前缀](research/TW3/README.md) 仅列作研究进度。
- [8608 v18](8608-v18/README.md) 保留历史记录。要观看它，在第 4 步改选 v18 输入，预期能量 6108、SR 03:15.830。这个版本在 0.3.4 模拟中会掉球。
- [回放原理与排错](../../docs/replay.md) · [帧率、奇偶和换向实验](research/input-checks.md) · [路线优化方法](../../docs/method.md)
