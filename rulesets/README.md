# 规则集与路由策略

[policy.json](policy.json) 是 FlClash、OpenClash 和 Loon 共用的分流策略源。rule-providers 定义上游、规则类型和下载间隔，rules 定义匹配顺序和出口，proxy-groups 定义策略组及其选项。

在 `flclash-only-groups` 中登记的策略组及以这些组为出口的规则，只发布到 FlClash。当前用于 Rhino 和 Adobe 独立断联开关。

## 规则来源

当前规则集来自 MetaCubeX 和 blackmatrix7。各规则集的地址、匹配行为和文件格式以[仓库首页的 URL 表](../README.md#规则集-url)为准。[MetaCubeX](https://github.com/MetaCubeX/meta-rules-dat) · [blackmatrix7](https://github.com/blackmatrix7/ios_rule_script)

客户端运行时按各规则集的 interval 刷新上游内容，初始设置为 86400 秒。规则集名称、匹配顺序和出口调整在这里修改，再生成客户端文件。

## 更新和应用

1. 添加远程规则集时填写 URL、behavior、format、path 和 interval，并在 rules 中加上引用该名称的 RULE-SET 规则。
2. 添加内联规则时，先核对其匹配范围和所引用的策略组。当前局域网直连排在开头，自定义分流在通用规则集前面，MATCH 收尾。[Mihomo 路由规则](https://wiki.metacubex.one/config/rules/)
3. 提交到 main 后，GitHub Actions 生成并发布三份配置。本地预览可运行 **python build.py** 和 **python build.py --check**。

Loon 使用 MetaCubeX 同目录的文本规则生成配套列表，blackmatrix7 规则使用它提供的 Loon 版链接。Loon 的本地规则优先于远程列表，设备进程匹配从通用配置中略去。[Loon 规则优先级](https://nsloon.app/docs/Rule/)

OpenClash 使用与 FlClash 一致的常用策略组名称。OpenClash 的大部分规则集使用 `personal-` 前缀，局域网和国内域名规则集保留 `private_domain` 和 `cn_domain` 两个名称，供现有 DNS 分流配置引用。生成 OpenClash 模块时会跳过客户端进程规则及 [构建脚本](../build.py) 中明确限定给 FlClash 的规则。域名匹配与进程匹配各写一条，方便路由器使用对应的域名策略。

## 策略组图标

在 [policy.json](policy.json) 的 `group-icons` 中按完整组名维护 HTTPS 图片地址。Loon 使用 `img-url`，FlClash 和 OpenClash 使用 `icon`。地区测速组和 Google Play 对应地区共用旗帜。动态组根据机场节点生成，客户端或面板需支持显示图标。更新时刷新完整配置、扩展脚本或覆写模块。

功能和应用图标引用 [Qure Color](https://github.com/Koolson/Qure)、[fmz200](https://github.com/fmz200/wool_scripts)、[Dashboard Icons](https://github.com/homarr-labs/dashboard-icons) 及 Google 网站图标服务。旗帜来自 [Twemoji](https://github.com/jdecked/twemoji)，由 Twitter 和其他贡献者按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 授权。图标均由客户端远程加载。

[icons](icons/) 中的 PNG 通过仓库直链提供，避免客户端请求图标时依赖重定向。JAVDb 使用由 Google 网站图标服务返回的 javdb.com 站点图标，Rhino 使用 [McNeel 的标志](https://www.rhino3d.com/images/rhino-logo.png)，Adobe 使用 [Dashboard Icons 的品牌图标](https://github.com/homarr-labs/dashboard-icons/blob/main/png/adobe.png)。Rhino 和 Adobe 断联开关仅在 FlClash 显示。

## Muse（Meta AI）

三端的 Muse 策略组匹配 `muse.ai`、`meta.ai` 和它们的子域名，排在通用 Meta 关键词前，默认跟随「默认代理」。图标取自 [Muse 官网图标包](https://muse.ai/favicon.ico) 内的 128 × 128 PNG。使用 Loon 单条订阅时，添加 [Muse 列表](../configs/loon/rules/inline-muse.list) 并放在 `inline-default-proxy` 前。完整配置已包含这两条规则。
