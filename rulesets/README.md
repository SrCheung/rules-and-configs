# 规则集与路由策略

[policy.json](policy.json) 是 FlClash 和 OpenClash 共用的分流策略源。rule-providers 定义上游、规则类型和下载间隔，rules 定义匹配顺序和出口，proxy-groups 定义策略组及其选项。

## 规则来源

局域网、国内、海外、OpenAI、GitHub 和 YouTube 由 MetaCubeX 提供，Gemini、Claude 和下载由 blackmatrix7 提供。[MetaCubeX](https://github.com/MetaCubeX/meta-rules-dat) · [blackmatrix7](https://github.com/blackmatrix7/ios_rule_script)

客户端运行时按各规则集的 interval 刷新上游内容，初始设置为 86400 秒。规则集名称、匹配顺序和出口调整在这里修改，再生成客户端文件。

## 更新和应用

1. 添加远程规则集时填写 URL、behavior、format、path 和 interval，并在 rules 中加上引用该名称的 RULE-SET 规则。
2. 添加内联规则时，先核对其匹配范围和所引用的策略组。当前局域网直连排在开头，自定义分流在通用规则集前面，MATCH 收尾。[Mihomo 路由规则](https://wiki.metacubex.one/config/rules/)
3. 在仓库根目录运行 **python build.py** 和 **python build.py --check**，再按 [FlClash](../configs/flclash/README.md) 或 [OpenClash](../configs/openclash/README.md) 的步骤应用。

构建时，OpenClash 的自用组和规则集使用独立的名称前缀。Windows 的 cloudflared.exe 进程规则由 FlClash 应用，路由器模块生成时将该条移除。
