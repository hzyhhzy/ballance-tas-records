# Ballance TAS Records

这里保存 Ballance 的 TAS 输入、实机成绩、对照轨迹和可以接着做的实验。每个成绩有独立目录。只想回放时，下载表里的 `.tas` 即可，所需插件和设置见对应关卡。

| 关卡 | 成绩 | SR 停表 | 帧率 | 标准环境 | 下载 |
| --- | ---: | ---: | ---: | --- | --- |
| [HS13](levels/HS13/README.md) | [8608](levels/HS13/8608-v18/README.md) | 03:15.830 | 264 Hz | Player 0.3.9、BML+ 0.3.14、TASSupport R3 | [v18 固定视角](levels/HS13/8608-v18/HS13-8608-264Hz-v18.tas) |

## 工具和经验

- [修改版 TASSupport](https://github.com/hzyhhzy/BallanceMods/tree/codex/tas-stable-playback/TASSupport) · [修改版 Rust 模拟器](https://github.com/hzyhhzy/ballance-tas/tree/codex/bml-0314-replay) · [bzy 原仓库](https://github.com/bzy-nya/ballance-tas)。复现搜索时请按[构建说明](engine/README.md)使用固定提交 `b469c60`。
- [回放常见问题](docs/replay.md) 讲 264 与 240 Hz 的采样规律、ESC、换视角、版本选择和分叉排查。
- [路线优化方法](docs/method.md) 讲怎样选对照点、设计局部目标、调输入、接前缀和验收成绩。[HS13 输入实验](levels/HS13/research/input-checks.md) 可直接复测。

## 从哪里开始

- [在游戏中看 8608](levels/HS13/README.md) 可查配置、计分和兼容性。标准环境已经实机结算。v18 不能直接在 0.3.4 通关。
- [浏览未完成的路线](levels/HS13/research/partials/README.md) 可直接下载任一段，从本关开头播放到已保存的位置。
- [复现并继续搜索](levels/HS13/research/handoff/README.md) 提供历史候选、每段参数、随机种子和进度。新开局主线停在第二节 `vahie10`，下一窗口为 `vahie2`。
- [路线研究笔记](levels/HS13/research/README.md) 记录已测的捷径、仍可提升的区间、对照方法和失败样本。
- [仓库约定](docs/layout.md) 说明通用格式、脚本和新增关卡的做法。全部已完成成绩列在 [index.json](index.json)。

## 快速校验

在仓库根目录打开终端。读取和还原存档只需 Python 3.11 或更高版本的标准库。

```powershell
python tools/verify.py --package
python levels/HS13/research/handoff/resume.py list
```

如需重放物理或继续搜索，先按[构建说明](engine/README.md)准备版本锁定的模拟器。以下命令分别核验 8608 和重做一个已完成的小段，均不会启动游戏。

```powershell
python tools/replay.py levels/HS13/8608-v18
python levels/HS13/research/handoff/resume.py prove --threads 2
```

仓库没有附带游戏、运行资源、编译缓存、原始大日志、视频或预编译程序。过程文件默认放在 `work/`，可以单独备份。这里的测试记录来自特定的游戏与模拟器版本，其他版本需要复核。

## 许可证

本仓库的原创代码、TAS 输入、研究数据和文档采用 [MIT 许可证](LICENSE)。

[模拟器补丁](engine/README.md)中的 MIT 授权仅覆盖本项目的原创改动。上游代码、游戏资源及其他第三方内容的权利归各自权利人所有，请另行核对其授权。
