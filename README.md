<h1 align="center">
  clashctl
</h1>

<p align="center">
  Linux 上的 Mihomo / Clash 安装与管理工具<br />
  <sub>（原 <code>clash-for-linux-install</code>）</sub>
</p>

<p align="center">
  <a href="https://www.star-history.com/nelvko/clashctl">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/badge?repo=nelvko/clashctl&type=rank&theme=dark" />
      <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/badge?repo=nelvko/clashctl&type=rank" />
      <img alt="Star History Rank" src="https://api.star-history.com/badge?repo=nelvko/clashctl&type=rank" />
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://github.com/nelvko/clashctl/actions/workflows/shell-tests.yml"><img alt="Shell tests" src="https://github.com/nelvko/clashctl/actions/workflows/shell-tests.yml/badge.svg" /></a>
  <img alt="Platform: Linux" src="https://img.shields.io/badge/platform-Linux-blue?logo=linux&amp;logoColor=white" />
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/github/license/nelvko/clashctl" /></a>
  <img alt="Language: Shell" src="https://img.shields.io/github/languages/top/nelvko/clashctl" />
  <a href="https://github.com/nelvko/clashctl/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/nelvko/clashctl" /></a>
  <a href="https://deepwiki.com/nelvko/clashctl"><img src="https://deepwiki.com/badge.svg" alt="Ask DeepWiki"></a>
</p>

<table>
  <tr>
    <td width="180" align="center" valign="middle">
      <a href="https://mtnapi.com/r/cvctl">
        <img width="100" alt="千山算力" src="https://github.com/user-attachments/assets/6c2ca4ff-0fe7-4c14-a3ac-fe8225fa6c49" />
      </a>
    </td>
    <td valign="middle">
      <b><a href="https://mtnapi.com/r/cvctl">千山算力</a></b> 是一家稳定、低价的 AI 服务中转商，GPT 模型最低倍率 0.07x，支持最新生图模型 GPT 2.6，生图价格低至 0.05/张。每周四推出限时活动，不定期开展福利活动，每日签到领鸡蛋，支持开票。欢迎广大用户接入，<a href="https://mtnapi.com/register?aff=78G6G6YTQSP4">注册免费申请额度</a>。
    </td>
  </tr>
  <tr>
    <td width="180" align="center" valign="middle">
      <a href="https://get.sushi3.cloud/#/home?code=aHno9F9G">
        <img width="80" alt="寿司云" src="https://github.com/user-attachments/assets/ef609476-caf8-49bf-981d-651b2875a3a0" />
      </a>
    </td>
    <td valign="middle">
      <b><a href="https://get.sushi3.cloud/#/home?code=aHno9F9G">寿司云</a></b> 是 AI 用途优先的 VPN，着重优化 GPT、Claude、Gemini 等海外 AI 的使用体验，提供家宽节点和中国三网优化线路。<a href="https://get.sushi3.cloud/#/home?code=aHno9F9G">注册免费体验 1 天</a>。
    </td>
  </tr>
  <tr>
    <td width="180" align="center" valign="middle">
      <a href="https://api.muteki.site/register?aff=nelvko&promo=nelvko">
        <img width="180" alt="MaruCode" src="https://github.com/user-attachments/assets/48680ff3-ffbb-492b-82ec-5e85e9502e62" />
      </a>
    </td>
    <td valign="middle">
      <b><a href="https://api.muteki.site/register?aff=nelvko&promo=nelvko">MaruCode</a></b> 是一家偶尔做做慈善的小破站 API，自营号池，主要提供 Codex、Claude Code、GPT Image 等主流模型，支持 WebSocket 协议，明码标价（Codex 0.25x, CC 1.5x），透明汇率（1:1）<a href="https://images-2.muteki.site">生图工作台🖼️</a>
    </td>
  </tr>
</table>

<p align="center">
  <img src="https://github.com/user-attachments/assets/471f3acb-faca-4610-a02e-5294e003301e" alt="preview" width="800" />
</p>

## ✨ 特性

