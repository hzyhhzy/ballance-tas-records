# 210522 图 SR · 1:22.561

计时使用原版 Player 的 SR 读数。路线经过全部四个存盘点，按通关时间排序，不要求收齐分数球和生命球。264 Hz 固定视角输入，只用方向键，全程无暂停。冲线前未掉球。

## 实机分段

| 节 | 本节用时 | 累计用时 | 帧号 |
|---|---:|---:|---:|
| 1 | 0:13.121 | 0:13.121 | 4369 |
| 2 | 0:10.428 | 0:23.549 | 7122 |
| 3 | 0:17.170 | 0:40.720 | 11655 |
| 4 | 0:21.822 | 1:02.542 | 17416 |
| 5 | 0:20.019 | 1:22.561 | 22701 |

前四节以触发存盘点为准，第五节以最后一次计时增量为准。各栏分别四舍五入到毫秒。帧号从 0 开始。实机第 22699 帧冲线，第 22701 帧停表，结算日志为 82560.6015625 毫秒。第 24611 帧扣命，距停表已过 1910 帧，结算时有 4 命，SR 仍为 1:22.561。

## 回放

1. 使用独立的游戏副本，保留原始安装。环境为 Player 0.3.9、官方 BML+ 0.3.14 和 TASSupport-314-r3。把同一份 `210522图.Level.nmo` 放在该副本的 `3D Entities/Level/Level_03.NMO`。
2. 将 `SR210522-1m22s561-264Hz.tas` 复制到 `ModLoader/TASRecords/`。将本目录的 `TASSupport.cfg.example` 用作独立副本的 `ModLoader/Configs/TASSupport.cfg`。
3. 核对 AutoLoadLevel 为 3，LegacyMode、PlayThroughSettlement、Replay.Enabled、StableContacts、ResetPlayerForces 和 GuardPrecision 为 1，LosslessTurns264 为 0。重启该副本。测试只覆盖这一环境。

## 核验

实机与模拟器有 25,341 行可比记录。位置、速度、能量、命数和可读取的计时全部相同。实机开头 8 帧没有计时读数。最后一次结算回调不写入轨迹表，以 TASSupport 结算日志为准。静音独立桌面和 TrajectoryLogger 仅用于验证。

- 地图 SHA-256 为 `b810e0a6d9e14bcd8b67df00bd0a05f0965480adcab4c65b6ffba7b832dfbfff`。
- TAS SHA-256 为 `7d30e6cefdf331d3764b8aa582974fdf4e60c7c372904c26dedabb8378630e48`。
- TASSupport SHA-256 为 `b79b48139aac3a800708c85b7e96a66ec9065a65ba5b8f2ac59087e7a32e6207`。

[两项成绩与回放说明](../../README.md) · [实机分段](splits.csv) · [按键](input-runs.csv) · [路径点](waypoints.csv) · [逐帧轨迹](evidence/clock.csv.gz) · [复核数据](validation.json)
