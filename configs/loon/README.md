# Loon

## 沿用现有配置和机场

打开现有 Loon 配置，将片段中的订阅行追加到现有的 [Remote Rule] 段。配置里还没有这一段时，连同段标题一起加入。也可以在「配置 → 订阅规则」逐条添加所需的 Raw 链接。 [远程规则片段](https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/configs/loon/rule-subscriptions.conf) · [Loon 规则订阅说明](https://nsloon.app/docs/Rule/sub_rule/)

保持片段中的规则顺序，将 policy 改为当前配置里的对应策略组名。使用 Google Play 独立策略时，把片段中两个 Google Play 条目都指向该组。已有的机场订阅继续在「节点订阅」维护，后续用 Loon 的规则资源更新入口刷新列表。新增策略或改变列表顺序时，重新对照一次最新片段。

## 新建完整配置

使用 Loon 3.5.3（build 1008）或以上版本。App Store、Windows Update、UU 远程域名和下载规则走直连。Parsec 登录域名跟随「默认代理」，STUN 域名走直连。Google Play 等应用可以选择可用的地区测速组。 [配置 Raw 地址](https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/configs/loon/personal-routing.lcf) · [Loon 导入说明](https://nsloon.app/docs/Scheme/)

1. 在 Loon 的远程配置入口粘贴 Raw 地址，导入配置。
2. 打开配置里的节点订阅「机场订阅」，把占位地址换成该机场的 Loon 订阅链接并启用。这一项在配置文本的 [Remote Proxy] 段。每家机场可以各存一份配置。
3. 刷新节点和规则资源，选择分流模式。以后更新远程配置时，若界面提供「全覆盖更新」，关闭该开关以保留设备里的机场订阅。

Loon 优先匹配本地规则，域名规则先于 IP 规则。规则订阅片段沿用主配置原有的 FINAL 策略。iOS 和 tvOS 只接收可移植的域名、IP 等条件，Windows 或 Android 的进程规则省略。 [规则顺序](https://nsloon.app/docs/Rule/) · [进程规则](https://nsloon.app/docs/Rule/process_rule/)

rules/ 下的 inline 列表由共用策略的内联规则生成。其他转换列表来自 MetaCubeX/meta-rules-dat 的同名文本规则集，各列表首行标明来源，许可证见 [rules/LICENSE](rules/LICENSE)。Claude 和下载清单由 Loon 直接订阅 blackmatrix7 的原生列表。
