# 规则集与软件配置

这个仓库管理个人分流策略及 FlClash、OpenClash 和 Loon 配置。每家机场继续在客户端里单独维护订阅。

Loon 推荐用[一个链接导入全部分流和地区测速组](configs/loon/README.md)，再在设备上逐家添加机场，订阅名称自定。

仅在原有 Loon 配置里添加规则时，打开 [Loon 规则订阅页](configs/loon/subscriptions.md)，按顺序点选需要的规则和策略组。

[如何推送规则并让客户端沿用原链接更新](PUBLISH.md) · [复制客户端 Raw 地址](#仓库文件地址)

## 规则集 URL

下列地址与 [policy.json](rulesets/policy.json) 中的 `rule-providers` 一致。配置时填写对应的 URL、`behavior` 和 `format`。

| 规则集 | behavior / format | URL |
| --- | --- | --- |
| 局域网域名 `lan-domain` | `domain` / `mrs` | <https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/private.mrs> |
| 局域网 IP `lan-ip` | `ipcidr` / `mrs` | <https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geoip/private.mrs> |
| OpenAI `openai` | `domain` / `mrs` | <https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/openai.mrs> |
| Gemini `gemini` | `domain` / `mrs` | <https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/google-gemini.mrs> |
| Claude `claude` | `classical` / `yaml` | <https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Clash/Claude/Claude.yaml> |
| GitHub `github` | `domain` / `mrs` | <https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/github.mrs> |
| YouTube `youtube` | `domain` / `mrs` | <https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/youtube.mrs> |
| 下载 `download` | `classical` / `yaml` | <https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Clash/Download/Download.yaml> |
| 国内域名 `china-domain` | `domain` / `mrs` | <https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/cn.mrs> |
| 国内 IP `china-ip` | `ipcidr` / `mrs` | <https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geoip/cn.mrs> |
| 海外域名 `overseas` | `domain` / `mrs` | <https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/geolocation-!cn.mrs> |
| Google Play `google-play` | `domain` / `mrs` | <https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/google-play.mrs> |
| Netflix `netflix` | `domain` / `mrs` | <https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/netflix.mrs> |
| Disney+ `disney` | `domain` / `mrs` | <https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/disney.mrs> |
| JAVDb `javdb` | `domain` / `mrs` | <https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/javdb.mrs> |
| PikPak `pikpak` | `domain` / `mrs` | <https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/pikpak.mrs> |

## 仓库文件地址

| 文件 | GitHub 查看 | Raw URL |
| --- | --- | --- |
| 共用分流策略 JSON | [policy.json](rulesets/policy.json) | <https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/rulesets/policy.json> |
| FlClash 扩展脚本 | [dynamic-country.js](configs/flclash/dynamic-country.js) | <https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/configs/flclash/dynamic-country.js> |
| OpenClash 覆写模块 | [personal-routing.conf](configs/openclash/personal-routing.conf) | <https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/configs/openclash/personal-routing.conf> |
| Loon 远程配置 | [personal-routing.lcf](configs/loon/personal-routing.lcf) | <https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/configs/loon/personal-routing.lcf> |
| Loon 规则订阅片段 | [rule-subscriptions.conf](configs/loon/rule-subscriptions.conf) | <https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/configs/loon/rule-subscriptions.conf> |

FlClash、OpenClash 和 Loon 完整配置使用上表对应的 Raw 地址。Loon 单条规则订阅使用 [Loon 规则订阅页](configs/loon/subscriptions.md) 里的链接。GitHub Actions 在原路径更新生成文件。

## 目录

| 位置 | 用途 |
| --- | --- |
| [规则集与路由策略](rulesets/README.md) | 三个客户端共用的规则源、规则顺序和策略组选项 |
| [软件配置](configs/README.md) | 各客户端的交付文件和应用说明 |
| [FlClash](configs/flclash/README.md) | 电脑端扩展脚本、节点过滤、国家自动测速 |
| [OpenClash](configs/openclash/README.md) | 路由器端覆写模块 |
| [Loon](configs/loon/README.md) | Loon 远程配置与机场订阅填写位置 |

## 更新和交接

首次发布、命令行推送、验证和回退见[发布指南](PUBLISH.md)。

1. 编辑共用的 [policy.json](rulesets/policy.json) 并提交到 main。调整 FlClash 节点筛选或国家识别时编辑 [脚本源文件](configs/flclash/dynamic-country.source.js)。
2. [GitHub Actions](https://github.com/SrCheung/rules-and-configs/actions/workflows/publish-routing.yml) 生成并验证三份客户端配置，再提交到各自固定的 Raw 路径。工作流也每天检查 Loon 转换规则的上游数据，有变更才发布。
3. 本地预览时，可在仓库根目录用 Python 生成并验证。

   ~~~sh
   python -m pip install -r requirements.txt
   python build.py
   python build.py --check
   node --check configs/flclash/dynamic-country.js
   ~~~

4. 按对应客户端的 README 应用，验证规则命中和可用节点。需要回退时，在 Git 上恢复相应的策略源，等待工作流生成。

机场订阅链接、节点凭据和本机参数保存在各设备的客户端中。需要保存本机配置副本时，可以用 `*.local.*` 文件名使 Git 忽略它。
