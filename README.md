# funclash-dev

funclash 联合开发仓库，通过 Git 子模块固定多平台客户端与内核仓库的版本，
一次 clone 即可拉齐整套源码用于跨仓库联调。

## 项目

| 目录 | 项目 | 类别 | 说明 |
| --- | --- | --- | --- |
| `apps/funclash` | [funclash](https://github.com/farfarfun/funclash) | app | 基于 FunRoute 的多平台代理客户端（Android、Windows、macOS、Linux） |
| `apps/funclash/core/funroute` | [FunRoute](https://github.com/farfarfun/funroute) | core | Rust 内核。客户端在 `core/src/` 实现桌面 IPC 和 Android JNI 桥接。 |
| `.agents` | [funclash-agents](https://github.com/farfarfun/funclash-agents) | agents | 面向 AI Agent 的 `.agents` 配置、参考文档与多 Skill 仓库 |

具体的环境准备、构建和开发方式见各子项目 README。

## 获取代码

首次克隆时同时拉取子模块：

```bash
git clone --recurse-submodules https://github.com/farfarfun/funclash-dev.git
cd funclash-dev
```

如果已克隆本仓库但 `apps/` 下子模块尚未初始化，可执行：

```bash
git submodule update --init --recursive
```

## 更新子模块

```bash
git submodule update --remote .agents apps/funclash
git -C apps/funclash submodule update --init --recursive
git add .agents apps/funclash
```

子模块指针的更新由本仓库记录，需要随父仓库一起提交。

---

## 关于 farfarfun

[farfarfun](https://github.com/farfarfun) 是一个专注于实用工具库的开源组织，
涵盖云存储、数据处理、AI、多媒体与开发工具链等方向。

- 🏠 组织主页：<https://github.com/farfarfun>
- 📧 联系：farfarfun@qq.com

本项目基于 [MIT](LICENSE) 协议开源。
