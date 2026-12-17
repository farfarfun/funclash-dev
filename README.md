# FunClash 联合开发工作区

FunClash 支持在 Android、Windows、macOS 和 Linux 上运行本机代理，也支持从原生应用或浏览器管理多台 NAS 和服务器。NAS 只需安装独立服务，无需桌面环境。

## 当前架构

**Flutter 负责交互，Rust 服务管理每台主机，FunRoute 处理代理流量。** 关闭远程面板后，各主机仍能独立转发流量和刷新订阅。

### 一控多

```mermaid
flowchart TB
    App["Android / Windows / macOS / Linux"] --> Panel["Flutter 远程面板"]
    Browser["浏览器"] --> Panel
    Panel <-->|"WebSocket /bridge"| A["NAS A · funclash-cli serve"]
    Panel <-->|"WebSocket /bridge"| B["主机 B · funclash-cli api"]
    A --> CoreA["A 的 FunRoute 和代理端口"]
    B --> CoreB["B 的 FunRoute 和代理端口"]
    A -.->|"手动备份"| DAV[("可选 WebDAV 订阅清单")]
    DAV -.->|"手动或定时拉取"| B
```

例如，浏览器从 NAS A 加载面板后，可以同时连接 A 和 B。面板为每台主机建立独立的 WebSocket 会话，使用协议 v2 和该主机的令牌鉴权，接收状态和流量更新。批量操作并行发送，分别显示结果。B 的管理请求和代理流量都无需经过 A。

### 仓库与模块

主仓库 `funclash-dev` 通过 Git 子模块锁定四个产品仓库的提交，用根目录的 Cargo 工作区和 GitHub Actions 统一构建、测试和发布。

