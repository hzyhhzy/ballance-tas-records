# v18 时期的未完成 TAS

当前收录的完整输入见[关卡页](../../README.md)。[TW3 变木球前缀](../TW3/README.md)和以下数据保留作接续练习。

这里有 32 个历史文件名，按正在研究的段落分目录，共 31 份不同的截断输入。所有文件都从第 0 帧开始，去掉了沿用其他路线的占位尾段。它们会在指定位置停止，不能按完整通关成绩使用。

**接着做历史主线**可先看 [vahie10.tas](s2/vahie10.tas)，最后一帧为 7881。实际搜索请用 [s2-main](../handoff/README.md)，它会自动恢复较长的原始种子和父代候选。不要用这里的短文件去覆盖工作目录中的同名长文件。历史别名 vaelCP1 和 vahCP1 保留了相同内容，便于追溯原脚本。

**看其他路线**可从 [uxmTug0](s4/uxmTug0.tas) 查看跨版本实验，或从 [uenravhL30](s4/uenravhL30.tas) 看旧前缀的双分、命球和跳台。要看螺旋反向少掉一圈，请选 [tut50822Close](s5/tut50822Close.tas)。

- 表中 R3 表示该前缀有原版 Player 0.3.9、官方 0.3.14、TASSupport R3 的实测摘要，共 12 份。模拟表示其余候选只在本次归档中核验了模拟轨迹。全部 32 份都经过重编译引擎重放。
- [index.json](index.json) 给出每个文件的哈希、帧数、暂停、原始种子、末状态和已有实测依据。每组帧号从 0 开始且包含末帧。[tails.csv](tails.csv) 列出了末帧、末帧前 64 和 128 帧以及末段事件。变球时速度可能缺失。
- 任务列给出相关窗口的参数，可以是生成这段输入的历史任务或后续任务。实际恢复时读取[交接表](../handoff/README.md)中指定的起点。未完成的窗口默认从最近完成的父代重新计算，临时最优仍留在这里。

## 第1节

| 输入 | 原始末帧 | 有效末帧 | 核验 | 对应任务 | 进度 |
| --- | ---: | ---: | --- | --- | --- |
| [umHi110](s1/umHi110.tas) | 3783 | 3783 | R3 | — | 开局变纸与第一颗分数球 |
| [vccArc10](s1/vccArc10.tas) | 4824 | 4824 | 模拟 | [contact-b](../handoff/recipes/contact-b.json) | 撞沿角度 B，仅留中途候选 |
| [vcaArc30](s1/vcaArc30.tas) | 4870 | 4870 | 模拟 | [contact-a](../handoff/recipes/contact-a.json) | 撞沿二次弹起，已完成第 4 小段 |
| [uxpUp70](s1/uxpUp70.tas) | 5105 | 5105 | R3 | — | 纸球撞沿后出弯，早期候选 |
| [uykpt80](s1/uykpt80.tas) | 7111 | 7111 | 模拟 | [fan-c](../handoff/recipes/fan-c.json) | 另一条撞沿出口接风扇 |
| [vabpt80](s1/vabpt80.tas) | 7127 | 7127 | 模拟 | [fan-a](../handoff/recipes/fan-a.json) | 风扇出口备选，未接盘底 |
| [uxpDh10](s1/uxpDh10.tas) | 7362 | 7362 | R3 | — | 第一节下坡，尚未进盘 |
| [vacDh10](s1/vacDh10.tas) | 7368 | 7368 | 模拟 | [fan-b](../handoff/recipes/fan-b.json) | 风扇备选，盘底入射仅留中途候选 |
| [vaelCP1](s1/vaelCP1.tas) | 7639 | 7489 | 模拟 | [close-cp1](../handoff/recipes/close-cp1.json) | 盘底筛选的旧名称，与 vahCP1 的输入逐字节相同 |
| [vagCP1](s1/vagCP1.tas) | 7639 | 7487 | 模拟 | [s2-alt](../handoff/recipes/s2-alt.json) | 新开局盘底备选，暂停 152 帧 |
| [vahCP1](s1/vahCP1.tas) | 7639 | 7489 | R3 | [s2-main](../handoff/recipes/s2-main.json) | 新开局接盘底，盘点有效帧 7478 |

## 第2节

