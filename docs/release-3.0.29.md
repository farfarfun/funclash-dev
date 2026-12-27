## v3.0.29 更新

- 工具页支持按入口名称、分组和说明搜索。清空搜索可恢复原列表。远程设备管理与本机面板设置有了各自的说明。
- 实时连接显示主机提供的上下行速率和时间。长地址保留端口，详情可复制带端口的目标。原生端关闭全部连接前会提示操作范围，包括筛选隐藏的连接。
- 点记录正文可查看详情，点标签可筛选。点选中的标签可以移除该条件，一次清除所有标签也会保留搜索词。读屏能区分这些操作。
- DNS 查询突出域名、耗时和响应码。原生日志可查看详情和复制原文。日志可能含有敏感内容，请谨慎分享。
- 面板暂停跟随时保留当前请求或 DNS 列表，点「回到最新」恢复跟随。读取失败可重试，沿用上次记录时会提示。搜索超出长度限制时会显示原因。
- 常规设置默认隐藏代理密码、外部控制器密钥和面板链接中的令牌。编辑密码或密钥时可主动显示。复制的面板链接仍含访问令牌，请只发给可信设备。

## Linux 可选组网

使用前先安装官方 Tailscale 软件包，启动当前配置，在工具页打开 Tailscale 并按提示登录。只处理发往组网 IP 的 TCP 请求，其他地址沿用原有策略。组网 UDP 不转发。使用独立的临时会话，不导入系统账号。停止、切换配置或退出后清除会话。

当前仅支持 Linux 桌面。启用前请关闭 TUN 和局域网共享，移除额外监听，检查已有 tailscale0 网卡及 Fake-IP 地址冲突。安装包不包含 Tailscale 客户端和守护进程。[Tailscale 许可](https://github.com/tailscale/tailscale/blob/main/LICENSE)

## 安装与升级

建议升级前先做本机备份。请另行保管 WebDAV 凭据、代理认证和控制口令。面板的 WebDAV 加密清单用于同步标准 URL 订阅及其设置，依赖本机密钥、文件或脚本的订阅请使用本机备份。升级后请重新加载浏览器面板。

Android 选 ARM64，Linux 选 x64 或 ARM64，Windows 选 x64，macOS 选 Apple Silicon。Windows 与 macOS 安装包可能稍后加入同一版本。Windows 暂无受信任签名，macOS 使用临时签名，未经 Apple 公证。

鸿蒙 ARM64 请下载本页的 `FunClash-3.0.29-harmony-panel-signed.hap`。发布流程使用 AppGallery 发布证书签名，校验签名、证书链和发布描述文件后才上传。手机安装须符合华为分发要求，直接下载 HAP 不保证能安装。启用本机 VPN 前请阅读[使用说明](https://github.com/farfarfun/funclash-dev/blob/v3.0.29/docs/harmony-local.md)。Android 磁贴冷启动、鸿蒙系统授权及真实网络转发仍需实机验证。

请使用 SHA256SUMS 核对下载文件。[验收与发布记录](https://github.com/farfarfun/funclash-dev/issues/27)

## 源码与许可

[客户端](https://github.com/farfarfun/funclash-client/tree/v3.0.29) · [Rust 服务](https://github.com/farfarfun/funclash-api/tree/v3.0.29) · [工作区](https://github.com/farfarfun/funclash-dev/tree/v3.0.29)

FunClash 自有代码采用 MIT 许可。上游代码、第三方组件和资源遵循各自的许可。FunRoute 核心仓库为私有。
