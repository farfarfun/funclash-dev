### 选哪个版本

- **full** 适合首次安装。Mac 和 Linux 含服务和网页面板，Android 含本机 VPN 与远程管理。
- **lite** 保留本机服务和 API，省去网页资源。Mac 带桌面界面，Linux 可直接运行 CLI。
- **controller** 只管理其他设备，不启动本机代理。Android 无需 VPN 权限。
- **panel** 是独立网页资源包，可解压到同版本服务的 `web/` 下。

### 安装与升级

- **Mac** 打开 DMG，将 FunClash 拖入 Applications。使用临时签名，尚未通过 Apple 公证，首次启动可能被系统拦截。代理默认监听 `127.0.0.1:7890`，更改系统代理需主动操作。
- **Linux / NAS** 在解压目录运行 `./funclash-cli lan 192.168.1.20`，替换为本机内网 IPv4。私下读取 `funclash-data/panel.link`，核对证书指纹后打开。该管理员链接随服务重启而更新。为每个控制端分别创建链接。
- **Android** 选择「本机服务」时才申请 VPN 权限。可同时管理多台远端设备。安装包使用项目发布证书签名。
- **2.0 升级** 请先备份本机数据。首次启动将本地订阅加密保存，旧管理链接失效，需要重新授权。服务器请独立备份密钥。WebDAV 需要重新配置并设置独立的备份口令，先上传加密清单再在其他设备上拉取。旧版云端明文文件会保留，请在验证新备份可用后自行清理。

### 其他更新

可按名称撤销单个控制端的授权。Mac 和 Android 使用系统安全存储保存管理链接。断网后自动退避重连，令牌被拒绝或证书指纹变化后停止重试。确认主机身份后再重新添加。

[使用说明](https://github.com/farfarfun/funclash-dev/tree/v2.1.0) · [验证范围和限制](https://github.com/farfarfun/funclash-dev/blob/v2.1.0/docs/technical-debt.md)
