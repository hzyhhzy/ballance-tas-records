# HS13 · 第 13 关高分 TAS

**8619 分，6 命，SR 03:10.530。** [下载 JWH 回放版](8619-JWH/HS13-8619-JWH-264Hz-plus48.tas) · [分段与实机证据](8619-JWH/README.md) · [五节复盘](research/README.md) · [纸球算法](research/paper.md)

JWH 使用 264 Hz，固定朝向，收齐 25 颗分数球以及第 2、3、4 节的 3 颗命球。第一节沿用盘底触发和游戏原有的重叠分离，排除纸球卡在缝隙里因穿模远弹的走法。

## 在游戏中播放

1. 准备 Ballance Player 0.3.9（x86）与[官方 BML+ 0.3.14](https://github.com/doyaGu/BallanceModLoaderPlus/releases/tag/v0.3.14)。建议使用独立副本，先保留已有配置。
2. 将一份 [TASSupport R3 对应源码构建的插件](https://github.com/hzyhhzy/BallanceMods/blob/0758469194e1d7322c705967aa6188b7c84b4869/TASSupport/README.md) 放到 `ModLoader/Mods/TASSupport.bmodp`。保留官方 BMLPlus.dll。移开其他 TAS、CK 排序或转向修复插件，避免重复处理。
3. 参考 [TASSupport.cfg](playback/TASSupport.cfg) 设置 `ModLoader/Configs/TASSupport.cfg`。保持 `LegacyMode`、`PlayThroughSettlement`、`Replay.Enabled`、`StableContacts`、`ResetPlayerForces`、`GuardPrecision` 开启，`LosslessTurns264` 关闭。旧配置里显式设置的 0 仍会生效。
4. 将 [HS13-8619-JWH-264Hz-plus48.tas](8619-JWH/HS13-8619-JWH-264Hz-plus48.tas) 放进 `ModLoader/TASRecords/`，通过 TASSupport 选择该输入，回放第 13 关并等到结算。最后 48 帧是留给较晚冲线分支的空输入。
5. 查看 `ModLoader.log`。标准模式有 `CK order 1`、`reset input forces 1`、`x87 guard 1`。本次 R3 日志为 `TAS settled at 190530.297 ms with 6119 energy and 6 lives.`。总分为 6119 + 6 × 200 + 1300 = **8619**。

[实机摘要](8619-JWH/evidence/player-r3.json) 列出文件哈希。R3 插件的已验 SHA-256 为 `b79b48139aac3a800708c85b7e96a66ec9065a65ba5b8f2ac59087e7a32e6207`。自行编译可能产生不同二进制。插件和游戏需要单独准备。常规观看配置不会自动退出，也不负责桌面隔离或静音。

## 11 次实机回放

所有测试用的都是上面那一份 TAS。每项均拿到 6119 能量、6 命。帧号从 0 开始，按每组试验顺序列出。[逐次摘要](8619-JWH/evidence/playbacks.json) 包含文件哈希、首差帧和计分来源。

| BML+ | 回放组合 | 次数 | 实机冲线帧 | 结算 |
| --- | --- | ---: | --- | ---: |
| 0.3.14 | 标准 R3 | 1 | 52045 | 8619 |
| 0.3.14 | VirtualCK PR 测试构建 | 1 | 52045 | 8619 |
| 0.3.4 | 旧回放插件，加 CK 接触排序 | 1 | 52045 | 8619 |
| 0.3.14 | R3 关闭稳定措施 | 4 | 52047、52047、52045、52047 | 8619 |
| 0.3.4 | 旧回放插件，无 CK 排序 | 4 | 52047、52045、52047、52048 | 8619 |

**三个开启稳定措施的配置都和对应的参考轨迹一致。** 两版的计时器累加方式不同，0.3.14 停在 190530.296875 ms，0.3.4 为 190454.21875 ms。两套[模拟轨迹](8619-JWH/evidence/dual.json)对照时，从第 922 帧起只有计时列不同。0.3.4 的分数依据结算事件与实录的能量、命数核对。

关闭稳定措施的 8 次里，2 次与参考保持一致，6 次在终点吊桥的第 51798 帧首次出现物理差异，最终晚 2 或 3 帧。这组样本全部同分，无法保证每次关闭修复后都走相同的轨迹。需要复核操作细节时建议用标准 R3。关于计分余量，见[两条临界对照](8619-JWH/README.md)。

## 其他资料

- [8616 Mpair](8616-Mpair/README.md) 收录上一次完整记录和实机证据。
- [TW3 变木球前缀](research/TW3/README.md) 保留当时的未完成输入。
- [8608 v18](8608-v18/README.md) 保留历史记录。要观看它，在第 4 步改选 v18 输入，预期能量 6108、SR 03:15.830。这个版本在 0.3.4 模拟中会掉球。
- [回放原理与排错](../../docs/replay.md) · [帧率、奇偶和换向实验](research/input-checks.md) · [路线优化方法](../../docs/method.md)
