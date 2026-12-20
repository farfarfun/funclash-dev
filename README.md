# FunClash 联合开发工作区

开发主线采用 FunClash 1.2.0 原生客户端。首页、导航、本机代理和平台服务沿用原版实现，多设备管理从「工具 → 远程面板」进入。后续功能和架构拆分都以这套客户端为准。

[主线预览包（需仓库权限）](https://github.com/farfarfun/funroute/actions/workflows/native-preview.yml) · [已发布的 2.x 版本](https://github.com/farfarfun/funclash/releases/latest) · [技术债与真机验证范围](docs/technical-debt.md)

## 原生主线的构建与下载

主线从 **v3.0.0** 开始，后续按 v3.0.1、v3.0.2 逐版递增。发版时同步更新客户端 `pubspec.yaml`、工作区和 FunRoute 的 `Cargo.toml` 版本。客户端构建号从 `2026122001` 开始递增，以兼容 1.2.0 的 Android 版本编号。

原生预览包在私有 FunRoute 仓库的 [FunClash native preview](https://github.com/farfarfun/funroute/actions/workflows/native-preview.yml) 构建。维护者先审核并推送工作区提交，再通过 GitHub Actions 指定完整提交 SHA。以下命令只调度远端任务。

```bash
gh workflow run native-preview.yml -R farfarfun/funroute --ref master \
  -f workspace="$(git rev-parse HEAD)" -f platform=all
```

`platform` 可选 `checks`、`android-arm64`、`macos-arm64`、`linux-x64` 或 `all`。从任务的 Artifacts 下载预览包、`SHA256SUMS`、许可和提交清单，保留 14 天。构建任务不会发布 Release。

- Android APK 使用独立的 `.dev` 包名和构建机测试签名，换签名后无法覆盖安装。macOS 提供临时签名的 DMG 和 ZIP，Linux 提供包含图形界面、核心和助手的 tar.gz。桌面包保留原生应用标识，测试时请使用隔离的用户环境，以免影响已有配置。
- [组装脚本](tools/native_client.py) 从 v1.2.0 固定的 `funclash@bbf44d0` 提取原生工程，接入工作区指定的 FunRoute 和 [2.x 控制端](apps/funclash-client/lib/controller.dart)。源码修改保存在子模块和 [原生接入代码](tools/native)，生成目录不纳入版本控制。
- 本机保留原有仪表盘、配置编辑、策略组、DNS、脚本、托盘与平台服务。「工具 → 远程面板」打开新版多设备管理。退出该页面后会话保持在线，控制端不会再启动本机 CLI 或 VPN。新安装默认关闭原生面板和局域网共享，已保存的选择继续生效。
- 两端共用 `funclash-client` 的策略组组件、外部资源列表、DNS 设置项、附加规则列表、订阅操作、图标、协议和会话源码。组装时合并四种语言的资源，同名文案发生冲突会停止组装。原生配置库和 v2 服务的加密订阅仍各自保存，没有自动迁移或同步。
- 原生核心与远程服务共用 [路由配置处理](apps/funclash-api/service/src/routing.rs)，包括节点兼容处理、国际化域名、策略组顺序和选择恢复。平台授权、VPN 和桌面进程的生命周期仍由原宿主管理。

远程面板沿用原生语言、明暗主题和字号。系统返回键优先退出面板内的子页面。若设备列表暂时无法读取，可在存储解锁后点「重试」，恢复历史设备并合并待保存的修改。

## 已发布的 2.x 版本与远程服务

下文保留 2.x 用户的使用和发布说明。独立客户端暂停功能开发，主线继续复用远程管理组件和服务协议。公开 Release 目前仍使用 2.x 入口。

### 远程订阅、DNS 和附加规则

服务升级后，刷新已有订阅可读取其中的策略组、分流规则、子规则、DNS 和 hosts。仅有节点的订阅仍使用 `Proxy` 组。订阅不能修改服务监听地址、端口、局域网开关或 TUN。支持内联和 HTTP(S) 节点、规则提供器。服务随订阅刷新提供器并加密保存，离线重启可复用上次成功的配置。下载或校验失败时保留旧配置。暂不支持文件提供器和指定代理下载，具体限制见 [服务说明](apps/funclash-api/README.md)。请只导入可信来源，订阅中的分流规则和 DNS 会影响流量去向。

当前配置包含 HTTP(S) 提供器时，可在「代理 → 更多 → 外部资源」查看数量和更新时间。点击单项刷新，右上角可全部刷新。开启订阅自动更新后，服务每分钟检查各提供器的更新间隔。旧订阅需先手动刷新一次。

在「配置 → 编辑 → DNS」选择要覆写的设置后，点右上角保存。远程配置支持 DNS 开关、IPv6、解析模式、Fake IP 过滤及上游服务器。移除设置并保存可恢复订阅原值。控制端只读取该设备的覆写，订阅中原有的解析服务器和凭据保留在服务端。另一台控制端已更新时，关闭重开可读取最新版本。

连接支持附加规则的服务，在「配置 → 编辑 → 附加规则」可按配置新增、编辑、批量删除、排序和使用预设。附加规则优先于订阅规则，目标 `MATCH` 跟随订阅最后一条 `MATCH`。修改会立即校验并保存到该设备的加密配置库。其他控制端已经修改时，保存会失败并重新读取。WebDAV 只分享订阅链接和基本设置，DNS 覆写与附加规则留在原设备。

## 2.x 服务与独立客户端架构

`funclash-dev` 通过 `apps/` 下的五个 Git 子模块锁定源码。前端、宿主和代理内核有各自的入口，产品组装只选择需要的组件。

| 仓库 | 职责 | 主要入口 |
| --- | --- | --- |
| [funclash-client](apps/funclash-client) | Flutter 应用和网页、设备会话及批量操作 | `lib/views/`、`lib/remote/`、`lib/core/` |
| [funclash](apps/funclash) | 产品组装、平台配置及 Android 授权接线 | `native.sh`、`linux.sh`、`macos/`、`android/` |
| [funclash-cli](apps/funclash-cli) | Linux 服务入口、桌面子进程、局域网 HTTPS 与证书 | `src/main.rs`、`src/lan.rs` |
| [funclash-api](apps/funclash-api) | WebSocket 鉴权、命令和事件、可选静态资源、订阅和 WebDAV、Android VPN 宿主 | `src/lib.rs`、`service/`、`android/` |
| funroute（私有） | 订阅解析、规则、DNS、代理组、监听器和流量转发 | `HOST_API.md`、`src/` |

```mermaid
flowchart TB
    UI["funclash-client · Flutter"] --> Mac["Mac · 托管 CLI"]
    UI --> Android["Android · VPN 服务"]
    UI -->|HTTPS / WSS| LAN["Mac 或 Linux · CLI 局域网入口"]
    Browser["浏览器"] -->|加载 Flutter Web 面板| LAN
    Browser -->|协议 v2 /bridge| API
    Mac --> API["funclash-api · 每台主机独立运行"]
    Android --> API
    LAN --> API
    API --> State["funclash-service · 订阅、节点和启停"]
    State --> Core["funroute · 本机代理和转发"]
    State <-->|可选订阅清单| DAV[("WebDAV")]
```

每台主机独立保存配置和运行状态。管理端通过协议 v2 的 `/bridge` 与各服务直接建立会话，传递管理命令、状态和流量统计。代理流量由目标主机转发。断开管理连接后，独立服务继续运行。桌面托管的 CLI 随应用退出。

### 一套 Flutter 客户端

Mac、Android 和 Web 共用 [`lib/main.dart`](https://github.com/farfarfun/funclash-client/blob/master/lib/main.dart) 入口。每台主机有独立的 WebSocket 会话、授权和订阅状态。设备列表由应用管理，退出「设备管理」页面后连接保持在线。选择主机并打开「仪表盘」即可查看它的节点、连接、请求和 DNS 查询。

- Mac 的 Full 和 Lite 版在启动时托管 CLI。Full 内置网页，Lite 可以单独安装网页。
- Android Full 版在选择「本机服务」并授权后启动 VPN 宿主。管理其他主机时无需 VPN 授权。
- 原生 Controller 版设置 `FUNCLASH_LOCAL=false`，仅管理远程设备。浏览器从管理链接连接主机，当前标签页内刷新可继续使用。

## 产品组合

[产品清单](apps/funclash/products.py) 统一管理包名、支持的组合和各版本的 Release 下载表。文件使用 `FunClash-版本-平台-类型-架构.扩展名`。预留 `portable` 免安装、`service` 系统服务安装器、`container` 容器镜像和 `store` 应用商店版。这些类型不会生成下载链接。

### Mac

打开 Apple Silicon 的 DMG，将 FunClash 拖入 Applications，或解压 ZIP。两种格式使用同一应用。当前为临时签名，尚未经过 Apple 公证。

启动一体版后，桌面端通过私有管道启动随包的 CLI 并连接回环管理端口。在「配置」导入订阅、选择节点并启动。将需要代理的应用或 macOS 网络设置中的 HTTP 或 SOCKS5 代理指向 `127.0.0.1:7890`。应用不会自动改写系统网络设置。

需要其他设备管理时，在「工具 → 设备管理」中选择本机服务，打开局域网管理并选择一个内网 IPv4 地址。为每个控制端创建独立链接，复制后用浏览器打开或在 Android 端添加。主动关闭共享将断开共享连接并撤销全部控制端的授权，本机代理继续运行。精简版可通过 HTTPS API 接受原生客户端管理。需要网页时，将同版本面板解压到应用支持目录的 `web/` 下，确保存在 `web/index.html`，再重启应用。无需修改已签名的应用包。

需要切换系统 HTTP 和 HTTPS 代理时，可以在启动本机代理后使用可选工具。服务名换成实际网络服务名，关闭本机代理前执行 `off`。若进程意外退出，也可以手动执行 `off`。已有代理或 PAC 启用时工具拒绝覆盖，恢复时若发现设置被其他程序改动会停止，保留 `~/.config/funclash/mac-proxy.plist` 供核对。

```bash
/Applications/FunClash.app/Contents/MacOS/funclash-proxy on Wi-Fi
/Applications/FunClash.app/Contents/MacOS/funclash-proxy off
```

### Linux 服务器与 NAS

在一体包目录下用普通用户启动，下面的地址需要换成服务器自己的内网 IPv4 地址。

```bash
./funclash-cli lan 192.168.1.20
```

在服务器上私下读取 `funclash-data/panel.link`，在可信设备上打开完整链接，给每个控制端单独创建链接。服务重启后管理员链接会变化，已授权设备保留。只有管理入口监听所选地址的 TCP 8818，代理端口默认仍为本机的 `127.0.0.1:7890`。CLI 包可以只用 API，需要网页时把对应版本的面板解压到 `web/` 再重启。

- `serve` 提供本机 HTTP 面板和 API，`api` 只提供 API。默认入口是 `http://127.0.0.1:8818/#token=<owner.token 中的值>`。
- `FUNCLASH_DATA` 指定私有目录，`FUNCLASH_WEB` 指定网页目录，`FUNCLASH_PROXY_PORT` 指定回环代理端口。`FUNCLASH_LISTEN` 仅设置 `serve` 和 `api` 的地址。
- 跨网络管理可将 HTTPS 反向代理接到回环端口，保留 Host 和 WebSocket Upgrade。浏览器跨主机需在目标服务的 `FUNCLASH_PANEL_ORIGINS` 中明确允许面板来源，多个来源用英文逗号分隔。不要将明文管理端口暴露到公网。

### Android 和一控多

选择「本机服务」并同意系统 VPN 授权。导入订阅后启动代理，系统服务通过 JNI 将隧道文件描述符交给 FunRoute。管理应用自身绕过 VPN，避免出站流量再次进入隧道。

在「设备管理」点加号，依次添加 Mac 和 Linux 的专属管理链接。远程操作无需开启本机 VPN。每台设备有独立的会话、节点、流量和操作结果。勾选多台设备可确认后批量启停、配置 WebDAV 或添加共享订阅。Android 和 Mac 用系统安全存储保存链接。移除设备只删除当前控制端的记录。网络断开后按 1、2、4、8、16、32 秒间隔重连，之后每 32 秒重试。令牌被拒绝或指纹变更时停止自动重连，核对身份后重新添加。

### 访问安全

局域网共享仅接受私有 IPv4 地址，使用每个地址独立的自签名证书。首次使用浏览器前，先通过可信渠道核对证书 SHA-256 指纹。原生端按管理链接中的指纹校验证书。链接可控制服务及备份，请勿公开或记录。管理员可查看已授权设备并单独撤销，相关在线会话会断开。已经接受的操作可能继续完成。对 `serve` 或 `api`，停止服务后移走 `owner.token` 可轮换管理员凭据。

## 订阅与机场网址

在「配置」点加号，选择「链接」导入 HTTP 或 HTTPS 订阅。批量输入时每行一个地址。在配置卡片上长按或右键选择「编辑」，可修改名称、机场网址、自动更新开关和间隔。机场网址会显示给已授权设备，填写公开主页即可。保存后可从配置卡片访问。订阅地址不回显，留空保留原地址，填写新地址会重新下载。

## 用 WebDAV 给多台设备分发订阅

1. 在需要同步的设备上配置 WebDAV 目录、账号、密码和相同的独立备份口令，至少 12 个字符。推荐给接收端只读账号。除本机回环外必须使用 HTTPS。
2. 在一台有订阅的设备上选择「上传清单」。确认后将订阅名称、URL、机场网址和更新设置加密写入 `FunClash/subscriptions-v2.enc`，仅手动上传可覆盖清单。
3. 在其他设备上选择「从 WebDAV 添加」，按地址去重。新增项全部下载和校验成功后才写入该设备。首次添加选中第一项，代理保持停止。已有订阅、节点、模式和启停状态保留。
4. 可选的自动拉取默认关闭。开启后启动时和每 15 分钟检查一次。远端删除不会删除本机订阅，只在本机删除的条目可能被重新添加。

本机订阅、节点和 WebDAV 凭据使用 ChaCha20-Poly1305 加密到 `profiles.enc`。Mac 和 Android 将密钥写入系统安全存储。服务器可通过 `FUNCLASH_KEY_FILE` 指定独立的 32 字节二进制密钥文件，权限为 0600，必须位于数据与网页目录之外。未指定时在 `~/.config/funclash/keys/` 按数据目录绝对路径生成。请单独备份密钥，并限制对管理凭据和 TLS 私钥的访问。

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

工作区、组装、API、CLI 和 [Flutter 客户端](https://github.com/farfarfun/funclash-client/blob/master/LICENSE)采用 MIT 许可。FunRoute 保持私有。第三方组件遵循各自的许可。
