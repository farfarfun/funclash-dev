## v3.0.8 更新

- 检查更新时只推荐更高的正式版本，按系统和处理器匹配八种安装包，区分 Intel Mac 与 Apple Silicon。
- 下载支持取消、重试。文件长度和 SHA-256 校验通过后才可保存，安装仍需手动确认。
- 架构未知、包超过 256 MiB、缺少摘要或 API 限流时可前往正式下载页。

## 安装与升级

已安装 v3.0.7 的用户请先备份配置，再选择同一架构的安装包覆盖升级。Linux 包需要桌面环境。

- **Android** 多数手机选择 ARM64，32 位 ARM 设备选择 ARMv7，x86_64 模拟器选择 x86_64。正式版使用独立于开发版的包名，开发版数据不会自动转入。
- **Windows** 解压整个 ZIP 后运行 `FunClash.exe`。程序未使用 Authenticode 证书签名。
- **macOS** 根据「关于本机」中的芯片选择 Apple Silicon 或 Intel，DMG 和 ZIP 含同一应用。采用临时签名，尚未经过 Apple 公证。
- **Linux** 解压对应架构的 tar.gz 后运行 `./FunClash`，请保留同目录的核心、助手和资源。

[下载回归](https://github.com/farfarfun/funclash-client/actions/runs/50666160181)使用模拟响应验证架构匹配、来源、版本、取消和摘要错误，未实测八种设备的覆盖安装。

## 源码与许可

[原生工程（GPLv3）](https://github.com/farfarfun/funclash-client/tree/v3.0.8) · [控制端（MIT）](https://github.com/farfarfun/funclash-client/tree/v3.0.8/controller) · [路由配置代码](https://github.com/farfarfun/funclash-api/blob/v3.0.8/service/src/routing.rs) · [工作区与构建脚本](https://github.com/farfarfun/funclash-dev/tree/v3.0.8)

固定提交见 commits.txt。附件包含原生工程、控制端和 FunRoute 的许可文本。FunRoute 核心仓库为私有。第三方依赖遵循各自许可。
