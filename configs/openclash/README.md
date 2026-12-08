# OpenClash

[personal-routing.conf](personal-routing.conf) 是含 [YAML] 段的覆写模块，以 OpenClash v0.48.002 的模块格式制作。它完整替换运行配置中的策略组、规则集和分流规则。每份基础配置通过自身的节点或 `proxy-providers` 提供代理，并可独立维护 DNS 等设置。[OpenClash 覆写模块格式](https://github.com/vernesong/OpenClash/blob/master/.github/skills/openclash-user-guide/16-overwrite-module-format.md)

模块为现有 DNS 分流提供 `private_domain` 和 `cn_domain`，并为 OpenClash 的大陆绕过保留 `oc-cn-domain`。三者均取用公开规则集。

## 应用

1. 在 OpenClash 首页的「覆写模块」添加 personal-routing.conf。通过 URL 添加时，路由器需要能直接下载到该 .conf 的正文。
2. 打开该模块设置，在「匹配配置文件」里选实际使用的配置。要让多家机场共用这套规则，选择「所有配置文件」。启用模块并重启 OpenClash。
3. 在运行配置或面板确认只加载自用策略组与规则集，并检查「自用-手动节点」能读取当前配置的节点。再从连接记录验证国内直连、海外默认代理以及一条应用分流。

## 更新和回退

- 改动共用规则时编辑 [policy.json](../../rulesets/policy.json)，在仓库根目录运行 **python build.py** 和 **python build.py --check**。用新模块更新原有模块条目，再确认匹配的机场配置。
- 修改后看启动日志和最终配置。重点检查规则集是否加载、最终 MATCH 是否指向「自用-默认代理」。
- 回退单次变更时，重新应用 Git 上一个通过验证的 .conf。需要回到机场原有分流时，停用该覆写模块并应用。
