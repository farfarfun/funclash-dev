# FunClash 联合开发工作区

用一套 Flutter 界面管理本机和多台 FunClash 主机。Mac 可以托管本机代理和可选的网页面板，Linux 服务器无需桌面环境，Android 可以同时使用本机 VPN 和管理其他主机。

[下载发布版本](https://github.com/farfarfun/funclash/releases/latest) · [技术债与真机验证范围](docs/technical-debt.md)

新版从新的数据目录开始，请重新导入订阅地址。

## 当前架构

`funclash-dev` 通过 `apps/` 下的五个 Git 子模块锁定源码。前端、宿主和代理内核有各自的入口，产品组装只选择需要的组件。

| 仓库 | 职责 | 主要入口 |
| --- | --- | --- |
| [funclash-client](apps/funclash-client) | Flutter 原生界面与 Web 面板、设备会话、批量操作、本机连接适配 | `lib/views/`、`lib/remote/`、`lib/core/` |
| [funclash](apps/funclash) | 产品组装、平台配置及 Android 授权接线 | `native.sh`、`linux.sh`、`macos/`、`android/` |
| [funclash-cli](apps/funclash-cli) | Linux 服务入口、桌面子进程、局域网 HTTPS 与证书 | `src/main.rs`、`src/lan.rs` |
| [funclash-api](apps/funclash-api) | WebSocket 鉴权、命令和事件、可选静态资源、订阅和 WebDAV、Android VPN 宿主 | `src/lib.rs`、`service/`、`android/` |
| funroute（私有） | 订阅解析、规则、DNS、代理组、监听器和流量转发 | `HOST_API.md`、`src/` |

```mermaid
flowchart TB
    UI["funclash-client · Flutter"] --> Mac["Mac · 托管 CLI"]
    UI --> Android["Android · VPN 服务"]
    UI -->|HTTPS / WSS| LAN["Mac 或 Linux · CLI 局域网入口"]
    Browser["浏览器"] -->|加载可选 Web 面板| LAN
    Mac --> API["funclash-api · 每台主机独立运行"]
    Android --> API
    LAN --> API
    API --> State["funclash-service · 订阅、节点和启停"]
    State --> Core["funroute · 本机代理和转发"]
    State <-->|可选订阅清单| DAV[("WebDAV")]
```

每台主机独立保存配置和运行状态。管理端通过协议 v2 的 `/bridge` 与各服务直接建立会话，传递管理命令、状态和流量统计。代理流量由目标主机转发。断开管理连接后，独立服务继续运行。桌面托管的 CLI 随应用退出。

## 产品组合

| 部署 | Flutter 原生界面 | 本机服务 | Web 面板 |
| --- | --- | --- | --- |
| Mac 一体版 `macos` | 有 | CLI | 内置，局域网共享默认关闭 |
| Mac 精简版 `macos-lite` | 有 | CLI | 可后装 |
| Linux 一体包 | 无 | CLI | 随包提供 |
| Linux CLI 包 | 无 | CLI | 可后装 |
| Android 一体版 `android` | 有 | VPN 服务托管 Rust API | 无 |
| `macos-controller`、`android-controller` | 有 | 无 | 无 |
| Web 独立包 | 浏览器打开 | 连接已有服务 | 静态文件 |

### Mac

启动一体版后，桌面端通过私有管道启动随包的 CLI 并连接回环管理端口。在「本机服务」导入订阅、选择节点并启动。将需要代理的应用或 macOS 网络设置中的 HTTP 或 SOCKS5 代理指向 `127.0.0.1:7890`。应用不会自动改写系统网络设置。

需要其他设备管理时，打开局域网管理并选择一个内网 IPv4 地址。复制专属管理链接，用浏览器打开或在 Android 端添加。关闭共享会断开共享连接，本机代理继续运行。精简版可通过 HTTPS API 接受原生客户端管理。需要网页时，将同版本面板解压到应用支持目录的 `web/` 下，确保存在 `web/index.html`，再重启应用。无需修改已签名的应用包。

### Linux 服务器与 NAS

在一体包目录下用普通用户启动，下面的地址需要换成服务器自己的内网 IPv4 地址。

```bash
./funclash-cli lan 192.168.1.20
```

在服务器上私下读取 `funclash-data/panel.link`，用其中的完整链接访问网页或添加设备。只有管理入口监听所选地址的 TCP 8818，代理端口默认仍为本机的 `127.0.0.1:7890`。CLI 包可以只用 API，需要网页时把对应版本的面板解压到 `web/` 再重启。

- `serve` 提供本机 HTTP 面板和 API，`api` 只提供 API。默认入口是 `http://127.0.0.1:8818/#token=<panel.token 中的值>`。
- `FUNCLASH_DATA` 指定私有目录，`FUNCLASH_WEB` 指定网页目录，`FUNCLASH_PROXY_PORT` 指定回环代理端口。`FUNCLASH_LISTEN` 仅设置 `serve` 和 `api` 的地址。
- 跨网络管理可将 HTTPS 反向代理接到回环端口，保留 Host 和 WebSocket Upgrade。浏览器跨主机需在目标服务的 `FUNCLASH_PANEL_ORIGINS` 中明确允许面板来源，多个来源用英文逗号分隔。不要将明文管理端口暴露到公网。

### Android 和一控多

选择「本机服务」并同意系统 VPN 授权。导入订阅后启动代理，系统服务通过 JNI 将隧道文件描述符交给 FunRoute。管理应用自身绕过 VPN，避免出站流量再次进入隧道。

点「连接设备」，依次添加 Mac 和 Linux 的专属管理链接。远程操作无需开启本机 VPN。每台设备有独立的会话、节点、流量和操作结果。勾选多台设备可确认后批量启停、配置 WebDAV 或添加共享订阅。Android 用系统安全存储保存链接。移除设备只删除当前控制端的记录。

### 访问安全

局域网共享仅接受私有 IPv4 地址，使用每个地址独立的自签名证书。首次使用浏览器前，先通过可信渠道核对证书 SHA-256 指纹。原生端按管理链接中的指纹校验证书。链接包含管理员令牌，不要公开粘贴、截图或记入日志。关闭共享后再次开启仍使用原令牌。要吊销旧链接，先停止服务，移走数据目录中的 `panel.token` 和存在的 `panel.link`，再启动服务并重新添加设备。

## 用 WebDAV 给多台设备分发订阅

1. 在需要同步的设备上配置 WebDAV 目录、账号和密码。推荐给接收端只读账号。除本机回环外必须使用 HTTPS。
2. 在一台有订阅的设备上选择「上传清单」。确认后将订阅名称和 URL 写入 `FunClash/subscriptions-v1.json`，仅手动上传可覆盖清单。
3. 在其他设备上选择「从 WebDAV 添加」，按地址去重。新增项全部下载和校验成功后才写入该设备。首次添加选中第一项，代理保持停止。已有订阅、节点、模式和启停状态保留。
4. 可选的自动拉取默认关闭。开启后启动时和每 15 分钟检查一次。远端删除不会删除本机订阅，只在本机删除的条目可能被重新添加。

清单包含明文订阅链接。设备的私有数据目录包含订阅凭据、令牌和证书私钥，`profiles.json` 中的 WebDAV 密码为明文。请限制目录权限并与网页目录隔离。新版不读取历史 ZIP 或旧数据库。

## 联合开发与发布

公开仓库提供 Flutter 前端、组装脚本、API 与 CLI 的自有代码。FunRoute 已设为私有。仅开发前端或远程控制界面时无需核心访问权限。

```bash
git clone https://github.com/farfarfun/funclash-dev.git
cd funclash-dev
git submodule update --init .agents apps/funclash-client apps/funclash apps/funclash-api apps/funclash-cli
```

获得核心仓库权限的维护者可以另外执行 `git submodule update --init apps/funroute`。所有构建、测试、签名和打包均在 GitHub Actions 上执行。主仓库固定五个产品子模块的提交，按根目录 `Cargo.toml` 的版本统一打标签。

- [Flutter 工作流](.github/workflows/build.yaml) 独立生成翻译、分析、测试和构建 Web 面板。
- 私有产品任务只构建所选工作区需要的 CLI 与 Android 宿主。FunRoute 标签不触发独立编译和发布。
- [Linux](.github/workflows/linux.yaml)、[Mac](.github/workflows/native.yaml) 和 [Android](apps/funclash/.github/workflows/android.yaml) 组装任务校验二进制摘要。Android 在独立任务中签名并比对证书指纹，Mac 使用临时签名。
- [工作区校验](.github/workflows/release.yaml) 核对标签、源码版本、交付清单和 SHA-256。正式下载统一由 [funclash](https://github.com/farfarfun/funclash/releases/latest) 发布。[发布步骤及源码边界](docs/funroute-private.md) 说明如何准备每个任务。

工作区、前端、组装、API 和 CLI 的自有代码采用 MIT。旧版继续适用原许可，第三方组件按各自许可分发。
