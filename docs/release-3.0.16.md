## v3.0.16 更新

- **活动连接**　远程面板按主机、路由、类型或端口搜索时，新版主机会先筛选全部活动连接，再按每页最多 200 条返回。滚动到底部可继续加载。搜索词会通过已认证的连接发送给主机。旧主机沿用原有查询方式。
- **连接速率**　桌面、Android 和远程主机共用 Rust 采样和排序逻辑。首次按流量排序，之后至少间隔 500 毫秒采样一次，同一速率档内尽量保持位置。
- **节点列表**　节点未变化时，主机复用结构摘要，客户端复用解析结果和分组。两万节点的单次 Web 回放中，无变化刷新时渲染线程任务耗时从 168.5 毫秒降至 1.1 毫秒。只改选择时耗时基本持平，较小规模的首次加载仍有波动。
- **配置预览与导入**　原生预览和应用共用 Rust 规则拼装逻辑，遇到不支持的多行规则时回退到 Dart。自定义导入批量处理重名节点与策略组，并同步更新规则和拨号代理引用。
- **运行环境**　升级到 Flutter 3.50.3 和 Dart 3.14.3，同步更新数据库、文件选择、网络状态和备份相关依赖。

## 安装与升级

从 v3.0.15 升级前请备份配置，选择相同平台和架构的正式包。

- **Android** 多数手机选择 ARM64，32 位 ARM 设备选择 ARMv7，x86_64 模拟器选择 x86_64。开发版和正式版的数据相互独立。
- **Windows** 解压整个 ZIP 后运行 `FunClash.exe`。当前未使用受信任的 Authenticode 证书签名。
- **macOS** 按芯片选择 Apple Silicon 或 Intel。DMG 和 ZIP 含同一应用，使用临时签名，尚未经过 Apple 公证。
- **Linux** 解压对应架构的 tar.gz 后运行 `./FunClash`，请保留同目录的核心、助手和资源。

[八目标构建与桌面启动检查](https://github.com/farfarfun/funclash-client/actions/runs/50955628083)及 [Android 签名与对齐检查](https://github.com/farfarfun/funclash/actions/runs/50963039838)已通过。[Android 14 x64 模拟器升级测试](https://github.com/farfarfun/funclash-dev/actions/runs/50963201811)验证了从 v3.0.15 覆盖安装后配置文件与节点选择保留。尚未覆盖全部真机和实际网络环境。

[本轮任务和验收记录](https://github.com/farfarfun/funclash-dev/issues/14) · [节点压力回放](https://github.com/farfarfun/funclash-dev/actions/runs/50953044489)

## 源码与许可

[原生客户端](https://github.com/farfarfun/funclash-client/tree/v3.0.16) · [控制端](https://github.com/farfarfun/funclash-client/tree/v3.0.16/controller) · [共享 Rust 模块](https://github.com/farfarfun/funclash-api/tree/v3.0.16/common) · [工作区及构建脚本](https://github.com/farfarfun/funclash-dev/tree/v3.0.16)

FunClash 自有代码采用 MIT 许可。上游代码、第三方组件及资源遵循各自的许可。FunRoute 核心仓库为私有。附件包含许可文本、固定提交清单与 SHA-256 校验值。
