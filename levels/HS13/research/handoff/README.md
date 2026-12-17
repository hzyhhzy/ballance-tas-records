# 恢复 v18 时期的 HS13 搜索

这套配方重建的是 v18 之后第一轮实验的候选池。学习后来的姿态评分和长窗口搜索可看[纸球算法](../paper.md)，新入口见 [TW3](../TW3/README.md)。

**原主线停在第二节开头。** 新开局已经从盘底触发 CP1。上一个完整窗口为 `vahie1`，首选候选 `vahie10` 已保存。下一个窗口 `vahie2` 在归档前尚未完成。恢复时无需手动整理种子，也不需要原作者的游戏目录或旧快照。

需要了解 `vahie2` 的搜索范围、评分和候选保留方式，可看[对应的历史窗口实例](https://github.com/hzyhhzy/ballance-tas-records/blob/3a302f3ffb093293ebe6aa256cf2f373a9f53e28/docs/method.md)。第一次处理不同帧率、奇数长度暂停或转向时，先看[输入与回放说明](../../../../docs/replay.md)。

## 最短操作

从仓库根目录执行。只想试试能不能读出进度，可先运行这三行，不需要安装模拟器。

```powershell
$run = 'levels/HS13/research/handoff/resume.py'
python $run list
python $run s2-main --prepare-only
```

准备好[固定版本的模拟器](../../../../engine/README.md)后，先核验历史窗口，再按需运行后续步骤。

```powershell
python $run prove --threads 2
python $run s2-main --threads 2 --steps 1
```

- `prove` 从 `vahie00` 及其候选重做 `vahie1`。默认目录为 `work/HS13/prove/`，不会改变主线进度。成功信息为 `OK. Historical window vahie1 produced exactly the saved input stream.`。对已有成功目录再次运行，只会复核现有输出。想重新计算可加 `--work work/HS13/proof-2`。
- 第二条命令才会继续新路线。初次启动时自动装入 `vahie10` 和候选，预期显示 `Cursor 2`、`vahie10 -> vahie2`。完成一个窗口后进度变为 3。重复同一命令，每次再跑一个窗口。
- 省略 `--steps` 会跑到本任务的末尾。`s2-main` 默认的 7 个窗口只到第一颗分数球与命球。加 `--to-cp2` 会按实测位置、拾取帧及上一段结果扩展后续第二节窗口，目标是带 4 命、至少 3110 能量完成第二盘。扩展部分是待完成的工作，尚未从新前缀跑通。后续各节仍需分别接续。
- `--threads` 控制单个普通窗口的仿真线程，默认 2，可选 1 至 24。同机并行时自行合计已有任务，原实验环境纯仿真总上限 24，全部任务总内存上限 64 GB。不要同时写同一个任务目录。
- 如需另起尝试，可指定空的 `--work` 目录。`--start 0` 从任务开头重做，`--seed-offset` 为后续窗口的启动随机种子加偏移。少数历史脚本还会读取自身参数中的固定随机种子。对比结果以保存的按键和轨迹为准。

## 工作目录

以 `work/HS13/s2-main/` 为例。

| 文件 | 用途 |
| --- | --- |
| `state.json` | 记录窗口、下一游标、已完成输出摘要和第二节的偏移量。`next` 从 0 开始。脚本在完整窗口结束后更新 |
| `pool/` | 原始长输入、参考输入、候选和评估表。`vahie1.json` 对应一组结果，`vahie10.tas` 是该组第 0 名 |
| `002-vahie2.log` 等 | 每个窗口的参数、得分和终端输出。调参或定位失败先看末尾 |

中断后保留整个工作目录，用同一任务名、`--work` 和需要的扩展参数重启。上次没跑完的窗口会从最近一次保存的完整父代重做。当前进度粒度是窗口，未保存中间代的随机数生成器状态。要换机器，复制工作目录并在新机器准备同版本模拟器即可。

**短片与搜索种子有不同用途。** [partials](../partials/README.md) 下的每个文件都截在已知范围，适合观看和核对。`pool/` 的同名文件保留了可修改的占位尾段，有的尾段来自另一条路线。不能用长文件的最后一帧判断成绩，也不要直接拼接两个前缀。修改上游输入后，求解器会从头运行种子到分支帧，重新构建接触、道具和机关状态。

## 从旧对照重做一个已知结果

```powershell
python $run close-cp1 --threads 2
python tools/replay.py work/HS13/close-cp1/pool/vahCP1.tas --through 7639 --output work/cp1-check.csv
python tools/compare.py levels/HS13/8608-v18 work/HS13/close-cp1/pool/vahCP1.tas work/cp1-check.csv
```

原始长输入 `vahCP1.tas` 为 59,698 帧，SHA-256 为 `22515c188f0a3efaa7438e94441883cc644ea56030d4f5bc7cb3d2d28fa1a338`。存档的观看版本只保留 7,640 帧。复测时应在 7628 完成第一盘，2050 能量、3 命。若需要核对两个加载器版本的差异，可参考[通用对照示例](../../../../docs/layout.md)。

## 可恢复的任务

下面的进度按每条任务默认游标计算。例如 0 / 1 表示从头重放该实验，可能已有历史结果。每个任务都从各自的已存输入开始。先跑一条再启动另一条，不会自动把新结果传给第二条。需要手动迁移时，先在新的 `--work` 目录 `--prepare-only`，核对下表的默认输入名，在副本里换成你的长前缀，再根据实际过点时间调整这个副本的 `state.json` 中尚未执行的 `steps`。保留同一前缀的父代，异前缀只能借用后续按键。

| 任务 | 节 | 已完成 / 总窗口 | 默认读入 | 下一个输出 | 用途 |
| --- | ---: | ---: | --- | --- | --- |
| [contact-a](recipes/contact-a.json) | 1 | 4 / 9 | vcaArc30 | vcaArc4 | 撞沿二次弹起，接到第四颗分数球之后 |
| [contact-b](recipes/contact-b.json) | 1 | 1 / 9 | vccArc00 | vccArc1 | 从碰撞角度 B 的未完成窗口重试 |
| [fan-a](recipes/fan-a.json) | 1 | 0 / 7 | vabpt80 | vabDh0 | 风扇出口 A 尝试盘底触发 |
| [fan-b](recipes/fan-b.json) | 1 | 1 / 6 | vacDh00 | vacDh1 | 风扇出口 B 恢复盘底入射 |
| [fan-c](recipes/fan-c.json) | 1 | 0 / 7 | uykpt80 | uykDh0 | 风扇出口 C 尝试盘底触发 |
| [close-cp1](recipes/close-cp1.json) | 1 | 0 / 1 | vaelLow0 | vahCP1 | 重放盘底的暂停筛选，复现已存档的 vahCP1 |
| [s2-main](recipes/s2-main.json) | 2 | 2 / 7 | vahie10 | vahie2 | 从 vahie10 重启第三个窗口，接第二节首分和命球 |
| [s2-alt](recipes/s2-alt.json) | 2 | 1 / 7 | vaiie00 | vaiie1 | 152 帧暂停，另一盘底出射角 |
| [s2-shift](recipes/s2-shift.json) | 2 | 1 / 7 | vajie00 | vajie1 | 150 帧暂停，偏移目标时刻 |
| [rim2](recipes/rim2.json) | 2 | 0 / 1 | sprintRTX516 | uhPass | 复现第二盘点侧沿实验 |
| [slope-in](recipes/slope-in.json) | 3 | 0 / 14 | uhPass0 | uzain3 | 旧前缀过第二盘后，接第三节长坡和变石 |
| [stone-box](recipes/stone-box.json) | 3 | 1 / 5 | uzcMove00 | uzcMove1 | 从 uzcMove00 继续推箱变纸 |
| [sack-out](recipes/sack-out.json) | 3 | 0 / 3 | spPass0 | spThin | 兼容线从沙袋后接长坡 |
| [slope-out](recipes/slope-out.json) | 3 | 0 / 13 | spSlopeB | spBend | 兼容线长坡末端接第三盘 |
| [rim3](recipes/rim3.json) | 3 | 0 / 1 | spbCP30 | ukPass | 兼容线第三盘点侧沿实验 |
| [rail-entry](recipes/rail-entry.json) | 4 | 0 / 14 | ukPass0 | uxFork | 兼容线从第三盘后接第四节首对分数球 |
| [pair-retry](recipes/pair-retry.json) | 4 | 0 / 1 | uzcTug0 | vcqTug | 缩短折返，尝试拿 B，历史结果未达标 |
| [rail-life](recipes/rail-life.json) | 4 | 0 / 4 | uxmTug0 | uxmlravrtDLip | 兼容前缀双分后接命球跳台 |
| [fast-life](recipes/fast-life.json) | 4 | 0 / 16 | uemTug0 | uemlravrtDLip | 旧前缀首对分数球后，接命球和跳台 |
| [after-life](recipes/after-life.json) | 4 | 0 / 1 | uenravhL30 | uenaArm2 | 旧前缀第四节出跳台后接旋转机关 |
| [reverse](recipes/reverse.json) | 5 | 0 / 1 | tuSpin70 | tut50822Close | 反向少落一圈的出射对照，已知总体慢 |
| [pace](recipes/pace.json) | 5 | 0 / 1 | tcFwd50 | tkSpan | 正常双圈，重放第二颗分前的螺旋搜索 |
| [spiral-a](recipes/spiral-a.json) | 5 | 0 / 1 | sprintRTX516 | vbaPath | 第一颗螺旋分同向落层，未接通 |
| [spiral-b](recipes/spiral-b.json) | 5 | 0 / 1 | sprintRTX516 | vbbPath | 第二颗螺旋分同向落层，未接通 |
| [coil-in](recipes/coil-in.json) | 5 | 0 / 6 | sprintRTX516 | tcFwd0 | 双圈入弯微调，作为 pace 的上游 |
| [finish](recipes/finish.json) | 5 | 0 / 18 | qqbLiftA | rtxEntryA | 还原 8608 的两圈螺旋到终点搜索窗口 |

## 参数和搜索过程

每个 `recipes/*.json` 有默认起点和有序的 `steps`。窗口记录原批次名、序号、随机种子、程序、源输入、目标名及完整的参数数组。多数来自历史任务表，`contact-a/b` 的后段、`fan-a/c`、`after-life` 含按当时模板重建的尝试参数。第二节的后续模板在 [sector2-windows.json](sector2-windows.json)，时序调整在 [sector2.py](sector2.py)。这些参数保留了当时的搜索方向，不能保证全部达到目标。归档试启动时，`after-life` 重建的窗口两端原为奇数帧，已整体后移一帧至 [35626, 36642)，以满足该脚本对成对输入的要求。这是待试窗口，没有改动历史种子。

- [step.py](solver/step.py) 在独立进程中运行单个窗口。[probe.py](solver/probe.py) 启动 Rust 工作进程并提交候选。候选只改按键，不直接修改球的坐标或速度。
- [warm264.py](solver/warm264.py) 和 [bare264.py](solver/bare264.py) 借用历史动作，平移短输入段、改变边界、加入相反方向的小脉冲。普通方向输入按 264 Hz 的有效样本成对调整。ESC 由专门的暂停搜索处理，保留输入原始帧号。
- [flatmode.py](solver/flatmode.py) 为部分脚本转换逻辑方向，写盘时恢复游戏按键。多数评分表按从优到劣排序，常见行包含代价、动作序列、命中标志、位置和速度。不同任务的附加字段见各自 `program`。`swapseg` 仅准备下一段按键，实际通过情况要看后续重放。
- 有些任务即使未命中也会保留最接近的尝试。脚本退出成功只表示产出了记录，核对分数事件、命球、后续出速和命中标志后再决定是否沿用。`dualBridge516.py`、`quadHop516.py` 是旧兼容性研究代码，需自行提供对应种子、窗口和版本配置。它们不在默认任务表内。

## 手动还原全部历史输入

```powershell
python $run unpack --work work/HS13/all-inputs
```

需要空目录。普通接续不用做这步。完整还原得到 **1,827 个 TAS 文件和 32 份候选表**。

| 归档 | 内容 |
| --- | --- |
| [prefix-sources.zip](prefix-sources.zip) | 32 个未截断的原始搜索种子，对应 [半程输入索引](../partials/index.json) 里的 `source_sha256` |
| [donors.zip](donors.zip) | 44 个用于借动作的参考输入和上游种子，含 v18 的原工作名 `sprintRTX516` |
| [populations.zip](populations.zip) | 32 组评估表、共享基底和 1,751 个额外候选的按键差异。[archive.py](archive.py) 重建时核验每份差异输入的解压字节摘要 |

## 交接时做过的检查

已从固定版本源码与本仓库的补丁编译，完整重放 v18 的 59,548 帧和全部 32 份半程输入的 708,934 帧。26 条任务都在新工作目录核对了依赖、默认输入和参数，并用不执行模拟的测试替身运行到首个评价请求。单独重做的 `close-cp1` 得到相同长文件，`prove` 在不预放输出的目录中恢复了与历史 `vahie10` 相同的逐帧按键和时长。其余未完路线只保留恢复条件，未为归档继续搜索。
