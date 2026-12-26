## v3.0.27 更新

- 流量统计会检查其他窗口是否改过保留天数或明细开关，避免用旧设置覆盖新选择。建议管理端与被管理设备一同升级，并刷新已打开的面板。
- 修复时钟回拨后重启导致流量被覆盖的问题。统计设置损坏时提示用户处理，避免按默认天数删除旧记录。跨午夜刷新会重新计算“今天”，夏令时结束时用 UTC 偏移区分重复的小时。
- 清除所有数据前先停止写入，清理历史流量和运行文件，同时保留恢复系统代理和 DNS 所需的记录。
- 完整恢复会先检查必需文件，再一起提交设置与配置。恢复中断后遇到外部编辑会保留冲突副本。覆盖移除的订阅可从原备份重新导入。
- 原生端、面板和 WebDAV 清单统一使用 1 至 9999999999 分钟的更新间隔。修复隐藏机场网址时仅修改订阅名称也会报冲突的问题。
- DNS 自检会检查默认上游和按域名指定的上游。Windows 与 macOS 安装包独立校验和签名，先完成的平台可先提供下载。

## Linux 可选组网

使用前先安装官方 Tailscale 软件包，启动当前配置，在工具页打开 Tailscale 并按提示登录。只处理发往组网 IP 的 TCP 请求，其他地址沿用原有策略。组网 UDP 不转发。使用独立的临时会话，不导入系统账号。停止、切换配置或退出后清除会话。

当前仅支持 Linux 桌面。启用前请关闭 TUN 和局域网共享，移除额外监听，检查已有 tailscale0 网卡及 Fake-IP 地址冲突。安装包不包含 Tailscale 客户端和守护进程。[Tailscale 许可](https://github.com/tailscale/tailscale/blob/main/LICENSE)

## 安装与升级

建议升级前先做本机备份。请另行保管 WebDAV 凭据、代理认证和控制口令。面板的 WebDAV 加密清单用于同步标准 URL 订阅及其设置，依赖本机密钥、文件或脚本的订阅请使用本机备份。升级后请重新加载浏览器面板。

Android 选 ARM64，Linux 选 x64 或 ARM64，Windows 选 x64，macOS 选 Apple Silicon。Windows 与 macOS 安装包可能稍后加入同一版本。Windows 暂无受信任签名，macOS 使用临时签名，未经 Apple 公证。

鸿蒙 ARM64 继续在 GitHub 提供签名 HAP。手机安装须符合华为分发要求，直接下载 HAP 不保证能安装。启用本机 VPN 前请阅读[使用说明](https://github.com/farfarfun/funclash-dev/blob/v3.0.27/docs/harmony-local.md)。Android 磁贴冷启动、鸿蒙系统授权及真实网络转发仍需实机验证。

请使用 SHA256SUMS 核对下载文件。[验收与发布记录](https://github.com/farfarfun/funclash-dev/issues/25)

## 源码与许可

[客户端](https://github.com/farfarfun/funclash-client/tree/v3.0.27) · [Rust 服务](https://github.com/farfarfun/funclash-api/tree/v3.0.27) · [工作区](https://github.com/farfarfun/funclash-dev/tree/v3.0.27)

FunClash 自有代码采用 MIT 许可。上游代码、第三方组件和资源遵循各自的许可。FunRoute 核心仓库为私有。
