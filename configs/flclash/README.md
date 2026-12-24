# FlClash

[dynamic-country.js](dynamic-country.js) 是可直接导入 FlClash 的扩展脚本。它从当前机场订阅读取节点，过滤官网、剩余流量等信息条目，并按识别到的国家和地区生成自动测速组。

## 应用

1. 每家机场用 URL 单独导入，订阅要能提供 proxies 节点列表。
2. 在「脚本」页添加 dynamic-country.js。更新已有绑定时，在原脚本条目内替换全文并保存。
3. 在每家机场的「扩展 → 扩展脚本」中选同一个脚本。使用「规则」模式，在「默认代理」中选国家或全局自动测速。固定具体线路时用「手动节点」。[FlClash 脚本导入与编辑](https://github.com/concord-net/FlClash/blob/v0.9.5/lib/views/config/scripts.dart) · [扩展脚本绑定](https://github.com/concord-net/FlClash/blob/v0.9.5/lib/views/profiles/extend/script.dart)

## Rhino 和 Adobe 独立断联

在「代理」页打开「Rhino 断联」或「Adobe 断联」策略组，分别控制 `api.mcneel.com` 和脚本中列出的 Adobe 域名。两个新组首次加载均默认选 `REJECT`。选择 `PASS` 后，该组匹配的请求继续按后续规则分流。FlClash 在每台设备的当前机场配置中保存策略组选择。切换后请用新连接验证效果。 [Mihomo 内置策略](https://wiki.metacubex.one/config/proxies/built-in/)

## 更新和回退

- 分流规则编辑 [policy.json](../../rulesets/policy.json)。节点筛选和地区识别编辑 [dynamic-country.source.js](dynamic-country.source.js)，筛选例外集中在 NODE_FILTER 的 keepNames、excludeNames 和 airports 中，节点名称按完整名称匹配。
- 在仓库根目录运行 **python build.py**，用 **python build.py --check** 和 **node --check configs/flclash/dynamic-country.js** 验证生成文件。然后用一份订阅预览，确认信息条目从手动及自动组移除，实际国家组选项仍然可用。
- 在脚本列表用「通过 URL 导入」添加仓库的 Raw JS 地址。启用「资源 → 自动更新」按设定间隔拉取，也可以在脚本旁点「同步」。[FlClash Raw 脚本](https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/configs/flclash/dynamic-country.js) · [FlClash 资源更新机制](https://github.com/concord-net/FlClash/blob/v0.9.5/lib/providers/actions/resources.dart)
- 出现问题时，用 Git 中上一个通过验证的 dynamic-country.js 更新原脚本条目，再打开当前配置的预览检查。
