## v3.0.1 更新

- 主界面沿用 1.2.0 的仪表盘、配置、代理、DNS 和工具页。多设备管理在「工具 → 远程面板」，会话在退出面板后仍然保留。
- 远程面板跟随原生语言、明暗主题和字号，系统返回键优先返回面板内的上一页。
- 启动时所有已保存的设备都离线，首台恢复连接的设备会自动显示在仪表盘。已有选中设备时保留当前选择。面板回到前台会重试正在等待重连的设备，授权拒绝或证书指纹变化时停止自动重连。
- 安全存储暂时不可读时，解锁后可点「重试」恢复设备列表并合并待保存的修改。

## 安装与升级

升级前请先备份配置。2.x 服务的加密订阅不会自动转入原生配置库。无桌面 Linux 服务器可以继续使用 [v2.4.0 服务端](https://github.com/farfarfun/funclash/releases/tag/v2.4.0)，本页的 Linux 包需要桌面环境。

- **Android** 多数手机选择 ARM64，32 位 ARM 设备选择 ARMv7，x86_64 模拟器选择 x86_64。正式版使用独立于开发版的包名，开发版数据不会自动转入。
- **Windows** 解压整个 ZIP 后运行 `FunClash.exe`。程序未使用 Authenticode 证书签名。
- **macOS** 根据「关于本机」中的芯片选择 Apple Silicon 或 Intel，DMG 和 ZIP 含同一应用。采用临时签名，尚未经过 Apple 公证。
- **Linux** 解压对应架构的 tar.gz 后运行 `./FunClash`，请保留同目录的核心、助手和资源。

以上构建经过 GitHub Actions 自动化检查，尚未完成所有设备的真机回归。

## 源码与许可

[原生工程（GPLv3）](https://github.com/farfarfun/funclash/tree/bbf44d083b8ea84e4e4a066d8767220cfee9415c) · [控制端](https://github.com/farfarfun/funclash-client/tree/v3.0.1) · [路由配置代码](https://github.com/farfarfun/funclash-api/blob/v3.0.1/service/src/routing.rs) · [组装脚本与补丁](https://github.com/farfarfun/funclash-dev/tree/v3.0.1/tools)

各模块的固定提交见 `commits.txt`。FunRoute 核心仓库仍为私有。发布附件包含原生工程、控制端和核心的许可文本。
