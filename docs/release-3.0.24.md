## v3.0.24 更新

- **订阅与恢复** 修复 HTTP 节点源和规则源的缓存路径。编辑地址、密钥或文件时检查原文件版本，遇到冲突可保留草稿。备份过程中订阅发生变化时会提示失败，请等刷新完成后重试。覆盖恢复后会重新确认活动配置，缺少文件的订阅须重新下载。
- **网络** Linux 可在同一端口切换局域网共享，自检显示保存值和实际监听范围。Android 从后台启动 VPN 时读取核心端口，兼容可确认的旧版全局路由。若无法确定旧设置的路由范围，请打开主界面核对路由再启动。各平台按支持情况提供 TUN 选项。
- **流量** 修正跨日校时后的保存与清除，避免停用时产生采样。历史页区分未采样和零流量，切换时段时保持图表位置。清除前显示目标设备和影响范围。
- **多端界面** 面板内置简中和日文字体，支持离线阅读。批量操作只显示勾选设备的命令。长订阅名和节点名保留末尾编号，点击信息图标可查看全名。编辑未保存时返回会提示确认。

## Linux 可选组网

使用前先安装官方 Tailscale 软件包，启动当前配置，在工具页打开 Tailscale 并按提示登录。只处理发往组网 IP 的 TCP 请求，其他地址沿用原有策略。组网 UDP 不转发。使用独立的临时会话，不导入系统账号。停止、切换配置或退出后清除会话。

当前仅支持 Linux 桌面。启用前请关闭 TUN 和局域网共享，移除额外监听，检查已有 tailscale0 网卡及 Fake-IP 地址冲突。安装包不包含 Tailscale 客户端和守护进程。[Tailscale 许可](https://github.com/tailscale/tailscale/blob/main/LICENSE)

## 安装与升级

建议升级前先做本机备份。请另行保管 WebDAV 凭据、代理认证和控制口令。面板的 WebDAV 加密清单用于同步标准 URL 订阅及其设置，依赖本机密钥、文件或脚本的订阅请使用本机备份。升级后请重新加载浏览器面板。

Android 选 ARM64，Linux 选 x64 或 ARM64，Windows 选 x64，macOS 选 Apple Silicon。Windows 与 macOS 安装包可能稍后加入同一版本。Windows 暂无受信任签名，macOS 使用临时签名，未经 Apple 公证。

鸿蒙 ARM64 继续在 GitHub 提供签名 HAP。手机安装须符合华为分发要求，直接下载 HAP 不保证能安装。启用本机 VPN 前请阅读[使用说明](https://github.com/farfarfun/funclash-dev/blob/v3.0.24/docs/harmony-local.md)。Android 磁贴冷启动、鸿蒙系统授权及真实网络转发仍需实机验证。

请使用 SHA256SUMS 核对下载文件。[验收与发布记录](https://github.com/farfarfun/funclash-dev/issues/22)

## 源码与许可

[客户端](https://github.com/farfarfun/funclash-client/tree/v3.0.24) · [Rust 服务](https://github.com/farfarfun/funclash-api/tree/v3.0.24) · [工作区](https://github.com/farfarfun/funclash-dev/tree/v3.0.24)

FunClash 自有代码采用 MIT 许可。上游代码、第三方组件和资源遵循各自的许可。FunRoute 核心仓库为私有。
