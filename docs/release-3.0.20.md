## v3.0.20 更新

- **桌面远程面板** 支持编辑订阅的附加规则和 DNS 覆盖、搜索全部活动连接，以及通过 WebDAV 同步订阅。面板只接受经过授权的业务命令，无法指定电脑上的文件路径或覆盖整份设置。升级后请重新加载浏览器页面。
- **节点和订阅** 连续切换节点时以最新请求为准。引擎确认后才保存选择，保存失败会尝试回切或重新加载。定时刷新遇到本地编辑或删除时会丢弃过期结果。
- **导入与恢复** 自定义订阅导入会检查重复名称、依赖和循环引用。远程资源下载失败后可以重试。删除订阅时尚未清理的文件会在下次启动时重试清理。
- **活动记录** 桌面和独立服务共用连接分页、搜索及请求与 DNS 摘要。切换主机或订阅时，过期的分页结果会失效。

## 安装与升级

建议升级前先做本机备份。首次启动时，旧版业务设置会迁移到本机独立存储。恢复本机备份会保留当前设备的 WebDAV 凭据、代理认证和控制口令。请另外妥善保管这些凭据。

面板的 WebDAV 加密清单只同步标准 URL 订阅及其设置。依赖本机密钥、文件或脚本的订阅请使用本机备份。请设置独立的备份口令。恢复时跳过已有 URL，同名冲突或下载校验失败会中止整批导入。

Android 选 ARM64，Linux 选 x64 或 ARM64，Windows 选 x64，macOS 选 Apple Silicon。Windows 与 macOS 安装包可能稍后加入同一版本。Windows 暂无受信任签名，macOS 使用临时签名，未经 Apple 公证。

鸿蒙 ARM64 提供签名 HAP。手机安装仍须符合华为分发要求，直接下载 HAP 不保证能安装。启用本机 VPN 前请阅读[使用说明](https://github.com/farfarfun/funclash-dev/blob/v3.0.20/docs/harmony-local.md)。本版跳过真机验收，鸿蒙系统授权、分应用路由和切网后的实际转发尚未实机验证。

请使用 SHA256SUMS 核对下载文件。[验收与发布记录](https://github.com/farfarfun/funclash-dev/issues/18)

## 源码与许可

[客户端](https://github.com/farfarfun/funclash-client/tree/v3.0.20) · [Rust 服务](https://github.com/farfarfun/funclash-api/tree/v3.0.20) · [工作区](https://github.com/farfarfun/funclash-dev/tree/v3.0.20)

FunClash 自有代码采用 MIT 许可。上游代码、第三方组件和资源遵循各自的许可。FunRoute 核心仓库为私有。
