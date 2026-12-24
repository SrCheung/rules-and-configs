# Loon

## 一个链接导入分流和测速组

建议使用 Loon 3.5.3（1008）或以上版本。复制下面的地址，在 Loon 的「远程配置」中导入并启用。完整配置已经包含本地规则、远程列表和策略组，无需再逐条添加规则。

```text
https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/configs/loon/personal-routing.lcf
```

1. 先备份当前配置。切换到新配置后，在「配置 → 节点订阅」逐家添加机场提供的 Loon 兼容链接，名称自定。已有同名旧版配置的用户可先备份再更新，检查原订阅是否保留，避免重复添加。
2. 刷新节点和规则，使用分流模式。在「默认代理」选择「全局自动测速」或有可用节点的地区。各应用也能独立选择地区。
3. 新增、更换或停用机场只需管理节点订阅。刷新后检查「手动节点」和地区测速组。筛选范围包括本地节点和各订阅，按名称、旗帜、地区代码和常见城市匹配，不查询出口 IP。名称不明的线路可在「手动节点」选择。没有匹配节点的地区组可能为空。
4. 规则列表内容变化时刷新订阅规则即可。策略组、本地规则或列表顺序变化时才需更新整份远程配置。更新前备份，若有「全覆盖更新」请关闭，更新后确认节点订阅仍在。重新导入为另一份配置时可能需要重新添加机场。

[Loon 节点筛选](https://nsloon.app/docs/Node/nodefilter/) · [节点订阅](https://nsloon.app/docs/Node/subscription/)

## 沿用现有配置和机场

在手机上打开 [Loon 规则订阅页](subscriptions.md)，从上到下点击「在 Loon 打开」并选择对应策略。也可以复制各行 Raw 链接，在「配置 → 订阅规则」逐条添加。原来的机场继续在「节点订阅」里管理。 [Loon 导入说明](https://nsloon.app/docs/Scheme/) · [Loon 规则订阅说明](https://nsloon.app/docs/Rule/sub_rule/)

使用文本配置时，也可将 [远程规则片段](https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/configs/loon/rule-subscriptions.conf) 的订阅行追加到现有的 `[Remote Rule]` 段，并按当前配置修改 `policy`。配置里还没有这一段时，连同段标题一起加入。两种添加方式选一种即可。

## 更新旧版 Adobe、McNeel 拦截

如果以前逐条添加过规则，在「订阅规则」中停用或刷新 `inline-reject`。使用完整配置时更新当前配置，确认本地规则中旧的 Adobe 和 `api.mcneel.com` 拦截已移除。原来的机场订阅继续使用。

Loon 优先匹配本地规则，域名规则先于 IP 规则。规则订阅片段沿用主配置原有的 FINAL 策略。iOS 和 tvOS 只接收可移植的域名、IP 等条件，Windows 或 Android 的进程规则省略。 [规则顺序](https://nsloon.app/docs/Rule/) · [进程规则](https://nsloon.app/docs/Rule/process_rule/)

rules/ 下的 inline 列表由共用策略的内联规则生成。其他转换列表来自 MetaCubeX/meta-rules-dat 的同名文本规则集，各列表首行标明来源，许可证见 [rules/LICENSE](rules/LICENSE)。Claude 和下载清单由 Loon 直接订阅 blackmatrix7 的原生列表。
