## v3.0.12 更新

- 原生应用与远程面板共用节点名称渲染和搜索匹配逻辑，减少两端显示和筛选结果不一致的问题。
- 保留各自导航、返回行为和服务生命周期。无需迁移现有配置。
- 增加设备管理页四语言、明暗主题、双倍字号节点标签和导航回归检查。

## 安装与升级

已安装 v3.0.11 的用户请先备份配置，再选择同一架构的安装包覆盖升级。Linux 包需要桌面环境。

- **Android** 多数手机选择 ARM64，32 位 ARM 设备选择 ARMv7，x86_64 模拟器选择 x86_64。正式版使用独立于开发版的包名，开发版数据不会自动转入。
- **Windows** 解压整个 ZIP 后运行 `FunClash.exe`。程序未使用 Authenticode 证书签名。
- **macOS** 根据「关于本机」中的芯片选择 Apple Silicon 或 Intel，DMG 和 ZIP 含同一应用。采用临时签名，尚未经过 Apple 公证。
- **Linux** 解压对应架构的 tar.gz 后运行 `./FunClash`，请保留同目录的核心、助手和资源。

[控制端回归](https://github.com/farfarfun/funclash-dev/actions/runs/50698113005)与[维护目录](https://github.com/farfarfun/funclash-dev/blob/v3.0.12/docs/shared-ui.md)列出验证范围和仍需两端同步的代码。桌面启动检查使用安全模式副本，测试签名不随正式包分发。

## 源码与许可

[原生工程（GPLv3）](https://github.com/farfarfun/funclash-client/tree/v3.0.12) · [控制端（MIT）](https://github.com/farfarfun/funclash-client/tree/v3.0.12/controller) · [路由配置代码](https://github.com/farfarfun/funclash-api/blob/v3.0.12/service/src/routing.rs) · [工作区与构建脚本](https://github.com/farfarfun/funclash-dev/tree/v3.0.12)

固定提交见 commits.txt。附件包含原生工程、控制端和 FunRoute 的许可文本。FunRoute 核心仓库为私有。第三方依赖遵循各自许可。
