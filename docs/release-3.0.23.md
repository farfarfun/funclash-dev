## v3.0.23 更新

- **VPN 和网络** Android 在路由被全部排除时停止建立 VPN，避免意外接管全部流量。修正自定义 DNS 地址和混合端口自检，Linux 返回应用后自动刷新 Tailscale 状态。
- **订阅和备份** 更新前校验合并后的配置，保存时检查文件冲突。意外中断的文件替换会在下次打开数据库时恢复。改名或重复下载相同内容可保留有效回退。主订阅没变化时，服务端仍检查独立节点源和规则源。
- **流量** 保留本地日期边界的样本，停止服务前补采流量。趋势图标记未采集时段和受损记录，排行累计高频的小额传输。预测用量按服务商上次有效采样计算。
- **远程面板** 被新请求替代的订阅刷新会通知控制端。升级后请重新加载面板。

## Linux 可选组网

使用前先安装官方 Tailscale 软件包，启动当前配置，在工具页打开 Tailscale 并按提示登录。只处理发往组网 IP 的 TCP 请求，其他地址沿用原有策略。组网 UDP 不转发。使用独立的临时会话，不导入系统账号。停止、切换配置或退出后清除会话。

当前仅支持 Linux 桌面。启用前请关闭 TUN 和局域网共享，移除额外监听，检查已有 tailscale0 网卡及 Fake-IP 地址冲突。安装包不包含 Tailscale 客户端和守护进程。[Tailscale 许可](https://github.com/tailscale/tailscale/blob/main/LICENSE)

## 安装与升级

建议升级前先做本机备份。请另行保管 WebDAV 凭据、代理认证和控制口令。面板的 WebDAV 加密清单用于同步标准 URL 订阅及其设置，依赖本机密钥、文件或脚本的订阅请使用本机备份。升级后请重新加载浏览器面板。

Android 选 ARM64，Linux 选 x64 或 ARM64，Windows 选 x64，macOS 选 Apple Silicon。Windows 与 macOS 安装包可能稍后加入同一版本。Windows 暂无受信任签名，macOS 使用临时签名，未经 Apple 公证。

鸿蒙 ARM64 继续在 GitHub 提供签名 HAP，本版起不再上传华为开发平台或发起邀测和审核。手机安装须符合华为分发要求，直接下载 HAP 不保证能安装。启用本机 VPN 前请阅读[使用说明](https://github.com/farfarfun/funclash-dev/blob/v3.0.23/docs/harmony-local.md)。本版跳过真机验收，鸿蒙系统授权、分应用路由和切网后的实际转发仍需实机验证。

请使用 SHA256SUMS 核对下载文件。[验收与发布记录](https://github.com/farfarfun/funclash-dev/issues/21)

## 源码与许可

[客户端](https://github.com/farfarfun/funclash-client/tree/v3.0.23) · [Rust 服务](https://github.com/farfarfun/funclash-api/tree/v3.0.23) · [工作区](https://github.com/farfarfun/funclash-dev/tree/v3.0.23)

FunClash 自有代码采用 MIT 许可。上游代码、第三方组件和资源遵循各自的许可。FunRoute 核心仓库为私有。
