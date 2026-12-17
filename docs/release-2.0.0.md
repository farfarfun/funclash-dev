# FunClash 2.0.0

Flutter 管理端可在本机使用代理，也可独立管理多台 Mac 和 Linux 服务器。每台设备分别保存订阅、节点选择和运行状态。WebDAV 可按需分发订阅清单。

**首次启动请重新导入订阅地址。** 新版使用新的数据目录，不导入旧版数据库或 WebDAV 备份。

| 下载文件名包含 | 适用场景 |
| --- | --- |
| `macos-arm64` | Apple Silicon 一体版，随包提供网页面板 |
| `macos-lite-arm64` | Apple Silicon 精简版，可后装网页面板 |
| `macos-controller-arm64` | Apple Silicon 纯远程管理端 |
| `android-arm64` | Android 8 及以上 ARM64，支持本机 VPN 与远程管理 |
| `android-controller-arm64` | Android ARM64 纯管理端，无 VPN 权限 |
| `FunClash-2.0.0-linux` | Linux x64 或 ARM64 服务与网页面板 |
| `funclash-cli` | Linux 独立 CLI 和 API |
| `panel.zip` | 独立 Flutter 网页面板 |

Linux 在解压目录运行 `./funclash-cli lan 192.168.1.20`，将地址替换为本机内网 IPv4。管理链接保存在 `funclash-data/panel.link`。Mac 在应用内开启局域网管理，将需要代理的应用指向 `127.0.0.1:7890`。连接前核对自签证书指纹，管理链接等同管理员凭据。

Mac 应用采用临时签名，尚未经过 Apple 公证，Gatekeeper 可能阻止首次启动。Android APK 使用项目发布证书签名。自动构建与服务测试无法覆盖真机 VPN、系统网络权限或休眠恢复。请先核对 SHA256SUMS。

[使用说明](https://github.com/farfarfun/funclash-dev/tree/v2.0.0) · [已知限制](https://github.com/farfarfun/funclash-dev/blob/v2.0.0/docs/technical-debt.md)