| 输入 | 原始末帧 | 有效末帧 | 核验 | 对应任务 | 进度 |
| --- | ---: | ---: | --- | --- | --- |
| [vahie10](s2/vahie10.tas) | 7881 | 7731 | 模拟 | [s2-main](../handoff/recipes/s2-main.json) | 主线停下时最后完成的小段，下一段是 vahie2 |
| [vaiie10](s2/vaiie10.tas) | 7883 | 7731 | 模拟 | [s2-alt](../handoff/recipes/s2-alt.json) | 152 帧暂停线，本段只保存中间最优 |
| [vajie10](s2/vajie10.tas) | 7895 | 7745 | 模拟 | [s2-shift](../handoff/recipes/s2-shift.json) | 150 帧暂停线异时瞄准，本段只保存中间最优 |
| [uhPass0](s2/uhPass0.tas) | 12707 | 12401 | R3 | — | 第二节结束走侧沿，旧前缀 |

## 第3节

| 输入 | 原始末帧 | 有效末帧 | 核验 | 对应任务 | 进度 |
| --- | ---: | ---: | --- | --- | --- |
| [uzcRock0](s3/uzcRock0.tas) | 20404 | 20098 | 模拟 | [stone-box](../handoff/recipes/stone-box.json) | 侧沿旧前缀，完成变石 |
| [uzcMove10](s3/uzcMove10.tas) | 21556 | 21250 | 模拟 | [stone-box](../handoff/recipes/stone-box.json) | 推箱第二小段中途保留值，需继续优化 |
| [uzcMove00](s3/uzcMove00.tas) | 21583 | 21277 | 模拟 | [stone-box](../handoff/recipes/stone-box.json) | 石球推箱完成第一小段 |
| [spPass0](s3/spPass0.tas) | 29157 | 28589 | R3 | [sack-out](../handoff/recipes/sack-out.json) | 兼容实验，过沙袋区 |
| [spSlopeB](s3/spSlopeB.tas) | 31025 | 30457 | R3 | [slope-out](../handoff/recipes/slope-out.json) | 兼容实验，末段长坡 |
| [spbCP30](s3/spbCP30.tas) | 32915 | 32203 | 模拟 | [rim3](../handoff/recipes/rim3.json) | 兼容线过第三盘，尚未优化侧沿 |
| [twPass0](s3/twPass0.tas) | 33232 | 32524 | R3 | — | 旧前缀第三盘侧沿 |
| [ukPass0](s3/ukPass0.tas) | 33239 | 32527 | R3 | [rail-entry](../handoff/recipes/rail-entry.json) | 兼容前缀过第三盘侧沿 |

## 第4节

| 输入 | 原始末帧 | 有效末帧 | 核验 | 对应任务 | 进度 |
| --- | ---: | ---: | --- | --- | --- |
| [uemTug0](s4/uemTug0.tas) | 34229 | 33521 | R3 | [fast-life](../handoff/recipes/fast-life.json) | 旧前缀早折返，已收 A、B |
| [uzcTug0](s4/uzcTug0.tas) | 34260 | 33548 | 模拟 | [pair-retry](../handoff/recipes/pair-retry.json) | 短折返缺 B，保留作对照 |
| [vcqTug0](s4/vcqTug0.tas) | 34266 | 33554 | 模拟 | [pair-retry](../handoff/recipes/pair-retry.json) | 短折返局部重试，仍缺 B |
| [uxmTug0](s4/uxmTug0.tas) | 34276 | 33564 | R3 | [rail-life](../handoff/recipes/rail-life.json) | 兼容前缀已收第四节 A、B |
| [uenravhL30](s4/uenravhL30.tas) | 35665 | 34957 | R3 | [after-life](../handoff/recipes/after-life.json) | 旧前缀双分接命球，已出跳台 |

## 第5节

| 输入 | 原始末帧 | 有效末帧 | 核验 | 对应任务 | 进度 |
| --- | ---: | ---: | --- | --- | --- |
| [vbaPath0](s5/vbaPath0.tas) | 50633 | 49773 | 模拟 | [spiral-a](../handoff/recipes/spiral-a.json) | 第一颗螺旋分同向落层试验，未接通 |
| [tut50822Close](s5/tut50822Close.tas) | 51579 | 50719 | 模拟 | [reverse](../handoff/recipes/reverse.json) | 少掉一圈反向回收，可拿分但出射较慢 |
| [tkSpan](s5/tkSpan.tas) | 51819 | 50959 | 模拟 | [pace](../handoff/recipes/pace.json) | 正常双圈，第二颗螺旋分前的备选 |
| [vbbPath0](s5/vbbPath0.tas) | 52231 | 51371 | 模拟 | [spiral-b](../handoff/recipes/spiral-b.json) | 第二颗螺旋分同向落层试验，未接通 |
