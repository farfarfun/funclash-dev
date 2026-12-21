## v3.0.13 更新

- 首页集中显示当前设备、运行状态、配置和节点，可直接启停、添加首个订阅或进入设备管理。手机和大字号布局随可用宽度调整。
- 代理页显示策略组节点数，区分当前生效节点与手动选择。配置页突出当前订阅，刷新后显示结果。
- 工具页重新分组，设备列表显示在线数量，离线时可重试，授权失效时可重新绑定。同步简中、英文、日文和俄文。
- 补充客户端可独立授权的原创贡献及控制端的 MIT 许可文本，原生应用整体仍采用 GPLv3。

## 安装与升级

已安装 v3.0.12 的用户请先备份配置，再选择同一架构的安装包覆盖升级。Linux 包需要桌面环境。

- **Android** 多数手机选择 ARM64，32 位 ARM 设备选择 ARMv7，x86_64 模拟器选择 x86_64。正式版使用独立于开发版的包名，开发版数据不会自动转入。
- **Windows** 解压整个 ZIP 后运行 `FunClash.exe`。程序未使用 Authenticode 证书签名。
- **macOS** 根据「关于本机」中的芯片选择 Apple Silicon 或 Intel，DMG 和 ZIP 含同一应用。采用临时签名，尚未经过 Apple 公证。
- **Linux** 解压对应架构的 tar.gz 后运行 `./FunClash`，请保留同目录的核心、助手和资源。

[13 组界面对照与操作验证](https://github.com/farfarfun/funclash-dev/blob/v3.0.13/docs/ui-3.0.13/README.md)覆盖手机、平板和桌面。模拟服务下首次导入到启动由 5 步减为 4 步。本轮 5,000 节点回放中滚动和搜索帧间隔略有增加。尚未逐机型验证，测试签名不随正式包分发。

## 源码与许可

[原生工程（GPLv3）](https://github.com/farfarfun/funclash-client/tree/v3.0.13) · [控制端（MIT）](https://github.com/farfarfun/funclash-client/tree/v3.0.13/controller) · [路由配置代码](https://github.com/farfarfun/funclash-api/blob/v3.0.13/service/src/routing.rs) · [工作区与构建脚本](https://github.com/farfarfun/funclash-dev/tree/v3.0.13)

固定提交见 commits.txt。附件包含原生工程、控制端和 FunRoute 的许可文本。FunRoute 核心仓库为私有。第三方依赖遵循各自许可。
