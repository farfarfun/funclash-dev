# FunClash 联合开发工作区

开发主线以 v3.0.2 为源码基线。[funclash-client](apps/funclash-client) 维护界面、多设备控制端与平台入口，[funclash-api](apps/funclash-api) 维护 Rust 业务逻辑和宿主会话。构建只读取当前工作区固定的源码和依赖。

[下载正式版](https://github.com/farfarfun/funclash/releases/latest) · [安装与升级](docs/release-3.0.30.md) · [2.x 历史版本](https://github.com/farfarfun/funclash/releases/tag/v2.4.0) · [技术债与真机验证范围](docs/technical-debt.md)

## 系统架构

原生应用可以独立运行，也可以管理其他设备。远程控制端向目标主机发送命令，代理流量由目标主机上的 FunRoute 处理。

```mermaid
flowchart TB
  UI["原生应用 · Flutter / Riverpod"]
  Panel["浏览器面板或应用内控制端"]
  Harmony["HarmonyOS · ArkUI 首页与设置"] -->|ArkWeb 加载内置资源| Panel
  Panel -->|认证会话| Host["原生面板服务 · PanelHost"]
  Host -->|按会话复核业务命令| Adapter["桌面宿主适配 · panel_actions"]
  Adapter -->|订阅、规则、备份| Store
  Adapter -->|启停、切换、活动分页| Desktop
  UI -->|Flutter Rust Bridge| Profile["api/profile · 配置、订阅与运行决策"]
  UI -->|Flutter Rust Bridge| Store["api/storage · SQLite、设置、备份与 WebDAV"]
  Panel -->|Web 版通过 Worker 加载 Wasm| Profile
  Common -.-> Profile
  Service -.-> Profile
  Store -.-> Profile
  UI -->|桌面 RPC| Desktop["FunClashCore 子进程"]
  UI -->|Android 平台通道| VPN["ServiceState / VPN 服务"]
  Desktop --> Core["原生 Rust 会话 · api/native"]
  VPN -->|JNI| Core
  Panel -->|WebSocket /bridge| API["独立服务 · CLI + API"]
  Harmony -->|N-API| Settings["api/harmony · 参数校验、迁移和保存"]
  Settings -->|沙箱 Unix 套接字| Runtime["api/control · 会话校验"]
  Runtime -->|状态、诊断和连接操作| Service
  Settings -->|网卡和引擎配置快照| OHVPN
  Harmony -.->|用户授权| OHVPN["VpnExtensionAbility"]
  OHVPN -->|系统隧道描述符副本| Service
  API --> Service["Rust 服务 · api/service"]
  Core --> Engine["FunRoute 引擎"]
  Service --> Engine
  Core -.-> Common["共享 Rust 模块 · api/common"]
  Service -.-> Common
```

原生应用与独立服务可以分别部署。实线表示调用，虚线表示代码复用。每台主机管理自己的引擎实例和配置。鸿蒙系统授权由 ArkUI 发起，内置 Web 面板与浏览器面板复用同一套 Worker 和 Wasm。

| 仓库 | 职责与主要入口 |
| --- | --- |
| [funclash-dev](.) | 用 Git 子模块固定五个仓库的提交。[Cargo 工作区](Cargo.toml) 管理 API、共享模块、服务和 CLI。[Actions](.github/workflows) 负责跨仓验收和发布汇总。 |
| [funclash-client](apps/funclash-client) | `lib/main.dart` 启动原生应用，`controller/` 提供桌面内嵌 Web 面板和多设备控制端。`core/` 保留 Android JNI 和桌面 IPC 入口，`plugins/rust_api/` 负责 Flutter 与 Rust 之间的桥接、文本编辑和系统集成。 |
| [funclash-api](apps/funclash-api) | `src/` 提供 HTTP 与 WebSocket 接口，`profile/` 管理配置转换、规则合并、订阅更新、节点选择、诊断与启停决策，`storage/` 管理本地 SQLite 事务、旧库升级、归档恢复与 WebDAV，`native/` 管理原生会话、配置文件、事件和网络探测，`service/` 管理远程订阅、加密存储和刷新，`common/` 共享路由摘要、连接速率与排名、订阅、地址和探测逻辑，`android/` 提供独立服务的 Android 适配。 |
| [funclash-cli](apps/funclash-cli) | 启动独立服务，提供无界面 API、静态面板、局域网共享和受管进程入口。 |
| [funroute](apps/funroute) | 私有 Rust 引擎，执行监听、DNS 解析、路由匹配与流量转发。 |
| [funclash](apps/funclash) | 维护产品清单、平台组装和签名工作流，发布正式下载与校验文件。 |

### 运行时分工

### 业务命令与数据归属

| 输入与结果 | funclash-api | 宿主或界面 |
| --- | --- | --- |
| 订阅刷新、恢复、激活与删除 | `profile/updates` 决定刷新、重载和停止，`storage` 校验当前记录和代次，事务提交后通知，重启补做清理 | 下载、调用配置校验、执行重载或停止意图 |
| 自定义导入 | `profile/profile` 解析引用和冲突，`storage/custom` 按预览令牌及库版本一次提交，返回资源任务 | 显示确认，执行下载和本机编译，失败保留已提交的来源供重试 |
| 节点切换 | `profile/picks` 合并同组请求，引擎确认后持久化，失败回切或重载 | 显示待确认选择，响应最新意图 |
| 业务设置 | `storage/settings` 校验保存网络、VPN、WebDAV 和补丁，`profile/lifecycle` 决定更新方式 | 主题、布局和窗口偏好由 Flutter 管理。首次打开旧配置时迁移业务字段 |
| 面板 | `profile/panel` 管理权限、能力和版本检查。`common/activity` 负责搜索、快照和积压恢复 | 每台设备独立认证和重连，只提交业务参数，旧端缺少能力时禁用对应命令 |
| 备份 | `storage` 负责本机 ZIP 的预览和事务补偿。独立服务和桌面共用加密 WebDAV 订阅清单 | 本机选择文件，面板只显示同步摘要和新增数量 |

原生 SQLite 保持 v3.0.19 的业务表格式，新增当前订阅与清理队列。私有设置与导出数据库隔离。独立服务使用加密的 `profiles.enc`，支持所有者管理配对设备。原生面板沿用宿主令牌，关闭会话撤销待提交操作。协议字段、恢复限制与宿主差异见 [API 说明](apps/funclash-api/README.md#native-activity-contract-v1)。

- **共享决策**　两端经 [profile::process_request](apps/funclash-api/profile/src/lib.rs) 调用可移植的规则。原生应用调用本地 Rust 库，桌面内嵌 Web、独立 Web 和鸿蒙面板通过 Worker 调用 Wasm。脚本执行和文件写入交给宿主。界面负责输入、显示、本地化、进度和取消操作。
- **数据归属**　原生配置通过 [storage](apps/funclash-api/storage) 读写本机数据库。独立服务通过 [service](apps/funclash-api/service) 管理自己的加密存储。控制端按设备隔离会话，只缓存界面所需的快照和偏好。权限、订阅提交、选择生效与冲突校验由目标主机决定。
- **桌面**　Flutter 通过 `lib/core/desktop/` 管理核心子进程，并用 RPC 下发配置和查询状态。系统代理和提权操作由平台适配层处理。
- **Android**　Flutter 提交启动或停止请求，原生 `ServiceState` 按最新意图协调 VPN 服务。服务经 JNI 调用 Rust 核心。
- **HarmonyOS**　[独立 HAP 工程](apps/funclash-client/harmony/README.md)与 `controller/` 共用客户端提交。连接后加载本地 Flutter Web 面板，经同源 WSS 管理远程主机。[本机 VPN 版](docs/harmony-local.md)还支持授权系统 VPN，让其他应用按本机规则转发。该路径需在鸿蒙真机上验证。[HAP 工作流](https://github.com/farfarfun/funclash-client/actions/workflows/harmony.yaml) 独立构建未签名包。产品仓库签署 HAP 和 APP，核对证书链与 AppGallery 发布 Profile 后，随首批附件提供签名 HAP 直链和校验摘要。从 v3.0.23 起仅在 GitHub 发布，不向华为开发平台上传、邀测或提审。手机下载 HAP 后仍受系统安装限制。
- **远程控制**　原生面板通过 `lib/remote/panel_host.dart` 接入本机能力。多设备控制端通过 `controller/lib/remote/device.dart` 为每台设备维护独立会话。连接独立服务时使用[已认证的协议](https://github.com/farfarfun/funclash-api#funclash-api)，订阅数据保存在对应主机。
- **端口**　混合代理默认使用 7890，管理面板默认使用 8818。两者分别配置。原生面板和局域网共享默认关闭。

[两端共享组件与同步维护目录](docs/shared-ui.md) · [构建与私有源码边界](docs/funroute-private.md)

## 版本计划

[3.x 版本任务与进度](https://github.com/farfarfun/funclash-dev/issues?q=is%3Aissue+label%3Av3-roadmap+sort%3Acreated-asc)按小版本跟踪开发、验收和发布。每个版本对应一条 Issue，任务清单和验证结果随开发更新。

| 版本 | 任务与验收记录 |
| --- | --- |
| v3.0.3 | [#1 固化原生源码基线并完成发布验收](https://github.com/farfarfun/funclash-dev/issues/1) |
| v3.0.4 | [#2 保护远程设备凭据并补齐桌面持久化](https://github.com/farfarfun/funclash-dev/issues/2) |
| v3.0.5 | [#3 验证切网、休眠恢复和代理退出清理](https://github.com/farfarfun/funclash-dev/issues/3) |
| v3.0.6 | [#4 降低后台开销并改善大订阅体验](https://github.com/farfarfun/funclash-dev/issues/4) |
| v3.0.7 | [#5 增强订阅更新和节点测速的可靠性](https://github.com/farfarfun/funclash-dev/issues/5) |
| v3.0.8 | [#6 按平台匹配正式更新包并验证摘要](https://github.com/farfarfun/funclash-dev/issues/6) |
| v3.0.9 | [#7 提供可回退的配置导入与迁移](https://github.com/farfarfun/funclash-dev/issues/7) |
| v3.0.10 | [#8 补齐远程配置预览和批量操作反馈](https://github.com/farfarfun/funclash-dev/issues/8) |
| v3.0.11 | [#9 完善桌面签名、安装与升级验证](https://github.com/farfarfun/funclash-dev/issues/9) |
| v3.0.12 | [#10 减少原生界面与控制端重复维护](https://github.com/farfarfun/funclash-dev/issues/10) |
| v3.0.13 | [#11 大幅优化原生应用与远程面板的界面和交互](https://github.com/farfarfun/funclash-dev/issues/11) |
| v3.0.14 | [#12 Rust 业务逻辑下沉与全平台优化](https://github.com/farfarfun/funclash-dev/issues/12) |
| v3.0.15 | [#13 业务逻辑下沉、增量刷新和端口冲突处理](https://github.com/farfarfun/funclash-dev/issues/13) |
| v3.0.16 | [#14 第三轮 Rust 逻辑下沉与连接、节点刷新优化](https://github.com/farfarfun/funclash-dev/issues/14) |
| v3.0.17 | [#15 分批发布、构建提速、Rust 下沉、架构复用、界面与稳定性](https://github.com/farfarfun/funclash-dev/issues/15) |
| v3.0.18 | [#16 鸿蒙本机 VPN、网络设置、运行状态与 Rust 业务逻辑迁移](https://github.com/farfarfun/funclash-dev/issues/16) |
| v3.0.19 | [#17 全部可共享业务逻辑迁入 funclash-api](https://github.com/farfarfun/funclash-dev/issues/17) |
| v3.0.20 | [#18 桌面面板授权、业务操作、存储与活动事件契约](https://github.com/farfarfun/funclash-dev/issues/18) |
| v3.0.21 | [#19 自动更新与会话恢复、连接和大订阅性能、分批发布可靠性](https://github.com/farfarfun/funclash-dev/issues/19) |
| v3.0.22 | [#20 配置预检与规则试跑、VPN 稳定性、流量分析、请求诊断和智能选路](https://github.com/farfarfun/funclash-dev/issues/20) |
| v3.0.23 | [#21 VPN 路由、订阅数据安全、跨端状态、流量准确性与发布可靠性](https://github.com/farfarfun/funclash-dev/issues/21) |
| v3.0.24 | [#22 订阅与备份安全、网络状态、流量准确性和多端 UI 优化](https://github.com/farfarfun/funclash-dev/issues/22) |
| v3.0.25 | [#23 关于页随包显示 funclash-dev 贡献者](https://github.com/farfarfun/funclash-dev/issues/23) |
| v3.0.26 | [#24 补齐面板版本号并校验打包版本](https://github.com/farfarfun/funclash-dev/issues/24) |
| v3.0.27 | [#25 流量隐私、数据清理、备份恢复、订阅、DNS 自检及桌面补包](https://github.com/farfarfun/funclash-dev/issues/25) |
| v3.0.28 | [#26 仪表盘、代理、配置、历史流量与设备管理界面优化](https://github.com/farfarfun/funclash-dev/issues/26) |
| v3.0.29 | [#27 连接与 DNS 诊断、日志、工具搜索和敏感信息展示](https://github.com/farfarfun/funclash-dev/issues/27) |
| v3.0.30 | [#28 桌面核心退出保护](https://github.com/farfarfun/funclash-dev/issues/28) |

## 开发分支验收

在 `feature/next` 先推送客户端，再更新工作区固定提交。以下命令只派发 GitHub Actions。使用 `verify` 不会创建版本或标签。

```sh
python3 tools/assemble.py verify --platform checks
python3 tools/assemble.py verify --platform rust
python3 tools/assemble.py verify --platform all
```

原生应用和控制端使用 Flutter 3.50.3（Dart 3.14.3）。性能回放的 v3.0.21 基线使用相同 SDK。更新依赖时，在客户端的 feature/next 分支派发 native-build.yaml 的 pub-locks 任务，将两份锁文件一起提交。

原生矩阵核对分支、工作区和客户端提交。单目标可把 `all` 换为目标名。macOS 等待运行器时，保持调度命令运行以续期[临时下载授权](docs/funroute-private.md)。其他平台授权过期后可单独重试。桌面使用独立安全模式副本做启动检查。按需运行 `verify --platform android-x64`，在模拟器上以同一临时身份重签 v3.0.17 和测试副本，核对升级后配置文件、数据库与节点选择，不验证正式密钥连续性。

控制端构建通过后，使用 `gh workflow run benchmark.yaml --ref feature/next -f candidate=运行编号` 回放相同客户端和 API 提交。使用 `-f candidate=api` 可单独测量 Rust 订阅导入、选择和 DNS 过滤。浏览器每档在同一运行器交替测量 v3.0.21 和候选各三轮，报告中位数。后台 JS 堆先按浏览器实际状态采样，再触发垃圾回收记录存活对象占用。后者仅用于定位内存差异。节点选择回包到两帧的耗时、首次采样耗时、回收前的后台 JS 堆或滚动 P95 超过对照的 1.5 倍会导致检查失败。另核对首行选中态确实从 Tokyo 01 移到 Tokyo 03，单列含截图的确认耗时。这是识别明显退化的初始阈值，运行器波动仍需复核。

## 原生主线的构建与下载

主线按补丁版本逐版迭代。发版时同步更新客户端 `pubspec.yaml`、`controller/pubspec.yaml`、工作区和 FunRoute 的 `Cargo.toml` 版本。两个 Flutter 包的版本和构建号应一致，使用 `pub-locks` 刷新原生端锁文件中的控制端版本。客户端构建号从 `2026122001` 开始递增，以兼容 1.2.0 的 Android 版本编号。

v3.0.17 后默认发布 Android ARM64、Windows x64、macOS Apple Silicon、Linux x64 和 Linux ARM64。保留 ARM64 Linux 以支持 NAS 和开发板。Android ARMv7、Android x64、Intel Mac 可分别指定 `android-arm`、`android-x64`、`macos-x64` 按需验证。各平台通过公开客户端仓库的 [FunClash native builds](https://github.com/farfarfun/funclash-client/actions/workflows/native-build.yaml) 构建。维护者先审核并推送工作区提交，再通过 GitHub Actions 指定完整提交 SHA。以下命令只调度远端任务。

2026-12-22 统计 v3.0.14 至 v3.0.16 的 GitHub 附件下载次数，Android ARM64、ARMv7、x64 分别为 5、4、11，Windows x64 为 4，Linux x64、ARM64 各 3，Mac Apple Silicon、Intel 分别为 14、7。Mac 合计 DMG 与 ZIP，模拟器升级和签名检查也会下载文件。这些小样本不能直接推算用户数。

```bash
python3 tools/assemble.py build --platform checks
python3 tools/assemble.py build --platform release
```

`release` 同时调度首批 Android、Linux 和 HarmonyOS、Windows x64 和 macOS ARM64 三个任务。公共检查任务生成两端 Dart 文件和桌面面板，其他目标按提交、SDK、锁文件和摘要复用。初次发布与补包共用一个版本标签。开发分支的整组验证使用 `--platform all`。仅在输入不变且同一运行的其他产物仍有效时重跑失败目标。

正式签名、标签校验、发布与下载验证见[发布流程](docs/funroute-private.md)。仅运行测试选择 `checks`。可单独选择目标进行编译验证。公开 Actions 中的单平台产物保留 1 天，正式发布汇总包保留 3 天。

- 单平台验证 APK 使用 `.dev` 包名和构建机测试签名。桌面预览保留原生应用标识，测试时请使用隔离的用户环境，以免影响已有配置。
- 客户端从 `lib/main.dart` 启动。`android/`、`windows/`、`linux/`、`macos/`、`plugins/` 和 `platform/` 随客户端提交。`core/` 直接引用工作区的 FunRoute 和共享路由模块。
- [多设备模块](apps/funclash-client/controller) 是路径依赖，入口为 `controller/lib/controller.dart`。原生工程和控制端分别维护四种语言的 ARB 文件。修改共用文案时同步更新两处，Actions 在两个包中分别生成代码。
- 本机保留原有仪表盘、配置编辑、策略组、DNS、脚本、托盘与平台服务。「工具 → 远程面板」打开新版多设备管理。退出该页面后会话保持在线，控制端不会再启动本机 CLI 或 VPN。新安装默认关闭原生面板和局域网共享，已保存的选择继续生效。
- 原生配置库和 v2 服务的加密订阅仍各自保存，没有自动迁移或同步。
- 原生核心与远程服务共用 [路由配置处理](apps/funclash-api/common/src/routing.rs)，包括节点兼容处理、国际化域名、策略组顺序和选择恢复。平台授权、VPN 和桌面进程的生命周期仍由原宿主管理。

远程面板沿用原生语言、明暗主题和字号。系统返回键优先退出面板内的子页面。若设备列表暂时无法读取，可在存储解锁后点「重试」，恢复历史设备并合并待保存的修改。

### 远程订阅、DNS 和附加规则

服务升级后，刷新已有订阅可读取其中的策略组、分流规则、子规则、DNS 和 hosts。仅有节点的订阅仍使用 `Proxy` 组。订阅不能修改服务监听地址、端口、局域网开关或 TUN。支持内联和 HTTP(S) 节点、规则提供器。服务随订阅刷新提供器并加密保存，离线重启可复用上次成功的配置。下载或校验失败时保留旧配置。暂不支持文件提供器和指定代理下载，具体限制见 [服务说明](apps/funclash-api/README.md)。请只导入可信来源，订阅中的分流规则和 DNS 会影响流量去向。

当前配置包含 HTTP(S) 提供器时，可在「代理 → 更多 → 外部资源」查看数量和更新时间。点击单项刷新，右上角可全部刷新。开启订阅自动更新后，服务每分钟检查各提供器的更新间隔。旧订阅需先手动刷新一次。

在「配置 → 编辑 → DNS」选择要覆写的设置后，点右上角保存。远程配置支持 DNS 开关、IPv6、解析模式、Fake IP 过滤及上游服务器。移除设置并保存可恢复订阅原值。控制端只读取该设备的覆写，订阅中原有的解析服务器和凭据保留在服务端。另一台控制端已更新时，关闭重开可读取最新版本。

连接支持附加规则的服务，在「配置 → 编辑 → 附加规则」可按配置新增、编辑、批量删除、排序和使用预设。附加规则优先于订阅规则，目标 `MATCH` 跟随订阅最后一条 `MATCH`。修改会立即校验并保存到该设备的加密配置库。其他控制端已经修改时，保存会失败并重新读取。WebDAV 只分享订阅链接和基本设置，DNS 覆写与附加规则留在原设备。

## 产品组合

正式下载只提供当前原生客户端。此前的独立控制端、Linux 无桌面服务、Web 面板和 WebDAV 使用说明保存在 [v2.4.0 文档](https://github.com/farfarfun/funclash-dev/blob/v2.4.0/README.md#产品组合)。历史版本和标签保留供查阅。

## 联合开发与发布

公开仓库提供 Flutter 前端、组装脚本、API 与 CLI 的自有代码。FunRoute 已设为私有。仅开发前端或远程控制界面时无需核心访问权限。

```bash
git clone https://github.com/farfarfun/funclash-dev.git
cd funclash-dev
git submodule update --init .agents apps/funclash-client apps/funclash apps/funclash-api apps/funclash-cli
```

获得核心仓库权限的维护者可以另外执行 `git submodule update --init apps/funroute`。所有构建、测试、签名和打包均在 GitHub Actions 上执行。主仓库固定五个产品子模块的提交，按根目录 `Cargo.toml` 的版本统一打标签。

- [Flutter 工作流](.github/workflows/build.yaml) 独立生成翻译、分析、测试和构建 Web 面板。
- 原生主线在公开客户端仓库的 GitHub Actions 编译，通过[签名任务](apps/funclash/.github/workflows/android.yaml)、[工作区校验](.github/workflows/release.yaml)和[发布任务](apps/funclash/.github/workflows/publish.yaml)交付。[发布说明](docs/funroute-private.md)列出调度命令和校验范围。

FunClash 自有代码采用 [MIT 许可](licenses/FunClash-LICENSE)。工作区、发布脚本、API、CLI 和[嵌入式控制端](apps/funclash-client/controller/LICENSE)采用 MIT 许可。FunRoute 保持私有。第三方组件遵循各自的许可。
