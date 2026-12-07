# Changelog

<!-- version list -->

## v0.10.5 (2026-12-07)

### Bug Fixes

- 规范化录屏保留排除路径并代码化仓库不变式门禁 ([#16](https://github.com/yiminspace/scrcpy-viewer/pull/16),
  [`ddea1e7`](https://github.com/yiminspace/scrcpy-viewer/commit/ddea1e70bf18f387e97c7c7da0f29318aa1fb512))

### Continuous Integration

- Bump actions/checkout from 4 to 7 ([#3](https://github.com/yiminspace/scrcpy-viewer/pull/3),
  [`50b5fcd`](https://github.com/yiminspace/scrcpy-viewer/commit/50b5fcd9610bac40efc13a1fdffb19dcc80b1364))

- Bump actions/setup-python from 5 to 7 ([#2](https://github.com/yiminspace/scrcpy-viewer/pull/2),
  [`ac4fbb3`](https://github.com/yiminspace/scrcpy-viewer/commit/ac4fbb3ff8e61a3154a3855df77f4b00d23eec07))

- Bump actions/upload-artifact from 4 to 7
  ([#1](https://github.com/yiminspace/scrcpy-viewer/pull/1),
  [`d3396a8`](https://github.com/yiminspace/scrcpy-viewer/commit/d3396a813d0cc72c2f66eb23dd3177127052a68d))

- Bump python-semantic-release/python-semantic-release
  ([#15](https://github.com/yiminspace/scrcpy-viewer/pull/15),
  [`e7c564a`](https://github.com/yiminspace/scrcpy-viewer/commit/e7c564aff0b8cf21653b991d8a337d7f4ec69e1e))

- Bump python-semantic-release/python-semantic-release from 10.6.2 to 10.7.0
  ([#15](https://github.com/yiminspace/scrcpy-viewer/pull/15),
  [`e7c564a`](https://github.com/yiminspace/scrcpy-viewer/commit/e7c564aff0b8cf21653b991d8a337d7f4ec69e1e))


## v0.10.4 (2026-11-18)

### Bug Fixes

- 自动恢复无线 ADB 连接 ([#14](https://github.com/yiminspace/scrcpy-viewer/pull/14),
  [`794a602`](https://github.com/yiminspace/scrcpy-viewer/commit/794a602a24ab274c6671955f449f5ee32b35642e))


## v0.10.3 (2026-11-04)

### Bug Fixes

- 限制录屏保留两周并优化历史滚动 ([#13](https://github.com/yiminspace/scrcpy-viewer/pull/13),
  [`458b027`](https://github.com/yiminspace/scrcpy-viewer/commit/458b027369a38cdccee45f204936f7919f145be6))


## v0.10.2 (2026-10-30)

### Bug Fixes

- Handle padded wireless debugging log timestamps
  ([#12](https://github.com/yiminspace/scrcpy-viewer/pull/12),
  [`3e883b5`](https://github.com/yiminspace/scrcpy-viewer/commit/3e883b5ae7bd8cee666062deac4d96aa4e9fa5d8))

- 修复无线调试断网事件时间戳解析 ([#12](https://github.com/yiminspace/scrcpy-viewer/pull/12),
  [`3e883b5`](https://github.com/yiminspace/scrcpy-viewer/commit/3e883b5ae7bd8cee666062deac4d96aa4e9fa5d8))


## v0.10.1 (2026-10-28)

### Bug Fixes

- 声明跨队列录屏快照的 Sendable 契约 ([#11](https://github.com/yiminspace/scrcpy-viewer/pull/11),
  [`9340db8`](https://github.com/yiminspace/scrcpy-viewer/commit/9340db8a287136c109b47060f4dd8d71cce564a3))

### Performance Improvements

- 降低录屏历史滚动及实时显示的卡顿与内存积压 ([#11](https://github.com/yiminspace/scrcpy-viewer/pull/11),
  [`9340db8`](https://github.com/yiminspace/scrcpy-viewer/commit/9340db8a287136c109b47060f4dd8d71cce564a3))


## v0.10.0 (2026-10-19)

### Features

- 合并同一手机的 USB 与无线连接并支持连接切换 ([#10](https://github.com/yiminspace/scrcpy-viewer/pull/10),
  [`c876603`](https://github.com/yiminspace/scrcpy-viewer/commit/c87660308b0016783d367726d6351530d4877a45))


## v0.9.1 (2026-10-17)

### Bug Fixes

- Recover wireless debugging after network interruptions
  ([#9](https://github.com/yiminspace/scrcpy-viewer/pull/9),
  [`28c7ac5`](https://github.com/yiminspace/scrcpy-viewer/commit/28c7ac5cfffd3e5fd9b7031eb3e823392fad97a9))

- Wi-Fi 恢复后重新开启无线调试 ([#9](https://github.com/yiminspace/scrcpy-viewer/pull/9),
  [`28c7ac5`](https://github.com/yiminspace/scrcpy-viewer/commit/28c7ac5cfffd3e5fd9b7031eb3e823392fad97a9))


## v0.9.0 (2026-10-16)

### Features

- 按设备身份发现无线连接并支持停止和恢复重连 ([#8](https://github.com/yiminspace/scrcpy-viewer/pull/8),
  [`7115df6`](https://github.com/yiminspace/scrcpy-viewer/commit/7115df6e46f720b91f2fde389fe33b8313269e02))


## v0.8.0 (2026-10-16)

### Features

- Reconnect selected wireless devices with exponential backoff
  ([#7](https://github.com/yiminspace/scrcpy-viewer/pull/7),
  [`2bdd718`](https://github.com/yiminspace/scrcpy-viewer/commit/2bdd7188e430e90c9be5d5f9754783e302b1d0f5))

- 无线设备自动重连并采用指数退避 ([#7](https://github.com/yiminspace/scrcpy-viewer/pull/7),
  [`2bdd718`](https://github.com/yiminspace/scrcpy-viewer/commit/2bdd7188e430e90c9be5d5f9754783e302b1d0f5))


## v0.7.0 (2026-10-15)

### Features

- Group recording history by date ([#6](https://github.com/yiminspace/scrcpy-viewer/pull/6),
  [`d69073b`](https://github.com/yiminspace/scrcpy-viewer/commit/d69073b4d9d365eb3eeb9e58126cc60cb3a65aa3))

- 录屏历史按日期分组 ([#6](https://github.com/yiminspace/scrcpy-viewer/pull/6),
  [`d69073b`](https://github.com/yiminspace/scrcpy-viewer/commit/d69073b4d9d365eb3eeb9e58126cc60cb3a65aa3))


## v0.6.0 (2026-09-24)

### Features

- 完善多屏录制与历史管理 ([#5](https://github.com/yiminspace/scrcpy-viewer/pull/5),
  [`47769ce`](https://github.com/yiminspace/scrcpy-viewer/commit/47769ce187dc12ca3b1cc8ac2f9b3fdf1e8d0918))


## v0.5.0 (2026-09-24)

### Features

- 合并多屏画布并加入录屏与录像历史 ([#4](https://github.com/yiminspace/scrcpy-viewer/pull/4),
  [`a41045f`](https://github.com/yiminspace/scrcpy-viewer/commit/a41045fd681a3c23f1080ee826325a04f52a241e))


## Unreleased

- Add a hover-revealed per-recording trash button with a confirmation dialog, defaulting to Cancel, before moving saved videos to the system Trash and removing their history entries.

- Display the main screen and all active secondary screens edge to edge on one black canvas.
- Replace blue focus outlines with a compact, neutral keyboard status.
- Save all screens on the canvas together in one PNG without padding, gaps or title bars.
- Save each recording session as one compact, silent H.264 MP4, including layout changes and dated last frames for ended sources. Earlier layouts leave space on the right for screens that appear later.
- Add optional automatic recording for secondary-display sessions, with a persistent setting and configurable save folder.
- Replace inactive-display history with saved recordings, timestamps, thumbnails and playback in the system default video player on click.

## v0.4.1

- Initial packaged release for Apple Silicon Macs running macOS 14 or later.
- Main-screen mouse, keyboard and clipboard control, with view-only secondary displays.
- Automatic secondary-display discovery, folded history and main-screen input focus protection.
- Pinned, checksum-verified server setup that works without installing or downgrading desktop scrcpy.
- Automated versioning, tested release archives, installation guides and open-source contribution materials.
