# FunRoute 源码与产品交付边界

## 模块与许可

| 模块 | 职责与许可 |
| --- | --- |
| funclash-dev | MIT 联合工作区、依赖锁、测试与 GitHub Actions |
| funclash-client | MIT Flutter 客户端、Web 面板和多设备会话 |
| funclash | MIT 组装脚本、平台配置和宿主接线 |
| funclash-api、funclash-cli | MIT 服务接口、主机状态管理与命令行入口 |
| funroute | 私有代理内核，公开工作区仅记录提交指针 |

所有 Flutter 产品从同一个入口构建，通过协议 v2 访问主机。主机上的 `funclash-service` 直接调用 FunRoute 的宿主接口。分发时须保留[客户端版权和许可声明](https://github.com/farfarfun/funclash-client/blob/master/LICENSE)。第三方代码、字体和图标遵循各自的许可。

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

公开 Actions 不持有私有仓库的访问凭据。核心源码只由私有任务的只读令牌检出，不共享工作目录、编译缓存、日志和调试符号。产品机器码仍可能被逆向分析。
