# FunRoute 源码与产品交付边界

## 主分支的来源和许可

| 模块 | 来源与范围 |
| --- | --- |
| funclash-dev | MIT 联合工作区、依赖锁、测试与 GitHub Actions |
| funclash-client | 根目录是独立编写的 MIT Flutter 客户端。`controller/` 沿用源自 FlClash 的 FunClash 1.2.0 界面，经权利人授权按 MIT 发布，保留原作者署名 |
| funclash | 独立的 MIT 组装代码，仅含组装脚本、平台配置和宿主接线 |
| funclash-api、funclash-cli | 按作者确认的自有代码采用 MIT，服务直接调用 FunRoute 的宿主接口 |
| funroute | 私有仓库，公开工作区仅记录提交指针。此前公开版本的授权保持有效 |

两套 Flutter 入口通过协议 v2 访问主机。主机上的 `funclash-service` 直接调用 FunRoute 的宿主接口。正式客户端使用根目录的 Flutter 工程，平台工程来自 Flutter SDK 的标准模板。`controller/` 的独立工作流只构建 Web 预览，随包提供[独立控制端许可证](https://github.com/farfarfun/funclash-client/blob/master/controller/LICENSE)和对应源码。

旧版客户端仍按原许可授权。组装仓库已重置历史并移除旧标签和发布包，旧工作区提交中的客户端指针可能无法再检出。第三方代码、字体和图标保留各自的许可和声明。分发前仍需复核实际依赖、平台模板、资源和第三方许可声明。

## 产品构建与发布

维护者使用已登录的 GitHub CLI 和 Python 3.11 以上版本调度。调度脚本仅传递任务参数和临时下载授权。编译、下载二进制、打包与签名均在 Actions 上完成。

1. 对齐根工作区、内核和 Flutter 版本，依次推送子模块与主工作区。审核根工作区的依赖、锁文件、构建脚本与测试。推送主分支后记录通过的 Flutter 面板任务编号。
2. 在私有仓库的 `master` 上手动执行 `products.yml`，输入已审核的完整工作区提交。任务会核对核心指针并构建 Linux、Mac CLI 与 Android VPN 宿主。仅产品二进制与许可文件进入短期产物。
3. 在工作区运行下列调度命令，替换任务编号。每个公开任务只获得对应产物的短期只读链接和 SHA-256。若队列等待导致链接失效，重新执行调度命令。

```bash
python3 tools/assemble.py linux "$PRODUCT_RUN" --panel "$PANEL_RUN"
python3 tools/assemble.py macos "$PRODUCT_RUN"
python3 tools/assemble.py android "$PRODUCT_RUN"
```

组装工作流统一调用 `python3 apps/funclash/products.py build <平台> <类型> <架构>`。仅在 Actions 上执行。例如 `build macos full arm64`、`build android controller arm64`、`build linux lite x64` 和 `build web panel any`。相同脚本的 `list` 列出组合和预留枚举，`files` 提供核验清单，`table` 只生成当前 Release 的下载表。Mac 产物包含经过校验和只读挂载检查的 DMG 以及 ZIP。

4. 确认所有任务成功，更新 `docs/release-版本号.md`，将相同版本的标签分别推到五个子仓库的固定提交和主仓库。内核仅打标签，不发布独立产物。使用以下命令核对各端产物并汇总文件，工作区只生成 Actions 产物。

```bash
python3 tools/assemble.py release "$PRODUCT_RUN" --linux "$LINUX_RUN" --macos "$MACOS_RUN" --android "$ANDROID_RUN"
```

5. 将上一步成功的工作区校验任务编号传给发布命令。只有 [funclash 的发布任务](https://github.com/farfarfun/funclash/blob/master/.github/workflows/publish.yaml) 创建对外 Release。它核对工作区标签、组装提交、文件清单和每个文件的 SHA-256。

```bash
python3 tools/assemble.py publish "$COLLECT_RUN"
```

6. 执行 `python3 tools/downloads.py` 对照 GitHub 最新正式版的实际下载链接、文件摘要和发布说明。README 只保留最新发布页入口。清理三端调度和发布用的临时 URL 密钥。Android 长期签名材料留在组装仓库的签名任务中。

## 私有边界

公开 Actions 不持有私有仓库的访问凭据。核心源码只由私有任务的只读令牌检出，不共享工作目录、编译缓存、日志和调试符号。变更仓库可见性无法撤回已经公开的源码副本或原有授权。产品机器码仍可能被逆向分析。
