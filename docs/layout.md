# 记录和交接约定

[回放、帧率和版本兼容](replay.md) · [路线优化方法](method.md) · [成绩索引](../README.md)

## 新增一条记录

1. 在 `levels/<项目和关卡>/` 新建关卡目录。例如 `HS13` 表示第 13 关高分路线。关卡说明写明规则、游戏环境、插件、已知差异和查看方式。
2. 在关卡下为每个已验收的版本留一个目录，例如 `8616-Mpair/`。保存原始输入、`record.json`、分段、按键和参考轨迹。修订后新增版本，便于旧分析继续按哈希找到原件。
3. 将可公开复用的阶段成果列到根目录 [index.json](../index.json)，更新 [README](../README.md) 的索引。先在目标游戏环境核分。只有模拟结果时在研究区标明进度。
4. 各关的搜索程序、未完成输入、目标坐标和实验记录放在各自的 `research/` 内。`tools/` 只放可复用的格式、重放、对照和校验工具。不同关卡单独实现路线和评分。当前引擎清单只准备了第 13 关资源。
5. 分发前用 `python tools/verify.py` 验证。准备新分发版本时，在暂存好要分发的文件后运行 `python tools/manifest.py` 重新生成清单，再单独暂存 `SHA256SUMS`。`--package` 会检查清单上的所有原始文件，包括说明文档。修改过的研究副本可直接省略该参数。

## 数据的意义

- [巨型过山车图 v1](../levels/Cloudfall/README.md) 的地图随 GitHub Release 单独分发。记录中的 `clock_profile` 为 `cloudfall-cf11`，对应生成轨迹的模拟器构建。独立的 [Cloudfall 回放工具](https://github.com/hzyhhzy/ballance-tas/blob/main/docs/cloudfall-sr.md) 可以从地图和游戏资源重新生成物理数据。

- [210522 图](../levels/210522/README.md) 的两种项目共用一张自制图。`map` 与 `map_sha256` 标识地图，`level` 是实机使用的关卡槽位。HS 的 `score` 已从 `slot_score` 扣除 `slot_bonus`，SR 用 `sr_ms` 排名。`custom-c15` 的轨迹仅做离线校验。

- `clock_profile` 标识用于生成 `evidence/clock.csv.gz` 的物理构建。省略时按旧基线 `legacy` 处理。更换构建后，从开局重新生成轨迹与存档，分开记录模拟器的计算结果和实机回放结果。[版本和核验命令](../engine/README.md) 明确了各组可复现的范围。
- `record.json` 是成绩元数据，`frames` 是 `tas` 指定的完整输入数。JWH 的单个 TAS 含 `trailing_neutral_frames` 帧结算后空输入。`tools/replay.py` 接收成绩目录时默认只重放 `trace_frames` 帧，包含结算帧。旧记录未设置该值时按 `frames` 处理。Mpair 单独提供了回放版，另列 `playback_tas`、`playback_frames` 和 `playback_sha256`。帧号从 0 开始。`finish` 是触发终点的帧，`sr_ms` 是最终 SR 毫秒数，`settlement_frame` 是实际结算。总输入还包含开场、暂停和结算过程。
- `esc_pairs` 记录每组按下 ESC 的两个起点。有效帧号等于原始帧号减去此前所有暂停区间的长度，区间含起点、不含终点。有效帧号用于路线比较。游戏自身的计时和结算以实机记录为准。
- `input-runs.csv` 的每段含 `begin`、不含 `end_exclusive`。本批旧格式文件先存四字节小端解压长度，再存 zlib 数据。每帧为一个 float32 毫秒数和一个 uint32 按键掩码。上、下、左、右、Shift、空格、Q、Esc、回车对应 1、2、4、8、16、32、64、128、256。多个按键按位或合并。
- `waypoints.csv` 给出已运行的球在标记帧上的读数。`next_input` 是这一帧之后的第一个输入下标。`x,y,z` 是位置，`vx,vy,vz` 是速度，`wx,wy,wz` 来自实机的角速度列，具体坐标约定见[纸球接触预测](../levels/HS13/research/paper.md)，`m00…m22` 是姿态矩阵。无读数时留空。还原物理需要同一环境从第 0 帧运行前缀，场景还有机关、碰撞顺序和计时状态。
- `evidence/clock.csv.gz` 是模拟器按帧导出的 CSV，按 LF 计算摘要。`scene_*` 为场景位置，`core_*` 为物理核心位置。比较轨迹时沿用同一组坐标。`NaN` 可能出现在没有活动球的帧。实机对照保留独立的版本、文件哈希和差异摘要。

## 常用命令

```powershell
python tools/tas.py levels/HS13/8616-Mpair/HS13-8616-Mpair-264Hz.tas
python tools/gaps.py levels/HS13/8608-v18 levels/HS13/8616-Mpair
python tools/verify.py
```

使用 [移动截面对照](method.md) 可以先找大致区间。要复算已发布的每处过面时间，下面这条命令直接读两份存档，输出应与 [against-v18.csv](../levels/HS13/8616-Mpair/against-v18.csv) 一致。参考轨迹选旧版，窗口取自新版，以便同时覆盖两条线。

```powershell
$m = 'levels/HS13/8616-Mpair'
python tools/compare.py levels/HS13/8608-v18 "$m/HS13-8616-Mpair-264Hz.tas" "$m/evidence/clock.csv.gz" --gates "$m/gates.csv"
```

以下例子演示 v18 存档的截取和历史前缀比较。需要先[编译引擎](../engine/README.md)。脚本不覆盖既有的导出文件。`--through` 包括指定帧。截取时要保证 ESC 成对。

```powershell
$ref = 'levels/HS13/8608-v18'
$movie = 'levels/HS13/research/partials/s3/ukPass0.tas'
python tools/tas.py "$ref/HS13-8608-264Hz-v18.tas" --through 7654 --output work/cp1.tas
python tools/replay.py $movie --output work/uk.csv
python tools/compare.py $ref $movie work/uk.csv --output work/uk-crossings.csv
python tools/replay.py $movie --version 0.3.4 --against work/uk.csv --ignore-sr
python tools/verify.py --engine work/engine
```

`compare.py` 的每一行是一处有方向的截面。`gates.csv` 指定轴、方向、数值和帧窗口。工具取窗口内首次朝指定方向通过的位置，按相邻两帧线性插值，跳过缺少物理读数或位置跳变超过 2 单位的区间。若同一窗口多次通过，检查 `crossings` 列。`gain_active` 为参考耗时减候选耗时，正值表示候选领先。区间收益取出口的领先量减入口的领先量。`reference_forward`、`candidate_forward` 是沿截面法向的有向速度，`speed` 是候选球的速度大小。大改线后要相应调整窗口，检查位置、速度、命数和得分条件。

`--ignore-sr` 仅忽略计时列。其他列有差异时 `replay.py` 在首个不一致帧报错。两条轨迹帧数不同或输入不同时，应选可比的截面，逐列一致检查只适用于同一份输入。
