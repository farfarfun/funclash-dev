# 原生与控制端的共享界面代码

以下路径均相对 apps/funclash-client。原生应用通过 pubspec.yaml 中已有的 funclash_controller 路径依赖访问公共实现。控制端可独立编译，不反向依赖原生入口。

| 实现 | 两端入口 | 检查 |
| --- | --- | --- |
| controller/lib/widgets/emoji_text.dart | 各自 lib/widgets/text.dart 导出 EmojiText | controller/test/emoji_text_test.dart 检查普通文字、表情字体和字号 |
| controller/lib/common/search.dart | 原生 lib/common/search.dart 转导出，控制端直接使用 | test/common/search_test.dart 覆盖分词、跨字段匹配和缓存 |
| controller/lib/widgets/connection_summary.dart | 两端首页共用连接摘要及订阅提醒优先级 | connection_summary_test.dart |
| controller/lib/common/node_favorites.dart | 设备和配置分区的收藏与过滤 | node_favorites_test.dart |
| controller/lib/common/proxy_snapshot.dart | 会话内增量合并，断开时清空 | proxy_snapshot_test.dart |
| controller/lib/common/task_pool.dart、probe_batch.dart、refresh_subscriptions.dart | 并发上限、批量测速和订阅重试 | 两端任务队列、会话和配置更新测试 |

代理列表的缓存由各自数据提供者管理。导航、返回键、远程会话和本机核心生命周期由各自宿主负责。

## 仍需同步维护

以 v3.0.11 为基线，按 lib 与 controller/lib 下同路径文件配对。将 Dart 包名前缀统一后逐字比较，统计结果如下。

| 路径 | 同路径文件 | 内容相同 | 维护注意事项 |
| --- | ---: | ---: | --- |
| views/proxies/**/*.dart | 8 | 6 | setting、list、provider_list、common、card 和 tab 引用了各自的状态或模型 |
| views/**/*dns*.dart | 4 | 2 | dns_fields、dns_queries 相同，保存前需区分服务能力与本机设置 |
| views/**/*rule*.dart | 2 | 1 | rule_list 相同，规则编辑与提交需按宿主验证 |
| l10n/arb/*.arb | 4 | 4 | 简中、英文、日文、俄文均需同步，Actions 比对目录并分别生成 |

修改共享组件时检查两套入口的分析与测试。原生回归覆盖主题切换、返回键和导航栏，控制端覆盖多设备会话、四语言设备操作和界面尺寸。大列表性能对照使用工作区 test/benchmark.py。
