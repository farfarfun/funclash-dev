## v3.0.28 更新

- 仪表盘用实线和虚线分别显示下载与上传，配额条为配置名称留出更多空间。开启隐藏 IP 后，概览和内网卡片也会隐藏地址。设备管理仍显示完整目标，便于操作前核对。
- 代理页显示收藏筛选和命中数，点筛选标签可返回全部节点。搜索时自动展开命中的分组，清空搜索后恢复原来的折叠状态。当前页测速只测符合筛选条件的节点。
- 配置卡片分行显示名称、用量和到期信息，标明低余额、流量用尽、过期和未知配额。批量更新时显示剩余项数。
- 历史流量页集中显示总量、上传下载和代理与直连占比。选择趋势柱可查看该时段的用量和排行，再点一次即可返回整个区间。关闭明细记录后隐藏排行筛选。
- 设备列表区分正在查看的设备、仪表盘绑定的设备和批量操作目标。改善小屏、大字号和读屏体验。

## Linux 可选组网

使用前先安装官方 Tailscale 软件包，启动当前配置，在工具页打开 Tailscale 并按提示登录。只处理发往组网 IP 的 TCP 请求，其他地址沿用原有策略。组网 UDP 不转发。使用独立的临时会话，不导入系统账号。停止、切换配置或退出后清除会话。

当前仅支持 Linux 桌面。启用前请关闭 TUN 和局域网共享，移除额外监听，检查已有 tailscale0 网卡及 Fake-IP 地址冲突。安装包不包含 Tailscale 客户端和守护进程。[Tailscale 许可](https://github.com/tailscale/tailscale/blob/main/LICENSE)

## 安装与升级

建议升级前先做本机备份。请另行保管 WebDAV 凭据、代理认证和控制口令。面板的 WebDAV 加密清单用于同步标准 URL 订阅及其设置，依赖本机密钥、文件或脚本的订阅请使用本机备份。升级后请重新加载浏览器面板。

Android 选 ARM64，Linux 选 x64 或 ARM64，Windows 选 x64，macOS 选 Apple Silicon。Windows 与 macOS 安装包可能稍后加入同一版本。Windows 暂无受信任签名，macOS 使用临时签名，未经 Apple 公证。

鸿蒙 ARM64 继续在 GitHub 提供签名 HAP。手机安装须符合华为分发要求，直接下载 HAP 不保证能安装。启用本机 VPN 前请阅读[使用说明](https://github.com/farfarfun/funclash-dev/blob/v3.0.28/docs/harmony-local.md)。Android 磁贴冷启动、鸿蒙系统授权及真实网络转发仍需实机验证。

请使用 SHA256SUMS 核对下载文件。[验收与发布记录](https://github.com/farfarfun/funclash-dev/issues/26)

## 源码与许可

[客户端](https://github.com/farfarfun/funclash-client/tree/v3.0.28) · [Rust 服务](https://github.com/farfarfun/funclash-api/tree/v3.0.28) · [工作区](https://github.com/farfarfun/funclash-dev/tree/v3.0.28)

FunClash 自有代码采用 MIT 许可。上游代码、第三方组件和资源遵循各自的许可。FunRoute 核心仓库为私有。
