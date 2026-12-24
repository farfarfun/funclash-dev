## v3.0.22 更新

- **配置与订阅** 手动更新可先比较节点、策略组、规则和 DNS，再决定是否保存。编辑时可查看配置来源、字段错误并离线试跑规则。订阅和提供器支持条件请求，内容不变时保留上一次有效回退。
- **VPN 与系统网络** Android 和鸿蒙支持设置隧道地址及 DNS。网络自检区分端口占用、网段冲突、授权失败和代理残留。macOS 过滤隧道自身的 DNS，Linux 桌面支持自动重定向和按 MAC 排除。
- **流量与连接** 按日期查看流量趋势、代理占比和高峰时段的排行。敏感维度历史默认关闭，可以设置保留时间并清除。连接详情列出可观测的请求阶段、命中规则和实际出口，支持复制脱敏报告。订阅余额预测使用服务商的配额记录。
- **Smart 选路** 查看切换原因和节点质量变化。可临时固定节点 15 分钟，失效时恢复自动选择。所有成员不可用时会拒绝转发。
- **首页与多设备** 增加出口质量和内存历史等卡片，重新分组工具入口，改进设备筛选、刷新反馈、键盘操作和读屏标签。

## Linux 可选组网

使用前先安装官方 Tailscale 软件包，启动当前配置，在工具页打开 Tailscale 并按提示登录。只处理发往组网 IP 的 TCP 请求，其他地址沿用原有策略。组网 UDP 不转发。使用独立的临时会话，不导入系统账号。停止、切换配置或退出后清除会话。

当前仅支持 Linux 桌面。启用前请关闭 TUN 和局域网共享，移除额外监听，检查已有 tailscale0 网卡及 Fake-IP 地址冲突。安装包不包含 Tailscale 客户端和守护进程。[Tailscale 许可](https://github.com/tailscale/tailscale/blob/main/LICENSE)

## 安装与升级

建议升级前先做本机备份。请另行保管 WebDAV 凭据、代理认证和控制口令。面板的 WebDAV 加密清单用于同步标准 URL 订阅及其设置，依赖本机密钥、文件或脚本的订阅请使用本机备份。升级后请重新加载浏览器面板。

Android 选 ARM64，Linux 选 x64 或 ARM64，Windows 选 x64，macOS 选 Apple Silicon。Windows 与 macOS 安装包可能稍后加入同一版本。Windows 暂无受信任签名，macOS 使用临时签名，未经 Apple 公证。

鸿蒙 ARM64 提供签名 HAP。手机安装须符合华为分发要求，直接下载 HAP 不保证能安装。启用本机 VPN 前请阅读[使用说明](https://github.com/farfarfun/funclash-dev/blob/v3.0.22/docs/harmony-local.md)。本版跳过真机验收，鸿蒙系统授权、分应用路由和切网后的实际转发仍需实机验证。

请使用 SHA256SUMS 核对下载文件。[验收与发布记录](https://github.com/farfarfun/funclash-dev/issues/20)

## 源码与许可

[客户端](https://github.com/farfarfun/funclash-client/tree/v3.0.22) · [Rust 服务](https://github.com/farfarfun/funclash-api/tree/v3.0.22) · [工作区](https://github.com/farfarfun/funclash-dev/tree/v3.0.22)

FunClash 自有代码采用 MIT 许可。上游代码、第三方组件和资源遵循各自的许可。FunRoute 核心仓库为私有。
