## v3.0.6 更新

- 远程面板进入后台或最后一个实时流量监听器退出时暂停流量推送，恢复后重新订阅。设备连接仍保留，切换设备时各自维护订阅。
- 节点搜索复用已经整理过的搜索文本，纯文本节点名省去表情分段处理。

## 安装与升级

已安装 v3.0.5 的用户请先备份配置，再选择同一架构的安装包覆盖升级。Linux 包需要桌面环境。

- **Android** 多数手机选择 ARM64，32 位 ARM 设备选择 ARMv7，x86_64 模拟器选择 x86_64。正式版使用独立于开发版的包名，开发版数据不会自动转入。
- **Windows** 解压整个 ZIP 后运行 `FunClash.exe`。程序未使用 Authenticode 证书签名。
- **macOS** 根据「关于本机」中的芯片选择 Apple Silicon 或 Intel，DMG 和 ZIP 含同一应用。采用临时签名，尚未经过 Apple 公证。
- **Linux** 解压对应架构的 tar.gz 后运行 `./FunClash`，请保留同目录的核心、助手和资源。

[5,000 节点同机对照](https://github.com/farfarfun/funclash-dev/actions/runs/50667585667)中，隐藏 3 秒的流量推送从 12 帧降为 0，恢复后收到 12 帧。滚动帧耗时 p95 从 283.4 ms 降至 250 ms，切组最大帧耗时从 300 ms 增至 316.6 ms。浏览器结果不代表真机功耗或稳定加速幅度。

## 源码与许可

[原生工程（GPLv3）](https://github.com/farfarfun/funclash-client/tree/v3.0.6) · [控制端（MIT）](https://github.com/farfarfun/funclash-client/tree/v3.0.6/controller) · [路由配置代码](https://github.com/farfarfun/funclash-api/blob/v3.0.6/service/src/routing.rs) · [工作区与构建脚本](https://github.com/farfarfun/funclash-dev/tree/v3.0.6)

固定提交见 commits.txt。附件包含原生工程、控制端和 FunRoute 的许可文本。FunRoute 核心仓库为私有。第三方依赖遵循各自许可。
