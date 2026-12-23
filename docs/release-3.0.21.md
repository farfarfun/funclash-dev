## v3.0.21 更新

- **自动更新** 关闭订阅的自动更新后，排队中或下载中的提供器更新也会失效。仍可手动刷新。单个来源失败后会延长重试间隔，最长 16 分钟，其他来源按各自的计划更新。
- **节点与连接** 减少大分组切换节点时的请求数据和活动连接的重复复制。所有连接断开后清空旧速率，重新连接从首次采样开始计速。
- **服务响应** 加密和写入临时文件期间仍能查询上次已保存的状态。切换节点和停止服务依次提交。保存失败会尝试恢复原配置。
- **远程管理** 切换设备或断线重连后，丢弃旧会话的延迟操作和过期报错。关闭局域网共享时先释放监听端口，便于立即重新开启。
- **鸿蒙 VPN** 启动期间进入后台会暂停轮询，回到前台后继续检查。区分手动取消、系统拒绝授权和连接中断，防止旧回调关闭新会话。

## 安装与升级

建议升级前先做本机备份。请另行保管 WebDAV 凭据、代理认证和控制口令。面板的 WebDAV 加密清单用于同步标准 URL 订阅及其设置，依赖本机密钥、文件或脚本的订阅请使用本机备份。升级后请重新加载浏览器面板。

Android 选 ARM64，Linux 选 x64 或 ARM64，Windows 选 x64，macOS 选 Apple Silicon。Windows 与 macOS 安装包可能稍后加入同一版本。Windows 暂无受信任签名，macOS 使用临时签名，未经 Apple 公证。

鸿蒙 ARM64 提供签名 HAP。手机安装须符合华为分发要求，直接下载 HAP 不保证能安装。启用本机 VPN 前请阅读[使用说明](https://github.com/farfarfun/funclash-dev/blob/v3.0.21/docs/harmony-local.md)。本版跳过真机验收，鸿蒙系统授权、分应用路由和切网后的实际转发仍需实机验证。

请使用 SHA256SUMS 核对下载文件。[验收与发布记录](https://github.com/farfarfun/funclash-dev/issues/19)

## 源码与许可

[客户端](https://github.com/farfarfun/funclash-client/tree/v3.0.21) · [Rust 服务](https://github.com/farfarfun/funclash-api/tree/v3.0.21) · [工作区](https://github.com/farfarfun/funclash-dev/tree/v3.0.21)

FunClash 自有代码采用 MIT 许可。上游代码、第三方组件和资源遵循各自的许可。FunRoute 核心仓库为私有。
