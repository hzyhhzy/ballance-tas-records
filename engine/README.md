# 构建无窗口模拟器

这一步只用于逐帧重放和继续搜索。下载成品在游戏里播放、查看 CSV、还原候选或执行离线校验都可以跳过。

## 先看记录里的物理版本

| 用途 | 所需环境 |
| --- | --- |
| 实机核分 | [游戏和插件配置](../levels/HS13/README.md)，无需 Rust |
| 复算按键、过面和螺旋角度 | Python 标准库和收录数据。`python tools/verify.py` 离线核对，不模拟物理 |
| 8608 v18、8616 Mpair、TW3 和 v18 接续练习 | 本页下方的固定提交和 [build.py](build.py)，对应默认配置 `legacy` |
| [8619 JWH](../levels/HS13/8619-JWH/README.md) | `b469c60` 加 `--hull-psi` 单项修正。默认输出 `work/psi` |

### 复现 JWH 的单项修正

`psi-1217` 是生成本次逐帧轨迹的研究构建。它有三项修正。对 JWH 这份固定输入，在公开基线上只加 `hull-psi` 已经能对上 58121 行。无需安装额外的游戏端补丁。

先按下方步骤准备 `work/upstream` 的固定提交和资源。然后从仓库根目录执行。

```powershell
python engine/build.py --source work/upstream --hull-psi --jobs 2
$j = 'levels/HS13/8619-JWH'
python tools/replay.py $j
python tools/replay.py $j --version 0.3.4 --against "$j/evidence/clock.csv.gz" --ignore-sr
python tools/verify.py --psi-engine work/psi
```

构建过程在独立的 `work/psi` 目录进行，保留 `work/engine` 的旧物理。在 `ballance-physics/src/world/proximity.rs` 内，向 `queries.convex_lifecycle.update_terminal_for_pair` 传入真实的 `bulk_psi` 状态。构建脚本检查原始源码、目标调用唯一性和单行替换后的摘要。实际测试的 `hs13_clock.exe` 及源码哈希见[版本摘要](psi-1217.json)。自行构建的二进制可能因工具链和 CPU 不同而有不同的哈希，核对以逐行输出为准。

两条 `replay.py` 命令应各打印 `Matched 58121 rows`。0.3.14 逐列比较，跨版本比较 0.3.4 时仅忽略 `sr_api_ms`。另将两份导出的 CSV 各自与[同版本的原始摘要](../levels/HS13/8619-JWH/evidence/dual.json)比较，换行统一为 LF，保留表头和计时列，两版 SHA-256 均一致。第 52045 帧触发飞船，52048 帧停用计数器，58120 帧结算。若拿旧版默认构建直接测这条输入，两种配置也会得到 8619，却在第 51798 帧出现物理差异，第 52047 帧才冲线。

### 研究构建还有哪些改动

[版本摘要](psi-1217.json) 记录三份研究补丁和实验二进制的 SHA-256。原补丁和二进制没有随仓库分发。这里提供的单项修正用于复现 JWH，不包括另外两项批量搜索及极端碰撞处理。

| 修正 | 影响 | 排查办法 |
| --- | --- | --- |
| `clock-restore` | 两个分支碰撞预测时钟的编号和版本可相同，累计距离与预测值仍可能不同 | 把不同任务排在同一候选之前，比较批量恢复与从开局重放。更换构建后清空旧缓存 |
| `impact` | 极端密集碰撞中，限速与接触记录清理的时机会改变后续事件 | 保留首差附近的输入和碰撞序列。单纯增加事件上限不能修正产生异常的速度 |
| `hull-psi` | 物理步中途刷新接触可能过早改变接触状态和休眠计数，几节后才在吊桥显现 | 对照首次内部差异和首次可见差异。WSX 实验第三节第 27558 帧的刷新最终使旧构建的冲线早报了 4 帧 |

`python tools/verify.py --engine work/engine` 仅对旧构建对应的记录和历史接续启用物理复播。若已有兼容的独立构建，将程序放在该目录的 `bin/hs13_clock.exe`，资源放在同目录的 `assets/runtime/`。可另加 `--psi-engine work/psi` 复播对应的记录。未指定的那组仍会离线核对，输出逐条注明 `offline` 或 `engine matched`。只验一个成绩目录可用 `tools/replay.py` 的 `--engine` 显式指定。指定不同二进制会先收到提示，最终仍以完整 CSV 是否逐列一致为准。向工具直接提交单个 `.tas` 文件时没有目录元数据，需自行选择版本。

