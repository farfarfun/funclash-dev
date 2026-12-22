## v3.0.17 更新

- **更新提醒**　客户端在当前系统和架构的安装包可用后提醒。手动检查可查看等待状态。Windows、Apple Silicon 和 Intel Mac 的安装包可能稍后补入同一正式版本。
- **节点与策略组**　切换节点时复用未变的分组和搜索结果。大列表在原生端批量按延迟稳定排序。Web 端合并连续搜索输入，清空搜索立即生效。
- **活动连接**　滚动后继续按游标读取，短时间内可接着浏览上一份快照。快照过期时重新加载。离开活动页面后减少后台刷新。
- **导入与预览**　处理同名节点时保留凭据差异，并同步更新策略组、拨号代理、规则和 DNS 引用。原生配置预览与应用共用规则合并逻辑。
- **桌面恢复**　启动时检查上次记录的本机代理，保留已更换的代理地址和仍在监听的端口。macOS 恢复 DNS 前核对当前服务器列表，避免覆盖外部更改。
- **隐私与备份**　日志摘要只包含分钟、级别和条数。新备份排除 WebDAV 账户，恢复时检查本地并发修改。原始日志和订阅仍可能含有敏感信息，请妥善保管。远程主机所有者可通过 `panel.audit` 查询最近 128 条变更操作，记录随进程退出清空。

## 安装与验证

从 v3.0.16 升级前请备份配置，并选择与设备架构匹配的安装包。

- **Android**　多数手机选择 ARM64，32 位设备选择 ARMv7，x86_64 模拟器选择 x86_64。
- **Linux**　完整解压 tar.gz 后运行 `./FunClash`，保留同目录的核心、助手和资源。
- **Windows**　完整解压 ZIP 后运行 `FunClash.exe`。当前没有受 Windows 信任的代码签名证书。
- **macOS**　按芯片选择 Apple Silicon 或 Intel。应用使用临时签名，尚未经过 Apple 公证。

可用 `SHA256SUMS` 核对摘要，也可按[下载验证说明](https://github.com/farfarfun/funclash#验证下载)核对 GitHub 发布工作流身份。模拟证书仅用于测试签名流程。

[验收进度和实测范围](https://github.com/farfarfun/funclash-dev/issues/15) · [Web 大列表对照](https://github.com/farfarfun/funclash-dev/actions/runs/51001705074) · [连接快照压力回放](https://github.com/farfarfun/funclash-dev/actions/runs/51004004092)

## 源码与许可

[原生客户端和控制端](https://github.com/farfarfun/funclash-client/tree/v3.0.17) · [共享 Rust 模块](https://github.com/farfarfun/funclash-api/tree/v3.0.17/common) · [工作区与构建脚本](https://github.com/farfarfun/funclash-dev/tree/v3.0.17)

FunClash 自有代码采用 MIT 许可。上游代码、第三方组件和资源遵循各自的许可。FunRoute 核心仓库为私有。附件包含许可文本、固定提交清单和 SHA-256 校验值。
