# FunRoute 源码与产品交付边界

## 模块与许可

| 模块 | 职责与许可 |
| --- | --- |
| funclash-dev | MIT 联合工作区、依赖锁、测试与 GitHub Actions |
| funclash-client | 原生应用和多设备模块的自有代码采用 MIT |
| funclash | MIT 产品清单、Android 签名和发布脚本 |
| funclash-api、funclash-cli | MIT 服务接口、主机状态管理与命令行入口 |
| funroute | 私有代理内核，公开工作区仅记录提交指针 |

原生工程附带 [MIT 许可](../licenses/FunClash-LICENSE)。原生客户端使用本机服务，通过内嵌控制端以协议 v2 访问远程主机。主机上的 `funclash-service` 直接调用 FunRoute 的宿主接口。分发时须保留[控制端版权和许可声明](../apps/funclash-client/controller/LICENSE)。第三方代码、字体和图标遵循各自的许可。

## 分发前的许可核对

- MIT 授权适用于有权按该协议授权的代码。保留上游版权声明，逐项确认已有代码的再许可权限和分发条件。
- [原生宿主清单](../apps/funclash-client/core/Cargo.toml)通过 [funclash-api/native](../apps/funclash-api/native/Cargo.toml) 依赖私有 FunRoute，并通过 Cargo 补丁固定 quinn-proto。交付前需要专业复核链接关系、对应源码范围、构建脚本和获取方式。公开提交指针本身不能证明已满足源码义务。
- 按实际产物复核第三方依赖、资源和许可清单，保留审核记录。测试签名仅用于验证流程，不能证明生产签名受信任。

## 产品构建与发布

维护者使用已登录的 GitHub CLI 和 Python 3.11 以上版本调度。调度脚本仅传递任务参数和临时下载授权。编译、下载二进制、打包与签名均在 Actions 上完成。

1. 对齐根工作区、内核和 Flutter 版本，依次推送子模块与主工作区。审核根工作区的依赖、锁文件、构建脚本与测试。依赖变化时，运行 `python3 tools/assemble.py build --platform locks`，从 `native-locks` 产物取回原生 `pubspec.lock` 和 `core/Cargo.lock`，核对后提交并更新工作区指针。常规打包严格使用已提交的依赖锁。
2. 在 master 调度正式构建，记录输出的 base、windows-x64、macos-arm64 三个运行编号。生成任务只读公开代码。验证分支使用 `verify --platform all`，不发布版本。

```bash
python3 tools/assemble.py build --platform release
```

3. 发布前确认工作区、各子模块及发布说明已审核，给六个仓库的对应提交打同一个正式标签。加入发布说明后允许工作区多一次文档提交，产品输入必须与构建时相同。使用同一位维护者串行调度，避免多个进程争用跨仓临时授权。

```bash
python3 tools/deliver.py --base "$BASE" --windows-x64 "$WIN" --macos-arm64 "$ARM"
```

4. 调度器等待首批检查和 Android、Linux、鸿蒙本机 VPN 版构建成功，调用 Android 签名、16 KB 对齐及 ARM64 新旧包签名、应用 ID、架构和版本号递增检查。工作区按目标清单和固定版本验证文件。产品仓库创建正式 Latest，下载表为未提供的目标显示构建中。旧客户端可能提前提示更新。
5. 其余任务按完成情况进入单独校验与签名。补包必须匹配已发布的提交清单、许可和同名文件摘要，只追加缺失的安装包。每次补包更新 SHA256SUMS 与下载表。GitHub 更新多个附件和说明时存在短暂的不一致窗口。若中途失败，使用同一命令仅指定待补目标及原运行编号，不再传入 `--base`。已上传的同名包若摘要不同会拒绝覆盖。
6. 仅因未获得运行器而失败时，调度器最多尝试八次。引擎获取失败最多尝试三次。未分配运行器的等待时间全部计入排队。Windows 和 macOS 独立等待补包重试，逐批校验并发布。编译或签名校验失败需检查对应任务。手动重试使用 `python3 tools/assemble.py retry 运行编号 --platform release-macos-arm64` 等原始目标名。完成后运行 `python3 tools/downloads.py` 核对全部正式下载和摘要。
7. 如调度器被强制中止，检查并清理残留的临时授权。组装仓库使用 `FUNCLASH_ANDROID_URL`、`FUNCLASH_RELEASE_URL`，工作区使用 `FUNCLASH_UPGRADE_URL`、`FUNCLASH_DESKTOP_URL`、`FUNCLASH_SIGNED_URL`。保留长期签名材料。

