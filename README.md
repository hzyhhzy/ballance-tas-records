# Ballance TAS Records

Ballance 的 TAS 输入、实机成绩和路线研究。每条正式成绩附按键、路径点、分段和逐帧轨迹。[历史索引](index.json) 保留同关的旧记录及其复查材料。

| 关卡 | 收录成绩 | SR 停表 | 帧率 | 回放 |
| --- | ---: | ---: | ---: | --- |
| [HS13](levels/HS13/README.md) | [8619 · JWH](levels/HS13/8619-JWH/README.md) | 03:10.530 | 264 Hz | [下载固定视角 TAS](levels/HS13/8619-JWH/HS13-8619-JWH-264Hz-plus48.tas) · [安装与配置](levels/HS13/README.md) |
| [210522 图 · HS](levels/210522/README.md) | [8111 分](levels/210522/HS/8111/README.md) | 01:54.303 | 264 Hz | [下载固定视角 TAS](levels/210522/HS/8111/HS210522-8111-264Hz.tas) · [安装与配置](levels/210522/README.md#怎样回放) |
| [210522 图 · SR](levels/210522/README.md) | [1:22.561](levels/210522/SR/1m22s561/README.md) | 01:22.561 | 264 Hz | [下载固定视角 TAS](levels/210522/SR/1m22s561/SR210522-1m22s561-264Hz.tas) · [安装与配置](levels/210522/README.md#怎样回放) |
| [巨型过山车图 v1 · SR](levels/Cloudfall/README.md) | [4:47.928](levels/Cloudfall/SR/4m47s928/README.md) | 04:47.928 | 264 Hz | [下载固定视角 TAS](levels/Cloudfall/SR/4m47s928/SRCloudfall-4m47s928-264Hz.tas) · [地图与截图](https://github.com/hzyhhzy/ballance-tas-records/releases/tag/cloudfall-v1) · [安装与配置](levels/Cloudfall/README.md#怎样回放) |

210522 图为自制关卡。HS 扣除第 3 关的 300 分奖励。SR 以停表时间为准，冲线后掉命未影响计时。

**HS13 收齐 25 颗分数球和 3 颗命球，结算 6119 能量、6 命。** 相对 [8616 Mpair](levels/HS13/8616-Mpair/README.md) 节省 393 个有效帧，约 1.49 秒。相对 [8608 v18](levels/HS13/8608-v18/README.md) 节省 1399 帧，约 5.30 秒。Player 0.3.9 下，官方 BML+ 0.3.14 配 TASSupport R3、VirtualCK PR 测试组合及 0.3.4 配 CK 排序均在第 52045 帧触发终点。关闭稳定措施的详情见[实机对照](levels/HS13/README.md)。

## 学习路线优化

- [HS13 五节复盘](levels/HS13/research/README.md) 从过盘点看各节净收益，再把每节拆到关键碰撞和拾取。
- [两岸波浪板、木球螺旋和吊桥](levels/HS13/research/sections/README.md) 用短样例演示怎样比较走法不同的路线。两条线到同一圈几乎同时，为什么终点差了 9 帧？
- [纸球的接触预测](levels/HS13/research/paper.md) 比较原始姿态、支点和下一次碰撞特征。含真实测试数据和八组成对随机种子。
- [从输入到成品](docs/method.md) 给出窗口搜索伪代码、细小按键扰动、保留多个父代和识别局部损失的方法。
- [回放原理](docs/replay.md) 解释 264 Hz、施力帧、ESC、换向、BML+ 差异和随机分叉。附[控制实验](levels/HS13/research/input-checks.md)。

## 本地复算

在仓库根目录执行。以下命令只用 Python 3.11 或更高版本的标准库。

```powershell
python tools/verify.py --package
python levels/HS13/research/sections/sections.py
python levels/HS13/research/sections/sections.py --jwh
python tools/gaps.py levels/HS13/8616-Mpair levels/HS13/8619-JWH
```

第一条校验文件、输入、过面和实机摘要。中间两条分别比较换岸走法和最后一段的接续。最后一条列出整体更快、局部却比旧线多用时间的候选区间。只看一处过面时间，容易错过出速差异。

要从开局重新模拟物理，请看[构建说明](engine/README.md)。HS13 8619 的轨迹用独立的 `--hull-psi` 选项复查。旧记录及历史搜索练习继续用原构建。[模拟器上游](https://github.com/bzy-nya/ballance-tas)、[调整后的模拟器](https://github.com/hzyhhzy/ballance-tas/tree/codex/bml-0314-replay)和[游戏端 TAS 插件](https://github.com/hzyhhzy/BallanceMods/tree/codex/tas-stable-playback/TASSupport)分别维护。

## 存档和复用

- [新增关卡与文件格式](docs/layout.md) 说明怎样选择截面和保存证据。
- [v18 交接练习](levels/HS13/research/handoff/README.md) 包含父代、种子和参数，可重做历史窗口。另有[旧半程输入](levels/HS13/research/partials/README.md)和 [TW3 变木球前缀](levels/HS13/research/TW3/README.md)。
- 本仓库没有打包训练缓存、整套实验搜索环境、游戏资源、视频或预编译程序。

[第 13 关穿模 SR](levels/SR13/showcase-WaveBox/README.md) 仅供娱乐。

## 许可证

本仓库的原创代码、TAS 输入、研究数据和文档采用 [MIT 许可证](LICENSE)。[模拟器补丁](engine/README.md)中的 MIT 授权仅覆盖本项目的原创改动。上游代码、游戏资源及其他第三方内容的权利归各自权利人所有。