## 取得固定基线与构建旧记录的复播工具

[修改分支](https://github.com/hzyhhzy/ballance-tas/tree/codex/bml-0314-replay)和复现用的固定提交有差别。后续的 `34341cb` 已移除 `tools/search/src/bin/hs13_trace.rs` 等导出工具。本次构建依赖这些源文件，务必执行下方的 `checkout --detach`。[回放兼容说明](../docs/replay.md)列出了游戏插件和模拟器的对应关系。

## 已验证的组合

- Windows x64、Git、Python 3.13.5、Rust 1.100.1，目标 `x86_64-pc-windows-msvc`，Visual Studio C++ 链接器和 Windows SDK。Python 脚本使用 3.11 及以上版本。请勿用 `python -O`，早期脚本有运行时断言。
- [hzyhhzy/ballance-tas 固定版本](https://github.com/hzyhhzy/ballance-tas/tree/b469c6027830f387ccf6b3ba42b010d4fba1c4c2)，源自 [bzy-nya/ballance-tas](https://github.com/bzy-nya/ballance-tas)。[lock.json](lock.json) 记录 329 份源文件的 LF 归一化哈希、3 份资源包和补丁后的哈希。
- `x87-native,physics-trace`，Cargo 的 `perf` 配置。目标是复现当时的浮点结果，其他平台和工具链尚未验证。首次构建需要可获取 Rust 依赖，已有 Cargo 缓存时可加 `--offline`。

## 在仓库根目录操作

已有对应版本的源码和运行资源时，直接给 `--source` 指定源码根目录即可。以下命令在新的工作目录中取用锁定版本。

```powershell
git clone --filter=blob:none --no-checkout --branch codex/bml-0314-replay https://github.com/hzyhhzy/ballance-tas.git work/upstream
git -C work/upstream sparse-checkout init --cone
git -C work/upstream sparse-checkout set assets/runtime ballance-client ballance-core ballance-physics ballance-player ballance-runtime ballance-tas tools virtools-runtime
git -C work/upstream checkout --detach b469c6027830f387ccf6b3ba42b010d4fba1c4c2
```

只复播 JWH 可回到上面的单项修正步骤。需要重跑历史记录或交接练习时，另行执行以下命令。

```powershell
python engine/build.py --source work/upstream --jobs 2
python tools/replay.py levels/HS13/8616-Mpair
python tools/replay.py levels/HS13/8608-v18
python levels/HS13/research/handoff/resume.py prove --threads 2
```

如资源另存，可加 `--assets 路径`。该目录下应有 `runtime/Level_13.pack`、`runtime/resource.pack` 和 `runtime/shared.pack`。版本不同、占位文件或哈希不一致时工具会停止。构建过程只写输出目录，不修改提供的原始源码。`--prepare-only` 只准备文件和校验补丁。

默认输出在 `work/engine/`。换盘时用 `--out` 选择空目录，后面的重放、验证、接续命令用 `--engine` 指向该目录，目录内应保留 `bin/` 和 `assets/`。首次构建的磁盘开销主要是源码、运行资源和 Rust 的 `target/`，不计入成绩仓库体积。

## 各组件

| 文件 | 用途 |
| --- | --- |
| [route.patch](route.patch) | 在独立副本内生成 `relay38` 批量分支模拟程序、`hs13_clock` 逐帧导出程序和 `cached` 对照程序 |
| [order.patch](order.patch) | 可选的接触顺序实验。构建时加 `--order` 会额外生成 `order`。仅供研究，不能代表无稳定措施时的全部可能次序 |
| [build.py](build.py) | 组装并验证源码、构建、输出程序哈希。已有输出不符时请指定一个新目录 |
| [replay.py](../tools/replay.py) | 默认 `BALLANCE_BML_VERSION=0.3.14`、`BALLANCE_RELEASE_HELD_FORCES=1`、`BALLANCE_LOSSLESS_TURN=0`。`--version 0.3.4` 同时关闭旧力清理，供兼容性对照 |

完成后，Mpair 分析版应显示 `Matched 58532 rows`，v18 应显示 `Matched 59548 rows`。本构建用于重放、轨迹比较和 v18 的历史搜索窗口，不含新版研究时的全部实验程序。重跑历史窗口时，`prove` 用 `vahie00` 恢复候选，工作目录中不预放答案。它将生成的输入与存档的 `vahie10` 解压后逐字节对照。重放轨迹正确但搜索复现不同，先查 Python 版本、随机种子、脚本、编译配置和窗口输入。请保留历史文件，在新工作目录试验。
