## v3.0.18 更新

- **鸿蒙本机 VPN**　首次使用时打开本机面板，导入并选中订阅，点击“启动 VPN”并同意系统授权。返回首页后可查看运行时间、流量、模式、策略组和连接数。
- **网络与分应用设置**　可修改代理端口、MTU、IPv6、DNS 劫持范围，按包名选择仅代理或绕过。常用应用来自离线目录。保存后可手动重启 VPN，现有连接会中断。
- **故障排查**　端口冲突时可查找下一可用端口。首页可查看分类事件、诊断网络并长按复制脱敏结果。切换网络后会清理旧连接和 DNS 缓存。系统回收扩展或撤权后需手动重连。
- **连接管理**　鸿蒙首页支持断开单条或全部连接。控制面板可显示新版服务提供的连接时间和规则信息。

## 安装与验证

建议先备份配置。Android 选 ARM64，Linux 选 x64 或 ARM64，Windows 选 x64，macOS 选 Apple Silicon。Windows 和 macOS 包可能稍后补入同一正式版。Windows 暂无受信任签名，macOS 使用临时签名，未经 Apple 公证。

鸿蒙 ARM64 提供签名 HAP。手机安装需使用华为支持的分发渠道，下载 HAP 不保证能直接安装。本版跳过鸿蒙真机验收，DNS、IPv6、分应用流量和切网行为仍需实机验证。启用 VPN 前请阅读[使用说明](https://github.com/farfarfun/funclash-dev/blob/v3.0.18/docs/harmony-local.md)。

可用 SHA256SUMS 核对下载文件。参阅[验收记录](https://github.com/farfarfun/funclash-dev/issues/16)。

## 源码与许可

[客户端](https://github.com/farfarfun/funclash-client/tree/v3.0.18) · [Rust 服务](https://github.com/farfarfun/funclash-api/tree/v3.0.18) · [工作区](https://github.com/farfarfun/funclash-dev/tree/v3.0.18)

FunClash 自有代码采用 MIT 许可。上游代码、第三方组件和资源遵循各自的许可。FunRoute 核心仓库为私有。
