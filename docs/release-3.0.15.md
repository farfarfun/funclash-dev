## v3.0.15 更新

- **端口冲突**　本机代理端口被占用时，错误提示可直接切换到下一端口，例如从 7890 换到 7891。仅当端口与设置唯一对应、下一端口在允许范围内且未分配时显示按钮。点击会检查可用性，不会结束其他程序。若代理已经停止，请重新启动。手动指定代理地址的应用也需同步修改端口。
- **订阅与规则**　原生端与远程服务能识别大小写不同的流量字段、小数和科学计数法，异常到期时间不会导致页面报错。附加规则只替换策略目标中的 `MATCH`，保留子规则名、正则内容和参数。自动生成的策略组会避开重名节点。
- **节点列表**　延迟相同的节点保留原顺序。嵌套策略组复用已经解析的结果，循环引用不再导致无限递归。节点和选中项均未变化时，新版主机只返回确认信息。
- **连接与日志**　新版远程主机按采样速率排列活动连接，支持在分页前筛选 DNS 记录。日志可同时筛选多个级别。摘要 ZIP 只包含分钟、级别和数量，完整日志仍可能包含敏感内容。
- **自动更新与恢复**　远程自动刷新失败后会逐步延长重试间隔。关闭自动更新后，未完成的计划任务不会覆盖当前订阅。相同的资源内容不再触发核心重载。WebDAV 恢复过程中若本机增删订阅或修改来源，请核对列表后重新恢复。
- **下载与诊断**　同一下载任务重试前会重新校验已有完整文件的 SHA-256。服务诊断减少慢请求造成的等待，出口 IP 查询会跳过无效响应。旧配置迁移隔离脚本、订阅和规则的编号，修正 IPv6 及路由前缀解析。

远程连接排名、DNS 服务端筛选和增量刷新需要新版主机。旧主机仍可使用原有查询方式。新版面板通过认证连接向支持筛选的主机提交 DNS 搜索词。

## 安装与升级

从 v3.0.14 升级前请备份配置，选择相同平台和架构的正式包。

- **Android** 多数手机选择 ARM64，32 位 ARM 设备选择 ARMv7，x86_64 模拟器选择 x86_64。开发版和正式版的数据相互独立。
- **Windows** 解压整个 ZIP 后运行 `FunClash.exe`。当前未使用受信任的 Authenticode 证书签名。
- **macOS** 按芯片选择 Apple Silicon 或 Intel。DMG 和 ZIP 含同一应用，使用临时签名，尚未经过 Apple 公证。
- **Linux** 解压对应架构的 tar.gz 后运行 `./FunClash`，请保留同目录的核心、助手和资源。

[八目标构建与桌面启动检查](https://github.com/farfarfun/funclash-client/actions/runs/50835511295)及 [Android 签名与对齐检查](https://github.com/farfarfun/funclash/actions/runs/50842700990)已通过。[Android 14 x64 模拟器升级测试](https://github.com/farfarfun/funclash-dev/actions/runs/50842919482)验证了从 v3.0.14 覆盖安装后配置文件与节点选择保留。尚未覆盖全部真机和实际网络环境。

[本轮任务和验收记录](https://github.com/farfarfun/funclash-dev/issues/13) · [节点压力回放](https://github.com/farfarfun/funclash-dev/actions/runs/50826819089)

## 源码与许可

[原生客户端](https://github.com/farfarfun/funclash-client/tree/v3.0.15) · [控制端](https://github.com/farfarfun/funclash-client/tree/v3.0.15/controller) · [共享 Rust 模块](https://github.com/farfarfun/funclash-api/tree/v3.0.15/common) · [工作区及构建脚本](https://github.com/farfarfun/funclash-dev/tree/v3.0.15)

FunClash 自有代码采用 MIT 许可。上游代码、第三方组件及资源遵循各自的许可。FunRoute 核心仓库为私有。附件包含许可文本、固定提交清单与 SHA-256 校验值。
