## v3.0.11 更新

- 桌面发布增加签名与归档复验，覆盖 Windows 三个可执行文件及 macOS 两种架构的 ZIP 和 DMG。自签证书仅供流程演练，不随正式包分发。
- 五个桌面目标在独立安全模式副本中检查首次启动、程序目录替换、再次启动和移除后的样本文件保留。
- 升级前请退出程序并备份。Windows 和 Linux 请将完整程序解压到新目录，macOS 将应用复制到「应用程序」再替换旧版。卸载时仅移除程序，保留用户数据。

## 安装与升级

已安装 v3.0.10 的用户请先备份配置，再选择同一架构的安装包覆盖升级。Linux 包需要桌面环境。

- **Android** 多数手机选择 ARM64，32 位 ARM 设备选择 ARMv7，x86_64 模拟器选择 x86_64。正式版使用独立于开发版的包名，开发版数据不会自动转入。
- **Windows** 解压整个 ZIP 后运行 `FunClash.exe`。程序未使用 Authenticode 证书签名。
- **macOS** 根据「关于本机」中的芯片选择 Apple Silicon 或 Intel，DMG 和 ZIP 含同一应用。采用临时签名，尚未经过 Apple 公证。
- **Linux** 解压对应架构的 tar.gz 后运行 `./FunClash`，请保留同目录的核心、助手和资源。

[签名演练](https://github.com/farfarfun/funclash/actions/runs/50689400362)使用测试证书。程序无法启动时先核对架构、文件摘要与完整解压情况。Linux 检查 GTK 3、AppIndicator 和 libsecret。遇到系统安全警告请核验来源，不要关闭系统保护。安全模式验证不覆盖真实用户授权弹窗、历史配置升级或 Apple 公证。

## 源码与许可

[原生工程（GPLv3）](https://github.com/farfarfun/funclash-client/tree/v3.0.11) · [控制端（MIT）](https://github.com/farfarfun/funclash-client/tree/v3.0.11/controller) · [路由配置代码](https://github.com/farfarfun/funclash-api/blob/v3.0.11/service/src/routing.rs) · [工作区与构建脚本](https://github.com/farfarfun/funclash-dev/tree/v3.0.11)

固定提交见 commits.txt。附件包含原生工程、控制端和 FunRoute 的许可文本。FunRoute 核心仓库为私有。第三方依赖遵循各自许可。