| 仓库或目录 | 职责 | 关键入口 |
| --- | --- | --- |
| [apps/funclash](https://github.com/farfarfun/funclash) | Flutter 原生应用和 Web 面板，共用远程设备管理界面和协议客户端 | `lib/views/remote_panel.dart`、`lib/remote/` |
| `apps/funclash/core` | 原生客户端专用的 Rust 包 `funclash-core`，把配置、代理选择和启停命令转换为内核调用，提供桌面 IPC 和 Android JNI 入口 | `src/lib.rs`、`src/main.rs`、`src/android.rs` |
| [apps/funclash-cli](https://github.com/farfarfun/funclash-cli) | 解析启动参数和环境变量。`serve` 提供 Web 面板和 API，`api` 仅提供 API | `src/main.rs` |
| [apps/funclash-api](https://github.com/farfarfun/funclash-api) | 托管可选的 Web 静态资源，校验来源与令牌，处理 WebSocket 命令和推送 | `src/lib.rs` |
| `apps/funclash-api/service` | Rust 包 `funclash-service`，管理订阅、节点选择、代理模式、启停、定时刷新和 WebDAV 同步 | `src/lib.rs`、`src/profiles.rs`、`src/webdav.rs` |
| [apps/funroute](https://github.com/farfarfun/funroute) | Rust 代理内核，负责订阅解析、规则匹配、DNS、代理组和网络转发 | `HOST_API.md`、`src/` |

开发约定和仓库技能由独立的 [.agents](https://github.com/farfarfun/funclash-agents) 子模块维护。

### 许可与构建边界

| 组件 | 当前分支 | 发布范围 |
| --- | --- | --- |
| `funclash-dev`、`funclash-api`、`funclash-service`、`funclash-cli` | MIT | 联合开发工具和独立 Rust 服务 |
| `funroute` | 公开基线 v1.2.0 为 MIT | 后续私有开发计划见[核心与客户端迁移](docs/funroute-private.md) |
| `funclash`、`funclash-core`、Flutter Web 面板 | GPLv3 | 现有客户端保留原许可，独立重写并核对来源后再切换到 MIT |

独立服务直接使用 FunRoute 的 Rust 宿主接口。只需检出 `apps/funroute`、`apps/funclash-api` 和 `apps/funclash-cli` 即可构建。下载纯 CLI 包可独立部署 API。一体包还含单独授权的 Web 面板。已发布版本和第三方组件保留原许可。

### 运行方式与数据归属

| 场景 | 调用路径 | 谁保存状态 |
| --- | --- | --- |
| 桌面本机代理 | Flutter → Unix 套接字或 Windows 命名管道 → 独立的 Rust Core 进程 → FunRoute | 本机应用管理配置、数据库和 Core 进程 |
| Android 本机代理 | Flutter → Android 服务 → JNI → Rust Core → FunRoute | 本机应用保存配置，Android 服务管理 VPN 生命周期 |
| 原生应用内置网页面板 | 浏览器 → 应用内的 `PanelHost` → 本机配置、数据库、文件与 Core 接口 | 数据归原生应用，面板随应用运行 |
| NAS 或服务器 | Flutter 远程面板 → `funclash-api` → `funclash-service` → FunRoute | 每台服务在自己的 `FUNCLASH_DATA` 目录保存令牌和 `profiles.json` |

独立部署时，CLI、API、服务逻辑和内核都在 **一个 Rust 进程** 里。管理端口默认是 `127.0.0.1:8818`，代理端口默认是 `127.0.0.1:7890`。管理连接传递命令、状态和流量统计，实际代理请求由目标主机上的 FunRoute 转发。

**WebDAV 只共享订阅名称和地址。** 每台服务自行下载节点，保留自己的当前订阅、节点选择、模式和启停状态。共享清单由当前开发分支新增，已发布的 `v1.2.0` 不含此功能。配置方法见[用 WebDAV 给多台设备分发订阅](#用-webdav-给多台设备分发订阅)。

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

## 用 WebDAV 给多台设备分发订阅

1. 在远程面板打开「WebDAV 订阅 → 设置」，填入已有的 WebDAV 目录、账号和密码。勾选多台服务可以一次配置，发送前核对设备列表。跨设备管理链接和 WebDAV 地址都要使用 HTTPS，回环地址可用 HTTP。
2. 在一台已有订阅的服务上选「备份订阅」，确认后会把订阅名称和地址写入该目录的 `FunClash/subscriptions-v1.json`。只有单机手动备份可以覆盖清单。空清单无法上传。
3. 在另一台服务上点「恢复订阅」，或勾选多台已配置的服务一起恢复。各服务从自己的 WebDAV 目录读取清单，按地址去重，只添加缺少的订阅。首次导入会选中第一项，代理保持停止。已有订阅、节点选择、模式和启停状态保持不变。单台设备只要有一条新订阅下载或校验失败，这次就不会添加任何订阅，其他设备独立完成。
4. 需要持续接收新增订阅的服务可开启自动检查。默认关闭，开启后服务启动时和每 15 分钟拉取一次。清单中移除的地址会保留在设备上。若只在设备上删除，下一次拉取会重新添加。移除凭据会停止该服务的自动拉取，保留远端文件和已导入的订阅。

清单包含明文订阅链接，服务会访问清单中的地址。请限制读写权限，优先给接收设备使用只读账号。各服务将 WebDAV 密码明文保存在私有数据目录的 `profiles.json`。管理端不会保存这些远程凭据。新清单不读取或改写旧版 ZIP 和数据库备份。

## 联合开发与发布

```bash
git clone --recurse-submodules https://github.com/farfarfun/funclash-dev.git
cd funclash-dev
git submodule update --init --recursive
```

在各子仓库完成对应修改并推送提交，再由主仓库记录子模块指针。Rust 工作区从固定的 FunRoute 子模块获取内核，客户端单独构建时使用同一版本的 Git 标签。各项目保留各自的许可证。

版本号取自主仓库 Cargo.toml 的 workspace.package.version。先发布对应的 FunRoute 标签，在客户端锁定同一标签并更新 pubspec.yaml，再同步所有子模块指针。GitHub Actions 的 Prepare client release 根据客户端历史生成变更记录。客户端标签触发原生平台打包与签名。API 和 CLI 标签标记对应源码。主仓库的同名标签触发一体包发布，发布前核对四个子仓库的版本和提交。构建、测试、代码生成和打包均在 GitHub Actions 执行。

[原生客户端下载](https://github.com/farfarfun/funclash/releases/latest) · [内核下载](https://github.com/farfarfun/funroute/releases/latest) · [联合构建记录](https://github.com/farfarfun/funclash-dev/actions)
