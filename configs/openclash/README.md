# OpenClash

[personal-routing.conf](personal-routing.conf) 是含 `[General]`、`[Overwrite]` 和 `[YAML]` 的远程覆写模块，以 OpenClash v0.48.002 的模块格式制作。它完整替换运行配置中的策略组、规则集和分流规则。机场通过 `proxies` 或 `proxy-providers` 提供节点。模块在 OpenClash 完成本机设置后统一整理运行配置，原始订阅文件保持不变。[OpenClash 覆写模块格式](https://github.com/vernesong/OpenClash/blob/master/.github/skills/openclash-user-guide/16-overwrite-module-format.md)

## DNS 与本机设置

机场自带的 DNS 策略、广告拦截、域名映射及子规则不再参与分流，避免引用已替换的规则集。默认上游为阿里和腾讯 DoH，解析上游及节点域名使用 223.5.5.5 和 119.29.29.29。模块保留路由器的 DNS 监听、IPv6、增强模式及 Fake-IP 地址段，并保留 OpenClash 添加的大陆绕过标记。自建上游、hosts 和额外 Fake-IP 例外请在后置本地模块维护。

端口、认证、控制面板和 TUN 等参数沿用 OpenClash 写入的值。请使用 OpenClash v0.48.002 或已验证支持该 Ruby 覆写语法的版本。启动后应同时看到 YAML 和 Ruby 加载记录，只有静态分组时检查 Ruby 是否被跳过。

## 应用

1. 在 OpenClash 首页的「覆写模块」选择远程订阅，填入模块的 Raw URL。[OpenClash Raw 模块](https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/configs/openclash/personal-routing.conf)
2. 打开该模块设置，在「匹配配置文件」里选实际使用的配置。要让多家机场共用这套规则，选择「所有配置文件」。启用模块并重启 OpenClash。
3. 在运行配置或面板确认加载共用的策略组名称与规则集，并检查「手动节点」能读取当前配置的节点。再从连接记录验证国内直连、海外默认代理以及一条应用分流。

## 节点与分组

- 机场直接提供 `proxies` 时，每次启动按节点名称生成实际存在的地区测速组。默认代理可选全局测速、地区测速或手动节点。Google Play 默认全局测速，也可以先选地区，再选该地区的测速组或具体节点。无法确定地区的线路仍可手选，并归入 Google Play 的「未识别地区」。
- 节点筛选只影响策略组选项，保留原节点和中转依赖。常见流量、到期、官网公告会被过滤。筛完为空时手动和全局组使用 REJECT，请检查节点名称。分组与 FlClash 共用地区表、别名、简称及公告标题，路由器不执行 JS 的机场例外、端点校验和全部名称规范化逻辑。
- 只要存在非空 `proxy-providers`（包括混合订阅），覆写阶段可能看不到全部节点。此时沿用 include-all 和固定地区筛选，Google Play 可选固定测速组或手动节点。空地区可能拒绝连接。若 Ruby 覆写被跳过，也会保留静态组，可在日志查找 `skip invalid Overwrite command`。
- 电脑进程和 FlClash 专用策略继续由构建脚本排除。模块会替换机场原有分流，请避免叠加其他整套策略组覆写。

UU 远程已知域名走直连，Parsec 官方 TCP 域名走「默认代理」，Parsec STUN 走直连。路由器按域名和 IP 匹配局域网客户端的连接。Parsec 点对点串流若需固定直连，可按实际对端 IP 加规则。[Parsec 连接要求](https://support.parsec.app/hc/en-us/articles/32381460716180-Parsec-Connectivity-Requirements)

## 更新和回退

- 在 GitHub 编辑 [policy.json](../../rulesets/policy.json) 后，工作流会重新发布模块。OpenClash 可为远程模块设置更新周期，也可在模块页面手动更新。[远程模块更新说明](https://github.com/vernesong/OpenClash/blob/master/.github/skills/openclash-user-guide/17-overwrite-module-examples.md)
- 首次升级请手动刷新原模块并重启 OpenClash 一次。启用远程模块的定时更新后，`RESTART=true` 会在计划下载成功后重启 OpenClash，可能短暂断网，即使文件没有变化也可能重启。建议安排在空闲时段，或关闭模块定时更新，改用手动刷新并重启。规则集自身按各自的 interval 更新。
- [build.py](../../build.py) 从共用策略生成分流，并从 [FlClash 源文件](../flclash/dynamic-country.source.js) 提取词表。修改这些源文件会触发自动发布。修改动态分组算法时需要分别维护 JS 和 Ruby，测试需要 Ruby 3.x、Python 3.12 和 Node.js。
- 修改后看启动日志和最终配置。重点检查规则集是否加载、最终 MATCH 是否指向「默认代理」。
- 回退单次变更时，重新应用 Git 上一个通过验证的 .conf。需要回到机场原有分流时，停用该覆写模块并应用。
