# 原生与控制端的共享界面代码

以下路径均相对 apps/funclash-client。原生应用通过 pubspec.yaml 中已有的 funclash_controller 路径依赖访问公共实现。控制端可独立编译，不反向依赖原生入口。

| 实现 | 两端入口 | 检查 |
| --- | --- | --- |
| controller/lib/widgets/emoji_text.dart | 各自 lib/widgets/text.dart 导出 EmojiText | controller/test/emoji_text_test.dart 检查普通文字、表情字体和字号 |
| controller/lib/common/search.dart | 原生 lib/common/search.dart 转导出，控制端直接使用 | test/common/search_test.dart 覆盖分词、跨字段匹配和缓存 |
| controller/lib/widgets/connection_summary.dart | 两端首页共用连接摘要和订阅提醒展示 | connection_summary_test.dart |
| controller/lib/common/node_favorites.dart | 设备和配置分区的收藏与过滤 | node_favorites_test.dart |
| controller/lib/common/proxy_snapshot.dart | 会话内增量合并，断开时清空 | proxy_snapshot_test.dart |
| controller/lib/common/task_pool.dart、probe_batch.dart、refresh_subscriptions.dart | 界面进度、测速请求合并和用户点击重试 | 两端任务队列、会话和配置更新测试 |

代理列表的缓存由各自数据提供者管理。导航、返回键、远程会话和本机核心生命周期由各自宿主负责。

## v3.0.19 的业务边界

- 原生端的 `lib/common/rust_runtime_native.dart` 注册 Rust 调用入口。独立控制端的 `controller/lib/common/api_worker_web.dart` 将调用发送到 Web Worker。浏览器和鸿蒙内置面板加载同一份由 [funclash-api/profile](../apps/funclash-api/profile) 编译的 Wasm。
- 配置与 YAML 处理、启动恢复、节点排序、测速选择、订阅提醒和正式版本检查由 Rust 处理。Flutter 负责本地化、表单和列表显示。批量订阅更新的重试弹窗由用户确认，面板按协议将同一轮测速请求合并发送。
- 原生业务数据的事务、迁移、备份恢复与 WebDAV 由 [funclash-api/storage](../apps/funclash-api/storage) 管理。控制端向目标主机发送变更请求。`test/lint/platform_layering_test.dart` 扫描两端生产 Dart 代码中的数据库与 YAML 库依赖。
- 原生端保留桌面进程管理，Android 保留 ServiceState，鸿蒙保留系统 VPN 扩展。调用权限、会话隔离和配置生效判断在 Rust 中验证。

## v3.0.17 共用实现（历史）

v3.0.16 的 358 个控制端 Dart 文件中，有 340 个在原生端存在同路径文件。排除生成文件并统一两个包的导入前缀后，255 个内容相同。相同的代码可能引用不同的宿主模型和状态，因此逐个检查依赖后再复用。

首批合并 26 个字节相同、只依赖 SDK 或外部库的实现，保留原生端导出入口，净减少 3,382 行重复实现。两端的源码来自同一提交，控制端仍能独立生成、分析、测试和打包。原生回归检查控制端对原生包的反向导入。

- 公共模型和工具包括启动记录、桌面启动参数、异常、定长列表、输入限制、集合操作、日志解析、Provider 读取和 YAML 写入。
- 主题与动画包括颜色、字体、圆角和运动曲线。
- 组件包括焦点、侧滑返回、页面过渡、延迟入栈、列表动画、排序列表、显隐动画、指针分发和波形绘制等。

## 仍需同步维护

以 v3.0.11 为基线，按 lib 与 controller/lib 下同路径文件配对。将 Dart 包名前缀统一后逐字比较，统计结果如下。

| 路径 | 同路径文件 | 内容相同 | 维护注意事项 |
| --- | ---: | ---: | --- |
| views/proxies/**/*.dart | 8 | 6 | setting、list、provider_list、common、card 和 tab 引用了各自的状态或模型 |
| views/**/*dns*.dart | 4 | 2 | dns_fields、dns_queries 相同，保存前需区分服务能力与本机设置 |
| views/**/*rule*.dart | 2 | 1 | rule_list 相同，规则编辑与提交需按宿主验证 |
| l10n/arb/*.arb | 4 | 4 | 简中、英文、日文、俄文均需同步，Actions 比对目录并分别生成 |

修改共享组件时检查两套入口的分析与测试。原生回归覆盖主题切换、返回键和导航栏，控制端覆盖多设备会话、四语言设备操作和界面尺寸。大列表性能对照使用工作区 test/benchmark.py。
