# EasyTier for ROG 魔盒 (GS7) KoolCenter 官改软件中心插件

<p align="center">
  <img src="easytier/res/icon-easytier.png" alt="EasyTier" width="100" height="100">
</p>

<p align="center">
  <a href="https://github.com/Emirie923/easytier-koolcenter/releases/latest"><img src="https://img.shields.io/github/v/release/Emirie923/easytier-koolcenter?color=brightgreen&label=Release" alt="Latest Release"></a>
  <a href="https://github.com/Emirie923/easytier-koolcenter/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-blue.svg" alt="License"></a>
  <img src="https://img.shields.io/badge/Platform-Asuswrt%203006%20%7C%20ARM64-red.svg" alt="Platform">
  <img src="https://img.shields.io/badge/Router-ROG%20GS7%20BE7200-orange.svg" alt="Router">
</p>

本插件专为 **华硕 ROG 魔盒 (ROG GS7 / BE7200)** 及基于 **Asuswrt 3.0.0.6 (3006) 架构的 KoolCenter 官改固件** 深度定制，将轻量、安全、去中心化的全网状 (Full-Mesh) VPN 组网工具 **[EasyTier](https://github.com/EasyTier/EasyTier)** 完整集成到路由器软件中心。

---

## 📥 快速下载

* **最新离线安装包**: 👉 [**easytier.tar.gz**](https://github.com/Emirie923/easytier-koolcenter/releases/latest/download/easytier.tar.gz)
* **MD5 校验文件**: [easytier.tar.gz.md5](https://github.com/Emirie923/easytier-koolcenter/releases/latest/download/easytier.tar.gz.md5)
* **所有历史版本**: [Releases 页面](https://github.com/Emirie923/easytier-koolcenter/releases)

---

## 🌟 固件与硬件环境

| 项目 | 说明 |
| :--- | :--- |
| **适配设备** | **华硕 ROG 魔盒 (ROG GS7 / BE7200 双频)** 及同系列 Wi-Fi 7 / Wi-Fi 6 路由器 |
| **固件平台** | KoolCenter 官改固件（如 `GS7_3.0.0.6_102_58273_koolcenter` 及更新版本） |
| **处理器架构** | 联发科 Filogic 880 (MT7988DV, 四核 ARMv8-A Cortex-A73 64位, `aarch64`) |
| **平台校验标识** | `mtk` (已注入 `.valid` 文件，完美通过 `ks_tar_install.sh` 平台白名单检测) |
| **内置程序** | EasyTier 官方发布版 v2.7.1 (`easytier-core` 核心守护进程 + `easytier-cli` 状态监控工具) |

---

## 🆕 本次更新（插件 v1.3.1 / Core v2.7.1）

> 上游 EasyTier 当前**正式稳定版仍为 v2.6.4**，v2.7.1 是官方标记为 prerelease 的预发布版。本仓库已切换到 v2.7.1，以便提前获得 2.7.x 的修复与新特性；如需回退稳定版，可执行 `python scripts/fetch_core.py --version 2.6.4` 后重新打包。

* **修复重启后不自启（v1.3.1）**：旧版关机脚本会把“服务已启用”写成关闭，导致重启后不自动启动。现已移除该关机脚本，改为 `S98easytier.sh` 在后台执行 `boot`：等待 `skipd` 就绪、恢复看门狗计划任务，并在网络未准备好时延迟重试。覆盖安装后也会按原启用状态自动恢复服务。
* **核心二进制升级**：`easytier-core` / `easytier-cli` 替换为上游 v2.7.1 官方 `easytier-linux-aarch64-v2.7.1.zip` 中的静态链接 ARM64 文件，SHA256 与官方 `SHA256SUMS` 一致，校验记录见 `easytier/bin/SHA256SUMS`。
* **配置兼容性已核对**：简易向导生成的 TOML 字段（`instance_name`、`hostname`、`dhcp`、`ipv4`、`routes`、`listeners`、`network_identity`、`[[peer]]`、`[[proxy_network]]`）与 `-c` 启动参数在 2.7.1 中仍然有效，原有配置可直接沿用。
* **2.7.x 新能力**：在高级 TOML 模式下可使用 Magic DNS（`dns.domain` / `dns.zone`）、UDP FEC（`[flags] enable_udp_fec = true`，需两端同时开启）、DHCPv6（默认关闭）、LZO 压缩等新字段。
* **构建流程可复用**：新增 `easytier/CORE_VERSION` 作为唯一版本来源，`scripts/fetch_core.py` 负责下载/校验/替换/同步版本号；`build.sh` 与 GitHub Actions 均已接入，后续升级核心只需改一个版本号。
* **升级注意事项（来自上游）**：若高级 TOML 中使用了配置服务器，需填写完整 URL；旧版 WireGuard 入口需迁移并重新导出客户端配置；Web 管理端升级前请备份数据库。本插件的默认简易模式不使用这些能力。

---

## 🚀 核心功能特色

1. **深度贴合 ROG 视觉与后台机制**
   * 界面针对 ROG 红黑电竞 UI 主题深度优化，无缝融入华硕 3006 官方后台。
   * 严格遵循 KoolCenter 规范，采用非阻塞异步应答架构，彻底根除耗时操作导致的 `httpd` 崩溃或 504 Gateway Timeout 报错。
2. **简易向导 + 高级 TOML 双模式**
   * **简易向导模式 (推荐)**：直观配置节点名称、网络名称、通信密钥、虚拟 IPv4 (静态 / DHCP)、监听端口以及对端节点列表。
   * **高级 TOML 模式**：提供完整的 TOML 配置文件编辑窗口，支持【一键从简易向导转换生成 TOML 模板】，满足多协议监听 (TCP/UDP/WireGuard) 与进阶加密调优需求。
3. **自动局域网子网代理 (Subnet Proxy)**
   * 自动探测路由器当前 LAN 网段（例如 `192.168.50.0/24`），一键将家庭局域网广播到 EasyTier 虚拟网。
   * 异地手机、笔记本连接 EasyTier 后，可直接访问家中 NAS、台式机、打印机或智能家居后台，无需每台设备分别安装客户端。
4. **内核级防火墙与 NAT 转发策略联动**
   * 启动时自动加载 `tun` 驱动，动态下发 iptables 双向转发及 NAT MASQUERADE 规则，保证跨网段数据包正常回包；停止或卸载时完整清理规则。
5. **集成 easytier-cli 实时监控面板**
   * Web 界面内建 CLI 终端面板，可一键实时查询：
     * 👥 **对端节点 (easytier-cli peer)**: 查看直连/中继模式、通信协议、延迟 (Latency)、丢包率与流量统计。
     * 💻 **本节点状态 (easytier-cli node)**: 查看节点 ID、虚拟 IP、网络拓扑信息。
     * 🗺️ **路由与子网 (easytier-cli route)**: 监控子网转发路由同步状态。
6. **开机自启与看门狗自动守护 (Watchdog)**
   * 注册开机启动（`init.d/S98easytier.sh`）：等待 `skipd` 就绪后后台拉起服务、恢复看门狗，并在网络未准备好时延迟重试；不再注册会改写启用状态的关机脚本。
   * **内置进程看门狗 (Watchdog)**：利用系统 Cron 任务周期性巡检（支持 1/2/5 分钟），遇到网络重载、瞬态波动或进程异常退出时自动拉起重启。
   * **排他文件互斥锁 (Flock)**：全流程加锁防护，彻底杜绝 Web 连续点击、异步请求与定时任务并发踩踏。

---

## 🛠️ 安装教程

### 方法一：软件中心网页端离线安装 (推荐)

1. 前往 [Releases 页面](https://github.com/Emirie923/easytier-koolcenter/releases/latest) 下载 **`easytier.tar.gz`**。
2. 浏览器打开 ROG 魔盒后台（通常为 `http://192.168.50.1`）。
3. 点击左侧菜单进入 **【KoolCenter 软件中心】**（或 **【酷友社软件中心】**）。
4. 切换到 **【离线安装】** 选项卡。
5. 点击“选择文件”上传 **`easytier.tar.gz`**，点击 **【上传并安装】**。
6. 等待安装日志窗口提示“安装完成”并自动关闭。
7. **按 `Ctrl + F5` 强制刷新页面**，即可在插件列表中看到 **EasyTier** 图标。

---

### 方法二：通过 SSH 终端命令行安装 (备用)

如果网页离线安装遇到问题，可使用 SSH 手动安装：

1. 在路由器后台【系统管理】->【系统设置】中开启 **SSH 访问**。
2. 使用终端连接路由器：
   ```bash
   ssh admin@192.168.50.1
   ```
3. 在路由器终端中一键下载并安装：
   ```bash
   cd /tmp
   wget --no-check-certificate https://github.com/Emirie923/easytier-koolcenter/releases/latest/download/easytier.tar.gz
   tar -zxvf easytier.tar.gz
   chmod +x /tmp/easytier/install.sh
   /tmp/easytier/install.sh
   ```
4. 刷新网页后台即可进入插件进行配置。

---

## 📖 配置与使用指南

1. **基本设置**：
   * 打开 EasyTier 插件页面。
   * 勾选 **【开启 EasyTier】** 与 **【开机自启】**。
2. **组网参数 (简易模式)**：
   * **节点名称**: 默认为 `ROG-GS7`（可按需自定义，如 `home-gs7`）。
   * **组网网络名称**: 设定一个网络标识（例如 `my_family_vpn`）。
   * **组网通信密钥**: 设置强密码（加入同一网络的设备必须填写相同的网络名称和密钥）。
   * **虚拟 IPv4**: 建议勾选 **【启用 DHCP 自动分配】**；若需要固定 IP，取消勾选并填入如 `10.144.144.1`。
   * **局域网网段代理**: 默认自动填入路由器当前 LAN 网段（例如 `192.168.50.0/24`），保持默认即可。
   * **对端节点 (Peers)**: 填入公共中继节点或私有节点地址，默认已预设官方公共节点：
     ```text
     tcp://public.easytier.top:11010
     ```
3. **启动服务**：
   * 点击页面底部的 **【保存并应用】**。
   * 顶部状态徽章变为绿色的 **“● 运行中 (PID: xxx)”** 即表示启动成功。
4. **状态与节点监控**：
   * 切换至 **【🌐 节点与对端状态 (CLI)】** 标签页。
   * 点击 **【查看对端节点】** 即可实时看到连接的远端设备 IP、延时与传输情况。

---

## ❓ 常见问题排查 (FAQ)

1. **提示“不是ASUS mtk平台的离线包”？**
   * 本安装包内已经将 `mtk`、`hnd`、`qca` 等全平台标识写入 `.valid` 文件，完全通过平台校验。请确保上传的是未经解压重压的完整 `easytier.tar.gz`。
2. **异地设备连接后无法 ping 通家中局域网电脑？**
   * 请确认电脑自身的本地防火墙（如 Windows Defender 防火墙）是否拦截了 ICMP 回显请求。
   * 确认路由器 Web 界面中的“局域网网段代理”与实际家庭网段相符（例如实际是 `192.168.50.x`，代理配置需为 `192.168.50.0/24`）。
3. **服务刚启动后莫名自行退出，日志显示 `terminate signal received, exiting...`？**
   * **子网代理 CIDR 冲突（最常见致命原因）**：如果路由器是二级路由（WAN 口获取到光猫的 `192.168.1.x`），而 EasyTier 网络的其他节点广播了 `192.168.1.0/24`，或者本设备误将 `192.168.1.0/24` 设为了代理；系统一旦添加指向 `tun0` 的路由，本路由器的默认网关就会被劫持导致全网断开。华硕固件检测到 WAN 掉线后会触发网络重载，进而发送信号终止 EasyTier。**解决办法**：请将子网代理修改为与上级光猫不同的内网网段（如 `192.168.50.0/24`），并确保对端没有重复广播相同的网段。
   * **看门狗与并发锁保障**：最新版本已内置看门狗守护进程（Watchdog）以及排他互斥锁（Flock）。即使遇到偶发瞬态网络波动或信号干扰，看门狗也会在 1~2 分钟内自动重新拉起服务。
4. **如何彻底卸载？**
   * 在软件中心已安装插件列表中点击 EasyTier 下方的“卸载”按钮即可；或在 SSH 下执行：
     ```bash
     sh /koolshare/scripts/uninstall_easytier.sh
     ```
5. **从 2.6.4 升级到 2.7.1 需要注意什么？**
   * 直接通过软件中心“离线安装”上传新的 `easytier.tar.gz` 覆盖即可，dbus 中的组网配置会保留；安装脚本会自动把核心版本标识更新为 2.7.1。
   * 如果使用了高级 TOML 模式中的配置服务器或 WireGuard 入口，请按上文“本次更新”中的上游注意事项迁移；简易向导模式无需改动。
   * 升级后可在插件页顶部看到 `v1.3.1 (Core v2.7.1)`，若仍显示旧版本号，请强制刷新页面（`Ctrl + F5`）。

---

## 🔧 开发者：跟进 EasyTier 新版本

版本唯一来源：`easytier/CORE_VERSION`。

```bash
# 1. 拉取并校验指定版本的官方 aarch64 二进制，同时同步所有版本号
python3 scripts/fetch_core.py --version 2.7.1

# 2. 只校验本地二进制（不联网）
python3 scripts/fetch_core.py --verify-only

# 3. 一键重新打包（自动先校验二进制，再生成 easytier.tar.gz 和 .md5）
./build.sh
```

在 GitHub 上也可以直接手动触发 **Build and Release** 工作流并填写 `core_version`，CI 会自动下载、校验、打包并发布；推送 `v<版本号>` 标签同样会触发。

脚本会从官方 Release 的 `SHA256SUMS` 中查找对应架构的资产并校验，校验不通过会直接终止，避免把损坏或被替换的二进制打进安装包。

> 仓库本身不保存二进制文件（`.gitignore` 已排除 `easytier-core` / `easytier-cli` 和图标）。`build.sh` 与 CI 会按 `CORE_VERSION` 自动下载官方二进制和图标后再打包，因此仓库始终保持轻量、可审计。

---

## 🤖 自动跟进上游更新

仓库已配置 **Auto Update EasyTier Core** 工作流：

* 每天自动检查一次 EasyTier 官方 Release（默认包含预发布版，跳过滚动的 `nightly`）；
* 发现比 `easytier/CORE_VERSION` 更高的版本时，自动下载并校验官方二进制、更新所有版本号、重新打包、提交代码并创建/更新 GitHub Release；
* 路由器上已安装的插件**不会自动变化**，需要到 Releases 页面下载最新的 `easytier.tar.gz` 覆盖安装。

也可以在 Actions 页面手动运行该工作流；填写 `stable_only=true` 可切换为只跟随正式稳定版。若不想启用自动更新，可在仓库 **Settings → Actions → General** 中禁用工作流，或删除 `.github/workflows/auto-update.yml`。

---

## 📄 开源许可

本项目基于 [Apache License 2.0](LICENSE) 开源。EasyTier 核心代码版权归原作者 [EasyTier Team](https://github.com/EasyTier/EasyTier) 所有。
