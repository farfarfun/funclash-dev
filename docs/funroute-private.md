# FunRoute 源码与产品交付边界

## 模块与许可

| 模块 | 职责与许可 |
| --- | --- |
| funclash-dev | MIT 联合工作区、依赖锁、测试与 GitHub Actions |
| funclash-client | GPLv3 原生工程及 MIT 多设备模块 |
| funclash | MIT 产品清单、Android 签名和发布脚本 |
| funclash-api、funclash-cli | MIT 服务接口、主机状态管理与命令行入口 |
| funroute | 私有代理内核，公开工作区仅记录提交指针 |

原生工程附带 [GPLv3](../licenses/FunClash-LICENSE)，分发时需核对对应源码的提供范围。原生客户端使用本机服务，通过内嵌控制端以协议 v2 访问远程主机。主机上的 `funclash-service` 直接调用 FunRoute 的宿主接口。分发时须保留[控制端版权和许可声明](../apps/funclash-client/controller/LICENSE)。第三方代码、字体和图标遵循各自的许可。

## 分发前的许可核对

- 原生应用整体采用 GPLv3。客户端的 MIT 文本仅适用于可独立授权的原创贡献。控制端单独保留 MIT 声明。
- [原生宿主清单](../apps/funclash-client/core/Cargo.toml)直接依赖私有 FunRoute 及其 quinn-proto。交付前需要专业复核链接关系、对应源码范围、构建脚本和获取方式。公开提交指针本身不能证明已满足源码义务。
- 按实际产物复核第三方依赖、资源和许可清单，保留审核记录。测试签名仅用于验证流程，不能证明生产签名受信任。

## 产品构建与发布

维护者使用已登录的 GitHub CLI 和 Python 3.11 以上版本调度。调度脚本仅传递任务参数和临时下载授权。编译、下载二进制、打包与签名均在 Actions 上完成。

1. 对齐根工作区、内核和 Flutter 版本，依次推送子模块与主工作区。审核根工作区的依赖、锁文件、构建脚本与测试。依赖变化时，运行 `python3 tools/assemble.py build --platform locks`，从 `native-locks` 产物取回原生 `pubspec.lock` 和 `core/Cargo.lock`，核对后提交并更新工作区指针。常规打包严格使用已提交的依赖锁。
2. 从工作区调度公开仓库 `funclash-client` 的原生构建。确认测试、八个原生目标和汇总任务都成功，将任务编号记为 `PRODUCT_RUN`。只有 `release` 模式能进入签名和发布流程。

```bash
python3 tools/assemble.py build --platform checks
python3 tools/assemble.py build --platform release
```

3. 调度 Android 签名，将成功的任务编号记为 `ANDROID_RUN`。签名工作流检查原生应用包名、版本、架构和核心库，隔离的签名任务验证证书指纹及 16 KB 对齐。跨仓库只传递短期只读链接及摘要。链接过期时重新调度。

```bash
python3 tools/assemble.py android "$PRODUCT_RUN"
```

4. 确认所有任务成功，更新 `docs/release-版本号.md`，将相同版本的标签分别推到五个子仓库的固定提交和主仓库。内核仅打标签，不发布独立产物。使用以下命令核对各端产物并汇总文件，工作区只生成 Actions 产物。

```bash
python3 tools/assemble.py release "$PRODUCT_RUN" --android "$ANDROID_RUN"
```

5. 将上一步成功的工作区校验任务编号传给发布命令。只有 [funclash 的发布任务](https://github.com/farfarfun/funclash/blob/master/.github/workflows/publish.yaml) 创建对外 Release。它核对工作区标签、组装提交、文件清单和每个文件的 SHA-256。

```bash
python3 tools/assemble.py publish "$COLLECT_RUN"
```

6. 执行 `python3 tools/downloads.py` 对照 GitHub 最新正式版的实际下载链接、文件摘要和发布说明。README 只保留最新发布页入口。清理组装仓库的 `FUNCLASH_ANDROID_URL`、`FUNCLASH_RELEASE_URL` 和工作区的 `FUNCLASH_DESKTOP_URL`、`FUNCLASH_SIGNED_URL`。Android 长期签名材料留在组装仓库的签名任务中。

## 私有边界

原生界面检查无需访问 FunRoute。打包时，调度脚本在本机向 GitHub 请求工作区固定提交的短期只读归档链接，通过 `FUNROUTE_SOURCE_URL` 传入任务，调度后删除该临时密钥。排队导致链接过期时重新调度。只有两个公开仓库的 master 提交与审核版本一致时才会拉取源码。请串行调度需要临时链接的任务。

公开任务的临时运行器能读取私有源码。只运行已审核的工作流及依赖，不上传源码、编译缓存或原始编译日志。Actions 日志和上传的二进制产物可公开查看。文件名检查无法排除全部敏感内容，二进制也可以被逆向分析。

## 桌面签名演练

在 [funclash 的 Actions Secrets](https://github.com/farfarfun/funclash/settings/secrets/actions) 管理两组独立凭据。证书字段保存包含私钥的 PKCS#12 文件的单行 Base64，密码字段保存对应的原始密码。Android 密钥保持独立。

| 平台 | 证书 | 密码 |
| --- | --- | --- |
| Windows | WINDOWS_SIGNING_P12 | WINDOWS_SIGNING_PASSWORD |
| macOS | MACOS_SIGNING_P12 | MACOS_SIGNING_PASSWORD |

替换同名 Secret 后手动运行 [Verify desktop signing](https://github.com/farfarfun/funclash/actions/workflows/desktop-signing.yaml)。任务核对最新正式包的 SHA-256，在临时副本上为 Windows 三个可执行文件和 macOS 两种架构的应用签名并比对证书。任务不上传签名副本，不修改正式下载。测试证书于 2027-12-20 UTC 到期，不受系统默认信任。

正式交付还需可信时间戳、Apple Developer ID 和公证权限。硬件密钥或云签名服务无法导出 P12 时需要单独对接供应商。不要在 Issue、日志或仓库里放证书私钥或密码。

从 v3.0.11 起，正式发布也调用同一签名工作流。只读任务先核对工作区标签和产物摘要，再将 ZIP 交给隔离运行器。Windows 逐个核对三个 EXE 的签名身份，macOS 校验 ZIP 和重新挂载的 DMG。自签测试包不进入下载清单，正式版仍使用原有的 Windows 未签名包和 macOS 临时签名包。

更换同名凭据后，Windows 在 Authenticode 返回有效、macOS 在 Developer ID Application 证书通过 Apple 信任链和签名检查时才替换相应下载包。发布任务按最终文件重算 SHA-256。证书替换不包含 Apple 公证，未获得公证授权前仍可能出现系统警告。
