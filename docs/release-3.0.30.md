## v3.0.30 更新

桌面端退出时，FunClashCore 收到终止信号或检测到主程序断开后，最多等待阻塞任务 2 秒，降低后台进程长时间残留的风险。正常运行时不受此限制。

本次未调整 Android 和鸿蒙的 VPN 连接行为。

## Linux 可选组网

使用前先安装官方 Tailscale 软件包，启动当前配置，在工具页打开 Tailscale 并按提示登录。只处理发往组网 IP 的 TCP 请求，其他地址沿用原有策略。组网 UDP 不转发。使用独立的临时会话，不导入系统账号。停止、切换配置或退出后清除会话。

当前仅支持 Linux 桌面。启用前请关闭 TUN 和局域网共享，移除额外监听，检查已有 tailscale0 网卡及 Fake-IP 地址冲突。安装包不包含 Tailscale 客户端和守护进程。[Tailscale 许可](https://github.com/tailscale/tailscale/blob/main/LICENSE)

## 安装与升级

建议升级前先做本机备份。请另行保管 WebDAV 凭据、代理认证和控制口令。面板的 WebDAV 加密清单用于同步标准 URL 订阅及其设置，依赖本机密钥、文件或脚本的订阅请使用本机备份。升级后请重新加载浏览器面板。

Android 选 ARM64，Linux 选 x64 或 ARM64，Windows 选 x64，macOS 选 Apple Silicon。Windows 与 macOS 安装包可能稍后加入同一版本。Windows 暂无受信任签名，macOS 使用临时签名，未经 Apple 公证。

鸿蒙 ARM64 请下载本页的 `FunClash-3.0.30-harmony-panel-signed.hap`。发布流程使用 AppGallery 发布证书签名，校验签名、证书链和发布描述文件后才上传。手机安装须符合华为分发要求，直接下载 HAP 不保证能安装。启用本机 VPN 前请阅读[使用说明](https://github.com/farfarfun/funclash-dev/blob/v3.0.30/docs/harmony-local.md)。Android 磁贴冷启动、鸿蒙系统授权及真实网络转发仍需实机验证。

请使用 SHA256SUMS 核对下载文件。[验收与发布记录](https://github.com/farfarfun/funclash-dev/issues/28)

## 源码与许可

[客户端](https://github.com/farfarfun/funclash-client/tree/v3.0.30) · [Rust 服务](https://github.com/farfarfun/funclash-api/tree/v3.0.30) · [工作区](https://github.com/farfarfun/funclash-dev/tree/v3.0.30)

FunClash 自有代码采用 MIT 许可。上游代码、第三方组件和资源遵循各自的许可。FunRoute 核心仓库为私有。
