## v3.0.3 更新

以 v3.0.2 为基线，原生应用、平台插件、核心宿主和远程控制端现已统一在客户端仓库维护。保留原有配置格式和「工具 → 远程面板」入口。构建直接使用固定提交和依赖锁。

## 安装与升级

已安装 v3.0.2 的用户请先备份配置，再选择同一架构的安装包覆盖升级。Linux 包需要桌面环境。

- **Android** 多数手机选择 ARM64，32 位 ARM 设备选择 ARMv7，x86_64 模拟器选择 x86_64。正式版使用独立于开发版的包名，开发版数据不会自动转入。
- **Windows** 解压整个 ZIP 后运行 `FunClash.exe`。程序未使用 Authenticode 证书签名。
- **macOS** 根据「关于本机」中的芯片选择 Apple Silicon 或 Intel，DMG 和 ZIP 含同一应用。采用临时签名，尚未经过 Apple 公证。
- **Linux** 解压对应架构的 tar.gz 后运行 `./FunClash`，请保留同目录的核心、助手和资源。

已在 [Android 14 x86_64 模拟器](https://github.com/farfarfun/funclash-dev/actions/runs/50658150102) 上从 v3.0.2 覆盖安装，核对了启动、配置文件和代理选择。远程设备恢复由控制端自动化测试覆盖。未完成所有平台的真机升级验证。

## 源码与许可

[原生工程（GPLv3）](https://github.com/farfarfun/funclash-client/tree/v3.0.3) · [控制端（MIT）](https://github.com/farfarfun/funclash-client/tree/v3.0.3/controller) · [路由配置代码](https://github.com/farfarfun/funclash-api/blob/v3.0.3/service/src/routing.rs) · [工作区与构建脚本](https://github.com/farfarfun/funclash-dev/tree/v3.0.3)

固定提交见 commits.txt。附件包含原生工程、控制端和 FunRoute 的许可文本。FunRoute 核心仓库为私有。第三方依赖遵循各自许可。