- **开箱即用**：一键部署 `mihomo` 内核、Web 面板及运行依赖。
- **广泛兼容**：支持 `root` 与普通用户，适配主流 Linux 发行版及容器环境。兼容 systemd、OpenRC 等服务方式，提供 Bash、Zsh 和 Fish 命令集成。
- **功能丰富**：涵盖代理开关、内核启停、状态查看、日志追踪等常用操作，支持 Web 面板、TUN 模式、内核升级及 `Mixin` 配置。
- **订阅管理**：支持多订阅添加、切换与更新，集成 [subconverter](https://github.com/asdlokj1qpi233/subconverter) 实现订阅格式转换。

## 按用户统计代理流量

这个分支在上游基础上增加可选的 `clashctl traffic` 命令。它需要 Linux、Python 3.10+ 和 Mihomo 的本机控制接口。使用安装环境已有的 yq v4 读取 YAML。进入已加载本分支的终端后，可以这样启用。

```bash
clashctl traffic start --inbound-port 7890 --interval 1
clashctl traffic status
clashctl traffic top 24h
clashctl traffic live
clashctl traffic export --since 7d
clashctl traffic snapshot
```

- `--inbound-port` 指定要统计的本机 TCP 代理端口。省略它会统计该控制器的全部入站连接。切换范围时应使用独立的状态目录，避免混合历史。
- `--port` 指仪表盘端口，默认监听 `127.0.0.1:8765`。同机其他账号可能访问此地址。勿将它公开转发。仪表盘显示账号、连接数和字节数，不展示目标地址或请求内容。
- 优先按代理认证账号归属，再按客户端套接字的 Linux UID 判断。共享服务只能归属到运行服务的账号。无法确定个人时保留来源或未知标记。首次成功采样建立基线，采样间结束的连接可能漏计。中断期间无法补记。
- 按分钟将增量写入 SQLite，历史统计按时间和身份建立联合主键。`today` 从 UTC 零时开始，`24h` 和 `7d` 为滚动窗口。查询过期数据时命令行会发出提示。
- 状态位于 `${XDG_STATE_HOME:-~/.local/state}/clashctl/`。`snapshot` 对在线库做一致性备份，压缩后试恢复并校验，保留最近 14 份每日快照。使用 `clashctl traffic restore ARCHIVE NEW_DB` 恢复到新文件，命令拒绝覆盖已有库。启用定时备份时请调用同一安装的 `snapshot` 命令。
- 旧版数据库升级前先停采集器，再执行 `clashctl traffic migrate`。程序保留一份独立备份，在事务中逐行比对新旧统计，升级后再启动采集器。通过服务管理器运行时，用相同的服务管理器完成启停。只使用一个采集进程写入同一状态目录。
- 下文默认安装与更新入口指向上游。本分支的维护方式是先同步上游到 fork 的 `master`，再将它合入 `traffic-accounting` 分支。部署前检查变更并运行 `python3 -B -m unittest discover -s tests` 和 `bash tests/run-all.sh command-load test_traffic_shell`。更新时保留本分支，避免直接切换到不含采集器的上游版本。

## 📦 安装

首次安装或从旧版升级，执行以下命令（已加速）：

```bash
GH_PROXY=https://gh-proxy.org/
curl -fsSL "${GH_PROXY}https://raw.githubusercontent.com/nelvko/clashctl/HEAD/install.sh" | \
  bash -s -- --gh-proxy "$GH_PROXY"
```

- `GH_PROXY`：[GitHub 下载加速代理](https://gh-proxy.org/)，失效时可更换[其他可用地址](https://ghproxy.link/)。
- 没有订阅？[click me](https://get.sushi3.cloud/#/home?code=aHno9F9G)

## 🚀 快速上手

添加并启用订阅（可选）：

```bash
clashctl sub add --use "<订阅链接>"
```

开启当前终端代理：

```bash
# 自动启动内核，并开启当前终端代理
clashctl on

# 测试连通性
curl -I https://www.google.com
```

## ⌨️ 命令一览

```text
Usage:
  clashctl COMMAND [OPTIONS]

Commands:
  on                    启用当前终端代理，自动启动内核
  off                   关闭当前终端代理，默认保留内核运行
  start                 仅启动内核
  stop                  仅停止内核
  status                内核、终端代理状态及代理地址
  ui                    面板地址
  sub                   订阅管理
  node                  节点切换
  traffic               按账号查询代理用量、导出报表及备份
  tun                   Tun 模式
  mixin                 Mixin 配置
  secret                Web 密钥
  log                   查看日志
  upgrade               升级内核
  update                更新 clashctl
  version               脚本和内核版本

Global Options:
  -h, --help            显示帮助信息
  -v, --version         显示版本信息
```

使用示例与进阶配置，详见 [Wiki](https://github.com/nelvko/clashctl/wiki)。

## 🔄 更新

```bash
# 更新 clashctl 上游版本
clashctl update

# 升级代理内核
clashctl upgrade
```

## 🗑️ 卸载

```bash
# 清理当前 Shell 的代理环境变量（卸载脚本无法清理）
clashctl off

# 执行卸载脚本
bash "$CLASHCTL_HOME/uninstall.sh"
```

卸载会删除安装目录及其数据，需要保留的内容请提前备份。`.clashctl-backups/` 中的恢复资料会保留，确认无需回退后可手动清理。

## 📖 文档

- [Wiki](https://github.com/nelvko/clashctl/wiki)
- [常见问题](https://github.com/nelvko/clashctl/wiki/FAQ)

## ⭐ Star History

<a href="https://www.star-history.com/?repos=nelvko%2Fclashctl&type=date&legend=top-left">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=nelvko/clashctl&type=date&theme=dark&legend=top-left" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=nelvko/clashctl&type=date&legend=top-left" />
   <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=nelvko/clashctl&type=date&legend=top-left" />
 </picture>
</a>

## ⚠️ 特别声明

- 编写本项目主要是为了学习和研究 `Shell` 编程，不得将项目内容用于违反适用法律法规及相关规定的活动。
- 本项目保留对本声明进行补充或修改的权利。使用本项目前，请阅读并遵守本声明。
