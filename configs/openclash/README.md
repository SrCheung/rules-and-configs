# OpenClash

[personal-routing.conf](personal-routing.conf) 是含 [YAML] 段的覆写模块，以 OpenClash v0.48.002 的模块格式制作。它完整替换运行配置中的策略组、规则集和分流规则。每份基础配置通过自身的节点或 `proxy-providers` 提供代理，并可独立维护 DNS 等设置。[OpenClash 覆写模块格式](https://github.com/vernesong/OpenClash/blob/master/.github/skills/openclash-user-guide/16-overwrite-module-format.md)

模块为现有 DNS 分流提供 `private_domain` 和 `cn_domain`，并为 OpenClash 的大陆绕过保留 `oc-cn-domain`。三者均取用公开规则集。

## 应用

1. 在 OpenClash 首页的「覆写模块」选择远程订阅，填入模块的 Raw URL。[OpenClash Raw 模块](https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/configs/openclash/personal-routing.conf)
2. 打开该模块设置，在「匹配配置文件」里选实际使用的配置。要让多家机场共用这套规则，选择「所有配置文件」。启用模块并重启 OpenClash。
3. 在运行配置或面板确认加载共用的策略组名称与规则集，并检查「手动节点」能读取当前配置的节点。再从连接记录验证国内直连、海外默认代理以及一条应用分流。

Google Play 默认全局自动测速，也可选择国家或地区组以及「手动节点」。地区组按当前机场的节点名称筛选。选择没有匹配节点的地区会拒绝该组的连接。

UU 远程已知域名走直连，Parsec 官方 TCP 域名走「默认代理」，Parsec STUN 走直连。路由器按域名和 IP 匹配局域网客户端的连接。Parsec 点对点串流若需固定直连，可按实际对端 IP 加规则。[Parsec 连接要求](https://support.parsec.app/hc/en-us/articles/32381460716180-Parsec-Connectivity-Requirements)

## 更新和回退

- 在 GitHub 编辑 [policy.json](../../rulesets/policy.json) 后，工作流会重新发布模块。OpenClash 可为远程模块设置更新周期，也可在模块页面手动更新。[远程模块更新说明](https://github.com/vernesong/OpenClash/blob/master/.github/skills/openclash-user-guide/17-overwrite-module-examples.md)
- 修改后看启动日志和最终配置。重点检查规则集是否加载、最终 MATCH 是否指向「默认代理」。
- 回退单次变更时，重新应用 Git 上一个通过验证的 .conf。需要回到机场原有分流时，停用该覆写模块并应用。
