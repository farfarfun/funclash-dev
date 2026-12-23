## v3.0.19 更新

- **配置和订阅**　原生应用、Web 和鸿蒙内置面板共用 Rust 配置处理和订阅判断。批量导入时处理重复节点及关联引用。切换配置后，过期的刷新和测速结果会被丢弃。
- **备份和升级**　原生应用改由 Rust 管理本地数据库、旧库升级、备份恢复和 WebDAV。恢复前校验归档，检查期间如果本地数据发生变化，会中止覆盖。
- **连接和诊断**　统一节点排序、网络切换后的恢复判断和 DNS 处理。诊断摘要仅包含汇总信息，完整日志仍需确认后才会导出。
- **更新提醒**　原生端和控制端统一检查正式版本。原生端按系统与架构匹配下载包，区分暂未上传和按需构建的目标。

## 安装与升级

升级前建议先备份配置。Android 选 ARM64，Linux 选 x64 或 ARM64，Windows 选 x64，macOS 选 Apple Silicon。Windows 和 macOS 包可能稍后补入同一正式版。Windows 暂无受信任签名，macOS 使用临时签名，未经 Apple 公证。

鸿蒙 ARM64 提供签名 HAP。手机安装需使用华为支持的分发渠道，直接下载 HAP 不保证能安装。启用 VPN 前请阅读[使用说明](https://github.com/farfarfun/funclash-dev/blob/v3.0.19/docs/harmony-local.md)。本版跳过真机验收，系统授权、分应用路由和切网后的实际转发仍需实机验证。

可用 SHA256SUMS 核对下载文件。参阅[验收记录](https://github.com/farfarfun/funclash-dev/issues/17)。

## 源码与许可

[客户端](https://github.com/farfarfun/funclash-client/tree/v3.0.19) · [Rust 服务](https://github.com/farfarfun/funclash-api/tree/v3.0.19) · [工作区](https://github.com/farfarfun/funclash-dev/tree/v3.0.19)

FunClash 自有代码采用 MIT 许可。上游代码、第三方组件和资源遵循各自的许可。FunRoute 核心仓库为私有。
