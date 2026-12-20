## v3.0.4 更新

- 在「工具 → 远程面板」重新添加同一地址时，客户端会先校验证书和授权。新连接失败后仍保留原来的设备和凭据。
- Windows 和 Linux 现在使用系统安全存储保存远程设备。若提示无法读写，请先解锁系统钥匙环，再点「重试」。Linux 需要支持 Secret Service 的钥匙环。
- 解锁前也能打开远程面板。未成功保存的修改只保留在当前进程中，请在退出前完成重试。

## 安装与升级

已安装 v3.0.3 的用户请先备份配置，再选择同一架构的安装包覆盖升级。Linux 包需要桌面环境。

- **Android** 多数手机选择 ARM64，32 位 ARM 设备选择 ARMv7，x86_64 模拟器选择 x86_64。正式版使用独立于开发版的包名，开发版数据不会自动转入。
- **Windows** 解压整个 ZIP 后运行 `FunClash.exe`。程序未使用 Authenticode 证书签名。
- **macOS** 根据「关于本机」中的芯片选择 Apple Silicon 或 Intel，DMG 和 ZIP 含同一应用。采用临时签名，尚未经过 Apple 公证。
- **Linux** 解压对应架构的 tar.gz 后运行 `./FunClash`，请保留同目录的核心、助手和资源。

[控制端回归](https://github.com/farfarfun/funclash-dev/actions/runs/50660478964) 覆盖凭据替换、证书变化、删除及存储异常。[四平台系统安全存储测试](https://github.com/farfarfun/funclash-dev/actions/runs/50660349261)已验证跨进程保存、读取和删除。Android 使用模拟器，未完成所有平台的真机升级验证。

## 源码与许可

[原生工程（GPLv3）](https://github.com/farfarfun/funclash-client/tree/v3.0.4) · [控制端（MIT）](https://github.com/farfarfun/funclash-client/tree/v3.0.4/controller) · [路由配置代码](https://github.com/farfarfun/funclash-api/blob/v3.0.4/service/src/routing.rs) · [工作区与构建脚本](https://github.com/farfarfun/funclash-dev/tree/v3.0.4)

固定提交见 commits.txt。附件包含原生工程、控制端和 FunRoute 的许可文本。FunRoute 核心仓库为私有。第三方依赖遵循各自许可。