## 私有边界

原生界面检查无需访问 FunRoute。打包时，调度脚本在本机向 GitHub 请求工作区固定提交的短期只读归档链接，通过 `FUNROUTE_SOURCE_URL` 传入任务，调度后删除该临时密钥。发布核对两个公开仓库的 master 提交，开发验证核对 feature/next。请串行调度需要临时链接的任务。

客户端仓库的 macOS 任务使用 GitHub Environment `engine-macos`，部署分支仅允许 `master` 和 `feature/next`。环境无需等待计时器。调度器每两分钟更新同一引擎提交的临时授权 `FUNROUTE_MAC_URL`，最多等候 30 分钟。GitHub 在任务启动时读取环境密钥。调度器退出时删除授权，如果被强制中止，需检查并删除环境中残留的同名密钥。其他任务继续使用仓库临时密钥。

公开任务的临时运行器能读取私有源码。只运行已审核的工作流及依赖，不上传源码、编译缓存或原始编译日志。Actions 日志和上传的二进制产物可公开查看。文件名检查无法排除全部敏感内容，二进制也可以被逆向分析。

## 桌面签名演练

在 [funclash 的 Actions Secrets](https://github.com/farfarfun/funclash/settings/secrets/actions) 管理两组独立凭据。证书字段保存包含私钥的 PKCS#12 文件的单行 Base64，密码字段保存对应的原始密码。Android 密钥保持独立。

| 平台 | 证书 | 密码 |
| --- | --- | --- |
| Windows | WINDOWS_SIGNING_P12 | WINDOWS_SIGNING_PASSWORD |
| macOS | MACOS_SIGNING_P12 | MACOS_SIGNING_PASSWORD |

替换同名 Secret 后手动运行 [Verify desktop signing](https://github.com/farfarfun/funclash/actions/workflows/desktop-signing.yaml)。任务核对最新正式包的 SHA-256，在临时副本上为 Windows 三个可执行文件和 macOS Apple Silicon的应用签名并比对证书。任务不上传签名副本，不修改正式下载。测试证书于 2027-12-20 UTC 到期，不受系统默认信任。

正式交付还需可信时间戳、Apple Developer ID 和公证权限。硬件密钥或云签名服务无法导出 P12 时需要单独对接供应商。不要在 Issue、日志或仓库里放证书私钥或密码。

从 v3.0.11 起，正式发布也调用同一签名工作流。只读任务先核对工作区标签和产物摘要，再将 ZIP 交给隔离运行器。Windows 逐个核对三个 EXE 的签名身份，macOS 校验 ZIP 和重新挂载的 DMG。自签测试包不进入下载清单，正式版仍使用原有的 Windows 未签名包和 macOS 临时签名包。

更换同名凭据后，Windows 在 Authenticode 返回有效、macOS 在 Developer ID Application 证书通过 Apple 信任链和签名检查时才替换相应下载包。发布任务按最终文件重算 SHA-256。使用 Developer ID 时还需配置 App Store Connect 团队密钥的 APPLE_API_KEY_ID、APPLE_API_ISSUER 和 APPLE_API_KEY_P8（单行 Base64）。任务将应用和 DMG 分别提交 Apple 公证并验证票据。缺少凭据、超时或拒绝都会阻止该批次分发。模拟证书跳过公证，不会向 Apple 提交应用。

## 上传鸿蒙分发包

每次正式版首批附件发布成功后，产品仓库自动将同一次构建的签名 APP 上传到华为草稿。工作流核对包名、校验和与版本，确认 APP 内的 HAP 和正式 Release 附件一致，并等待华为解析后回读版本号和构建号。Windows 和 macOS 补包跳过上传。工作流只更新草稿，不提交审核、上架或邀请测试者。

上传失败时保留已发布的 GitHub Release。若日志中已有软件包 ID，先在华为后台核对状态，避免重复关联。确认未关联时可在原运行中重试失败的上传任务。独立补传可在 [Upload signed APP to AppGallery Connect](https://github.com/farfarfun/funclash/actions/workflows/harmony-upload.yaml) 选择 master，填写产品仓库中已成功的鸿蒙签名任务或首批发布任务的运行编号。

工作流需要 HUAWEI_APP_ID、AGC_CLIENT_ID 和 AGC_CLIENT_SECRET。后两项来自团队 API 客户端，凭据文件保存在仓库外。
