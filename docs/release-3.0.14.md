## v3.0.14 更新

- 长按节点即可收藏，代理页可只显示收藏并继续搜索。收藏按设备和配置区分，节点名称保存在本机。
- 订阅批量刷新支持只重试失败项。配置菜单可回退到上一次下载内容，回退记录重启后清空。原生端最多保留 8 份、每份不超过 2 MiB。远程回退需要主机支持。
- 本地和 WebDAV 备份恢复前会列出新增、同 ID 更新和仅本机存在的配置数量。确认期间配置列表发生变化会中止恢复。
- 首页增加节点延迟、流量不足和到期提醒。工具页可比较直连与当前路由的访问结果，查看本次核心运行期间最近 24 小时的分时流量。
- 日志可按筛选结果导出只含时间、级别和数量的 ZIP 摘要。完整日志仍可能含敏感信息，分享前请核对。
- 改进切网及休眠恢复、桌面系统代理切换和 Android 后台刷新。新版主机支持增量传输节点选择，旧主机仍可通过完整响应使用。

## 安装与升级

从 v3.0.13 升级前请备份配置，选择相同平台和架构的正式包。

- **Android** 多数手机选择 ARM64，32 位 ARM 设备选择 ARMv7，x86_64 模拟器选择 x86_64。开发版和正式版的数据相互独立。
- **Windows** 解压整个 ZIP 后运行 `FunClash.exe`。当前未使用受信任的 Authenticode 证书签名。
- **macOS** 按芯片选择 Apple Silicon 或 Intel。DMG 和 ZIP 含同一应用，使用临时签名，尚未经过 Apple 公证。
- **Linux** 解压对应架构的 tar.gz 后运行 `./FunClash`，请保留同目录的核心、助手和资源。

[八目标构建与桌面启动检查](https://github.com/farfarfun/funclash-client/actions/runs/50784788284)及 [Android 签名与对齐检查](https://github.com/farfarfun/funclash/actions/runs/50790494803)已通过。[Android 14 x64 模拟器升级测试](https://github.com/farfarfun/funclash-dev/actions/runs/50790670869)验证了从 v3.0.13 覆盖安装后配置文件与节点选择保留。尚未覆盖全部真机和实际网络环境。

[本轮任务和验收记录](https://github.com/farfarfun/funclash-dev/issues/12) · [节点压力回放](https://github.com/farfarfun/funclash-dev/actions/runs/50774378662)

## 源码与许可

[原生客户端](https://github.com/farfarfun/funclash-client/tree/v3.0.14) · [控制端](https://github.com/farfarfun/funclash-client/tree/v3.0.14/controller) · [共享 Rust 模块](https://github.com/farfarfun/funclash-api/tree/v3.0.14/common) · [工作区及构建脚本](https://github.com/farfarfun/funclash-dev/tree/v3.0.14)

FunClash 自有代码采用 MIT 许可。上游代码、第三方组件及资源遵循各自的许可。FunRoute 核心仓库为私有。附件包含许可文本、固定提交清单与 SHA-256 校验值。
