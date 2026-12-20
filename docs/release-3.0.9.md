## v3.0.9 更新

- 在「备份与恢复」中选择「从备份导入订阅」。预览按备份顺序列出新增、冲突和跳过的编号，确认前可取消。
- 仅添加附有可校验配置文件的普通 HTTP(S) 订阅，保留名称、链接、编号、节点选择与上次更新时间。新订阅默认关闭自动更新。
- 编号、链接、名称或文件冲突时保留本机数据。脚本、密钥、全局设置和远程服务加密库不在迁移范围。写入前生成临时本机备份，数据库失败时撤回新增文件。请自行保留原始备份并保护其中的访问凭据。

## 安装与升级

已安装 v3.0.8 的用户请先备份配置，再选择同一架构的安装包覆盖升级。Linux 包需要桌面环境。

- **Android** 多数手机选择 ARM64，32 位 ARM 设备选择 ARMv7，x86_64 模拟器选择 x86_64。正式版使用独立于开发版的包名，开发版数据不会自动转入。
- **Windows** 解压整个 ZIP 后运行 `FunClash.exe`。程序未使用 Authenticode 证书签名。
- **macOS** 根据「关于本机」中的芯片选择 Apple Silicon 或 Intel，DMG 和 ZIP 含同一应用。采用临时签名，尚未经过 Apple 公证。
- **Linux** 解压对应架构的 tar.gz 后运行 `./FunClash`，请保留同目录的核心、助手和资源。

[迁移回归](https://github.com/farfarfun/funclash-client/actions/runs/50667825133)覆盖取消、损坏文件、配置校验失败、数据库写入失败及重复导入，使用脱敏的本机备份样本。

## 源码与许可

[原生工程（GPLv3）](https://github.com/farfarfun/funclash-client/tree/v3.0.9) · [控制端（MIT）](https://github.com/farfarfun/funclash-client/tree/v3.0.9/controller) · [路由配置代码](https://github.com/farfarfun/funclash-api/blob/v3.0.9/service/src/routing.rs) · [工作区与构建脚本](https://github.com/farfarfun/funclash-dev/tree/v3.0.9)

固定提交见 commits.txt。附件包含原生工程、控制端和 FunRoute 的许可文本。FunRoute 核心仓库为私有。第三方依赖遵循各自许可。
