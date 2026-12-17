**Full** 含本机服务，Mac 和 Linux 随包提供网页，Android 8+ 支持 VPN。**Lite** 可后装网页。**Controller** 只控制其他设备，无需本机代理或 VPN 权限。

### 一套界面管理多台主机

- Mac、Android 和网页共用 Flutter 界面，支持仪表盘布局、主题和语言设置。
- 在「设备管理」点加号添加 Mac、Linux 服务器或 NAS。退出设备页面后保持连接，选择主机即可查看仪表盘。
- 勾选多台主机可批量启停、导入订阅或配置 WebDAV。每台主机独立保存配置。
- 「代理」支持搜索、定位、切换和延迟测试。「配置」显示订阅方提供的流量和到期时间，长按或右键可更新和删除。
- 可查看实时连接、最近请求和 DNS 查询。最近记录只在服务内存中保留，请只给可信设备授权。

### 安装与使用

- **Mac** 打开 DMG，将 FunClash 拖入 Applications。应用采用临时签名，未通过 Apple 公证，首次运行可能被系统拦截。默认本机代理地址为 `127.0.0.1:7890`。
- **Linux / NAS** 在解压目录运行 `./funclash-cli lan 192.168.1.20`，替换为主机自己的内网 IPv4。使用 `funclash-data/panel.link` 中的私密链接登录，核对自签名证书指纹。
- **Android** Full 版点「本机服务」并授权即可使用 VPN。远程管理无需启用本机 VPN。

[使用说明](https://github.com/farfarfun/funclash-dev#产品组合)
