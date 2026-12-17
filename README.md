# Ballance TAS Records

Ballance 的 TAS 输入、实机成绩和路线优化笔记。每条完整成绩都有独立的输入、分段、按键表、路径点和逐帧轨迹。开发中的路线单列，只有实机结算后的结果才进[成绩索引](index.json)。

| 关卡 | 本次收录 | SR 停表 | 帧率 | 回放 |
| --- | ---: | ---: | ---: | --- |
| [HS13](levels/HS13/README.md) | [8616 · Mpair](levels/HS13/8616-Mpair/README.md) | 03:12.019 | 264 Hz | [固定视角 TAS](levels/HS13/8616-Mpair/HS13-8616-Mpair-264Hz-plus48.tas) · [安装和配置](levels/HS13/README.md) |

**HS13 相对 [8608 v18](levels/HS13/8608-v18/README.md) 快了 1006 个有效帧，约 3.81 秒。** 其中第三节贡献 568 帧，第四节贡献 289 帧。实机回放用了 Player 0.3.9、官方 BML+ 0.3.14 和 TASSupport R3。不同配置下的七次实测都得到 8616，末段的球轨迹有差别。

## 学习路线优化

1. [从输入到成品](docs/method.md) 给出窗口搜索的伪代码，讲怎样保留不同纸球姿态、用短按控制接触点、比较局部得失。
2. [纸球算法实验](levels/HS13/research/paper.md) 从一个反例讲起。直接加入四元数提升很小，预测下一次碰撞有用得多。附分组测试与八个种子的实测结果。
3. [HS13 五节复盘](levels/HS13/research/README.md) 把关键走法和实际帧数对应起来。另存的 [TW3 前缀](levels/HS13/research/TW3/README.md) 到第五节变木球时比 8616 早 187 个有效帧，未包含螺旋和结算。
4. [回放和输入规律](docs/replay.md) 解释 264 与 240 Hz、ESC、换向、BML+ 版本和随机分叉。[控制实验](levels/HS13/research/input-checks.md) 保留了复测方法。

## 先在本地看看哪里还会亏帧

在仓库根目录用 Python 3.11 或更高版本执行。下面两步只用标准库和随仓库保存的轨迹。

```powershell
python tools/verify.py --package
python tools/gaps.py levels/HS13/8608-v18 levels/HS13/8616-Mpair
```

第二条命令会列出新版虽然总体领先、局部却多用时间的区间。例如新版从约 6395 到 7907 帧，比旧线的对应区间多用约 23 帧。先检查两端速度、收集和后续落点，再决定是否重做。

如需复播物理，按[构建说明](engine/README.md)准备固定提交 `b469c60` 的 [Rust 模拟器修改版](https://github.com/hzyhhzy/ballance-tas/tree/codex/bml-0314-replay)。[bzy 原仓库](https://github.com/bzy-nya/ballance-tas) 和[修改版 TAS 插件](https://github.com/hzyhhzy/BallanceMods/tree/codex/tas-stable-playback/TASSupport) 分别提供上游实现和游戏端回放代码。

```powershell
python tools/replay.py levels/HS13/8616-Mpair
```

## 存档和复用

- [新增关卡与文件格式](docs/layout.md) 说明如何沿用通用工具、选择比较截面和保存证据。
- [v18 交接练习](levels/HS13/research/handoff/README.md) 可重做当时的搜索窗口，含父代、种子和参数。[历史半程输入](levels/HS13/research/partials/README.md) 仍可下载。
- 此次整理保留新版成绩、前缀、诊断代码和实验数据。没有打包训练缓存、整套实验搜索环境、游戏资源、视频或预编译程序。

## 许可证

本仓库的原创代码、TAS 输入、研究数据和文档采用 [MIT 许可证](LICENSE)。[模拟器补丁](engine/README.md)中的 MIT 授权仅覆盖本项目的原创改动。上游代码、游戏资源及其他第三方内容的权利归各自权利人所有。
