# 构建无窗口模拟器

这一步只用于逐帧重放和继续搜索。下载成品在游戏里播放、查看 CSV、还原候选或执行离线校验都可以跳过。

## 先选对源码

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
