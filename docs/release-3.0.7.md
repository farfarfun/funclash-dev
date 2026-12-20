## v3.0.7 更新

- 空订阅、格式错误、超时和提供器刷新失败时保留原有可用配置。批量导入时忽略重复链接。
- 手动选择的节点被移除后显示核心当前选择。自动选择和故障转移策略组跟随核心或远程服务的结果。
- 切换配置时取消旧测速，避免同名节点收到上一份配置的迟到结果。

## 安装与升级

已安装 v3.0.6 的用户请先备份配置，再选择同一架构的安装包覆盖升级。Linux 包需要桌面环境。

- **Android** 多数手机选择 ARM64，32 位 ARM 设备选择 ARMv7，x86_64 模拟器选择 x86_64。正式版使用独立于开发版的包名，开发版数据不会自动转入。
- **Windows** 解压整个 ZIP 后运行 `FunClash.exe`。程序未使用 Authenticode 证书签名。
- **macOS** 根据「关于本机」中的芯片选择 Apple Silicon 或 Intel，DMG 和 ZIP 含同一应用。采用临时签名，尚未经过 Apple 公证。
- **Linux** 解压对应架构的 tar.gz 后运行 `./FunClash`，请保留同目录的核心、助手和资源。

[订阅与测速测试](https://github.com/farfarfun/funclash-client/actions/runs/50670333983)覆盖刷新失败、取消、并发限制和跨配置结果隔离。自动选择与故障转移验证了两端的显示行为，未模拟真实上游链路中断。

## 源码与许可

[原生工程（GPLv3）](https://github.com/farfarfun/funclash-client/tree/v3.0.7) · [控制端（MIT）](https://github.com/farfarfun/funclash-client/tree/v3.0.7/controller) · [路由配置代码](https://github.com/farfarfun/funclash-api/blob/v3.0.7/service/src/routing.rs) · [工作区与构建脚本](https://github.com/farfarfun/funclash-dev/tree/v3.0.7)

固定提交见 commits.txt。附件包含原生工程、控制端和 FunRoute 的许可文本。FunRoute 核心仓库为私有。第三方依赖遵循各自许可。
