## v3.0.10 更新

- 在设备管理页预览远程模式、配置和选择数量、自动更新状态及服务能力。预览隐藏配置名称、节点、链接和访问凭据。
- 外部资源菜单可查看类型、数量和更新时间，单项刷新有完成反馈。旧服务缺少相关能力时会提示。
- 批量命令按设备显示完成、失败或跳过。重试仅针对失败设备，连接变化后需要重新发起操作。

## 安装与升级

已安装 v3.0.9 的用户请先备份配置，再选择同一架构的安装包覆盖升级。Linux 包需要桌面环境。

- **Android** 多数手机选择 ARM64，32 位 ARM 设备选择 ARMv7，x86_64 模拟器选择 x86_64。正式版使用独立于开发版的包名，开发版数据不会自动转入。
- **Windows** 解压整个 ZIP 后运行 `FunClash.exe`。程序未使用 Authenticode 证书签名。
- **macOS** 根据「关于本机」中的芯片选择 Apple Silicon 或 Intel，DMG 和 ZIP 含同一应用。采用临时签名，尚未经过 Apple 公证。
- **Linux** 解压对应架构的 tar.gz 后运行 `./FunClash`，请保留同目录的核心、助手和资源。

[多设备回归](https://github.com/farfarfun/funclash-dev/actions/runs/50673299796)使用两台模拟服务和一个离线目标，验证部分失败、重试、移除设备和切换焦点。

## 源码与许可

[原生工程（GPLv3）](https://github.com/farfarfun/funclash-client/tree/v3.0.10) · [控制端（MIT）](https://github.com/farfarfun/funclash-client/tree/v3.0.10/controller) · [路由配置代码](https://github.com/farfarfun/funclash-api/blob/v3.0.10/service/src/routing.rs) · [工作区与构建脚本](https://github.com/farfarfun/funclash-dev/tree/v3.0.10)

固定提交见 commits.txt。附件包含原生工程、控制端和 FunRoute 的许可文本。FunRoute 核心仓库为私有。第三方依赖遵循各自许可。
