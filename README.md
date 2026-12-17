# FunClash 联合开发工作区

FunClash 用同一套 Flutter 界面管理本机和远程服务。可以从 Android、Windows、macOS、Linux 或浏览器连接多台运行 Rust 服务的主机。NAS 安装独立服务即可，无需桌面环境。

| 目录 | 负责内容 |
| --- | --- |
| [apps/funroute](https://github.com/farfarfun/funroute) | FunRoute 代理内核 |
| [apps/funclash](https://github.com/farfarfun/funclash) | Flutter 原生应用、Web 面板、桌面 IPC 和 Android JNI 适配 |
| [apps/funclash-api](https://github.com/farfarfun/funclash-api) | 订阅处理、状态持久化、运行控制、鉴权和 WebSocket API |
| [apps/funclash-cli](https://github.com/farfarfun/funclash-cli) | 命令行入口，可以只启动 API，也可以同时提供面板 |
| [.agents](https://github.com/farfarfun/funclash-agents) | 开发约定与仓库技能 |

## 在 NAS 上使用

从[联合发布页](https://github.com/farfarfun/funclash-dev/releases/latest)下载对应 CPU 的 Linux 一体包和 `SHA256SUMS`。核对校验值后解压到普通用户可写的私有目录，在解压目录运行 `./funclash-cli serve`。仅需远程 API 时可以下载较小的 CLI 包，运行 `./funclash-cli api`。两种模式均使用同一个服务。

首次启动会在 `funclash-data/panel.token` 生成随机管理令牌。默认管理入口是 `http://127.0.0.1:8818/#token=<令牌>`。把占位符替换为文件中的值。令牌等同管理员权限，请勿分享链接或截图。更换令牌时先停止该服务，移走令牌文件，再启动服务。

- 本机代理默认监听 `127.0.0.1:7890`，可用 `FUNCLASH_PROXY_PORT` 改端口。停止代理仍可使用管理面板。
- 跨设备管理建议在 NAS 上配置 HTTPS 反向代理，转发至回环管理端口并保留 Host 和 WebSocket Upgrade。也可以用可信的加密隧道。不要将明文管理端口暴露到公网。
- 在原生客户端打开「工具 → 远程面板」，用加号粘贴该主机的完整管理链接。浏览器可直接打开链接。重复添加其他主机后，点主机名称切换操作对象，勾选多台可确认后批量启停。设备连接只在本次管理会话有效，关闭连接不停止代理。
- 浏览器默认只允许同源连接。例如从 `https://a.example` 的面板控制 B，在 B 上设置 `FUNCLASH_PANEL_ORIGINS=https://a.example` 后重启。多个来源用英文逗号分隔，均需带协议和非默认端口。HTTPS 页面连接的目标也应使用 HTTPS。
- 在目标主机上导入 HTTP 或 HTTPS 订阅地址。每个服务单独保存订阅、节点选择、模式和运行状态。每 15 分钟检查一次，距离上次更新满一天后自动刷新。下载或应用失败时保留之前的配置。
- 独立服务提取订阅节点并使用选择组和默认匹配规则。不会执行订阅内的脚本、导入自定义分流规则、开启 TUN 或迁移旧客户端数据库。原客户端的本机模式继续使用原有配置。

可通过 `FUNCLASH_LISTEN` 指定管理监听地址，通过 `FUNCLASH_WEB` 指定静态资源目录，通过 `FUNCLASH_DATA` 指定独立数据目录。数据目录包含订阅凭据和令牌，必须位于静态目录外，建议仅服务用户可读写。

## 联合开发与发布

```bash
git clone --recurse-submodules https://github.com/farfarfun/funclash-dev.git
cd funclash-dev
git submodule update --init --recursive
```

在各子仓库完成对应修改并推送提交，再由主仓库记录子模块指针。Rust 工作区从固定的 FunRoute 子模块获取内核，客户端单独构建时使用同一版本的 Git 标签。各项目保留各自的许可证。

版本号取自主仓库 Cargo.toml 的 workspace.package.version。先发布对应的 FunRoute 标签，在客户端锁定同一标签并更新 pubspec.yaml，再同步所有子模块指针。GitHub Actions 的 Prepare client release 根据客户端历史生成变更记录。客户端标签触发原生平台打包与签名。API 和 CLI 标签标记对应源码。主仓库的同名标签触发一体包发布，发布前核对四个子仓库的版本和提交。构建、测试、代码生成和打包均在 GitHub Actions 执行。

[原生客户端下载](https://github.com/farfarfun/funclash/releases/latest) · [内核下载](https://github.com/farfarfun/funroute/releases/latest) · [联合构建记录](https://github.com/farfarfun/funclash-dev/actions)
