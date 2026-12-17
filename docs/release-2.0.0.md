## 下载

| 设备 | 推荐安装 | 其他版本 |
| :--- | :--- | :--- |
| **macOS** · Apple Silicon | **[Full · ZIP](https://github.com/farfarfun/funclash/releases/download/v2.0.0/FunClash-2.0.0-macos-arm64.zip)** | [Lite](https://github.com/farfarfun/funclash/releases/download/v2.0.0/FunClash-2.0.0-macos-lite-arm64.zip)　·　[Controller](https://github.com/farfarfun/funclash/releases/download/v2.0.0/FunClash-2.0.0-macos-controller-arm64.zip) |
| **Android** · ARM64 | **[Full · APK](https://github.com/farfarfun/funclash/releases/download/v2.0.0/FunClash-2.0.0-android-arm64.apk)** | [Controller](https://github.com/farfarfun/funclash/releases/download/v2.0.0/FunClash-2.0.0-android-controller-arm64.apk) |
| **Linux / NAS** · x64 | **[Full · TAR.GZ](https://github.com/farfarfun/funclash/releases/download/v2.0.0/FunClash-2.0.0-linux-x64.tar.gz)** | [Lite](https://github.com/farfarfun/funclash/releases/download/v2.0.0/funclash-cli-2.0.0-linux-x64.tar.gz) |
| **Linux / NAS** · ARM64 | **[Full · TAR.GZ](https://github.com/farfarfun/funclash/releases/download/v2.0.0/FunClash-2.0.0-linux-arm64.tar.gz)** | [Lite](https://github.com/farfarfun/funclash/releases/download/v2.0.0/funclash-cli-2.0.0-linux-arm64.tar.gz) |

[Web 面板 · ZIP](https://github.com/farfarfun/funclash/releases/download/v2.0.0/FunClash-2.0.0-panel.zip)　·　[SHA-256 校验](https://github.com/farfarfun/funclash/releases/download/v2.0.0/SHA256SUMS)　·　[构建版本](https://github.com/farfarfun/funclash/releases/download/v2.0.0/commits.txt)

**Full** 含本机服务，Mac 和 Linux 随包提供网页，Android 8+ 支持 VPN。**Lite** 可后装网页。**Controller** 只控制其他设备，无需本机代理或 VPN 权限。

### 安装与使用

**首次启动请重新导入订阅地址。** 新版使用新的数据目录，不导入旧版数据库或 WebDAV 备份。

Linux 在解压目录运行 `./funclash-cli lan 192.168.1.20`，将地址替换为本机内网 IPv4。管理链接保存在 `funclash-data/panel.link`。Mac 在应用内开启局域网管理，将需要代理的应用指向 `127.0.0.1:7890`。连接前核对自签证书指纹，管理链接等同管理员凭据。

Mac 应用采用临时签名，尚未经过 Apple 公证，Gatekeeper 可能阻止首次启动。Android APK 使用项目发布证书签名。自动构建与服务测试无法覆盖真机 VPN、系统网络权限或休眠恢复。请先核对 SHA256SUMS。

[使用说明](https://github.com/farfarfun/funclash-dev/tree/v2.0.0) · [已知限制](https://github.com/farfarfun/funclash-dev/blob/v2.0.0/docs/technical-debt.md)
