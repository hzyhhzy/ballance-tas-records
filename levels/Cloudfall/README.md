# 巨型过山车图 v1

[下载完整地图](https://github.com/hzyhhzy/ballance-tas-records/releases/download/cloudfall-v1/HighTide_TowerFull.nmo) · [关卡截图](https://github.com/hzyhhzy/ballance-tas-records/releases/tag/cloudfall-v1) · [SR 输入](SR/4m47s928/SRCloudfall-4m47s928-264Hz.tas) · [分段与轨迹](SR/4m47s928/README.md)

这张自制图有四节。前两节沿连续回环、双轨和侧立弯加速，第三节从错落的木板和棋子跳向漏斗，最后一节从塔底向上爬。石球的线性和旋转阻尼均为默认的三分之一。入塔前再过一次石球变球器，地图赋予的双倍动力才会生效。登顶时先靠纸球沿风扇阵上升，再变木球到高空观景台。

**SR 4:47.928** · 264 Hz · 三次盘点 · 零死亡

这条路线在空中触发第一盘，直接向下俯冲，5.284 秒后就触发第二盘。想看完整的第二节回环，可以用同一份地图手动游玩。

## 怎样回放

1. 准备独立的 Windows 游戏副本。验证环境为 Player 0.3.9、官方 BML+ 0.3.14 和 [TASSupport R3](https://github.com/hzyhhzy/BallanceMods/tree/0758469/TASSupport) 单插件。先关闭该副本。
2. 在上方下载完整地图，将 `HighTide_TowerFull.nmo` 放到副本的 `3D Entities/Level/Level_03.NMO`。这里使用第 3 关槽位。GitHub 自动生成的 Source code 压缩包不含地图。
3. 将 [SRCloudfall-4m47s928-264Hz.tas](SR/4m47s928/SRCloudfall-4m47s928-264Hz.tas) 放入 `ModLoader/TASRecords/`，保留文件名。将 [配置样例](SR/4m47s928/TASSupport.cfg.example) 另存为 `ModLoader/Configs/TASSupport.cfg`。
4. 运行 `Bin/Player.exe`。插件会自动载入第 3 关并接管输入，正常绘制直到结算。配置已开启接触排序、施力清理和精度保护，关闭无损换向。结算时 `ModLoader/ModLoader.log` 中应出现 `TAS settled at 287928.031 ms`。

## 怎样核对

- 完整地图 SHA-256 为 `341e3640823a5efeee2799a431074529a856cd3fe2dc42800b7691f04370b16e`。请勿替换成单节练习版或死亡区可见版。
- 在本仓库根目录运行 `python tools/verify.py --package` 可离线核对输入、事件、成绩和归档文件。校验无需另下载地图。
- 需要从头模拟时，按 [模拟器主分支的 Cloudfall 文档](https://github.com/hzyhhzy/ballance-tas/blob/main/docs/cloudfall-sr.md) 转换地图并运行 `map_clock`。文档中的 `input.tas` 指向本记录的输入文件。回放时保持第 3 关、R3 和 264 Hz 设置。原始存档来自 cf11，具体构建和物理数据摘要见[验证记录](SR/4m47s928/validation.json)。

[返回成绩索引](../../README.md)
