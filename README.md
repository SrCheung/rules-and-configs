# 规则集与软件配置

这个私有仓库管理个人分流策略、FlClash 扩展脚本和 OpenClash 覆写模块。每家机场继续在客户端里单独维护订阅。

| 位置 | 用途 |
| --- | --- |
| [规则集与路由策略](rulesets/README.md) | 两个客户端共用的规则源、规则顺序和策略组选项 |
| [软件配置](configs/README.md) | 各客户端的交付文件和应用说明 |
| [FlClash](configs/flclash/README.md) | 电脑端扩展脚本、节点过滤、国家自动测速 |
| [OpenClash](configs/openclash/README.md) | 路由器端覆写模块 |

## 更新和交接

1. 修改共用分流时编辑 [policy.json](rulesets/policy.json)。调整 FlClash 节点筛选或国家识别时编辑 [脚本源文件](configs/flclash/dynamic-country.source.js)。
2. 在仓库根目录用 Python 安装构建依赖，生成两个客户端的应用文件并回读验证。

   ~~~sh
   python -m pip install -r requirements.txt
   python build.py
   python build.py --check
   node --check configs/flclash/dynamic-country.js
   ~~~

3. 检查 Git 差异，提交策略源、对应的生成文件和有变动的使用说明。提交信息记清改动原因和验证结果。
4. 按对应客户端的 README 应用，验证规则命中和可用节点。回退时还原对应 Git 提交中的生成文件并重新应用。

机场订阅链接、节点凭据和本机参数保存在各设备的客户端中。需要保存本机配置副本时，可以用 `*.local.*` 文件名使 Git 忽略它。
