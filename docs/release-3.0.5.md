## v3.0.5 更新

- Windows、macOS 和 Linux 退出时会先检查当前系统代理仍指向本次会话使用的本机端口。用户改过地址或端口后，应用保留新设置。
- macOS 按 HTTP、HTTPS 和 SOCKS 分别清理，不再顺带关闭自动代理配置。
- 桌面退出时先等待已经开始的代理写入完成，再执行清理，并拒绝退出后排队的开启请求。

## 安装与升级

已安装 v3.0.4 的用户请先备份配置，再选择同一架构的安装包覆盖升级。Linux 包需要桌面环境。

- **Android** 多数手机选择 ARM64，32 位 ARM 设备选择 ARMv7，x86_64 模拟器选择 x86_64。正式版使用独立于开发版的包名，开发版数据不会自动转入。
- **Windows** 解压整个 ZIP 后运行 `FunClash.exe`。程序未使用 Authenticode 证书签名。
- **macOS** 根据「关于本机」中的芯片选择 Apple Silicon 或 Intel，DMG 和 ZIP 含同一应用。采用临时签名，尚未经过 Apple 公证。
- **Linux** 解压对应架构的 tar.gz 后运行 `./FunClash`，请保留同目录的核心、助手和资源。

[网络与生命周期回归](https://github.com/farfarfun/funclash-client/actions/runs/50662378922)覆盖代理设置、网络状态变化、DNS 还原、核心异常退出、VPN 授权撤销和连续启停。Linux 使用独立 GNOME 设置会话实测。Android 服务使用 JVM 测试，未覆盖真实蜂窝网络切换、硬件睡眠唤醒或真实 TUN 设备。

## 源码与许可

[原生工程（GPLv3）](https://github.com/farfarfun/funclash-client/tree/v3.0.5) · [控制端（MIT）](https://github.com/farfarfun/funclash-client/tree/v3.0.5/controller) · [路由配置代码](https://github.com/farfarfun/funclash-api/blob/v3.0.5/service/src/routing.rs) · [工作区与构建脚本](https://github.com/farfarfun/funclash-dev/tree/v3.0.5)

固定提交见 commits.txt。附件包含原生工程、控制端和 FunRoute 的许可文本。FunRoute 核心仓库为私有。第三方依赖遵循各自许可。
