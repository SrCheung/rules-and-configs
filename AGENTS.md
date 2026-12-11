# AGENTS.md

本仓库使用同一份规则生成 FlClash、OpenClash 和 Loon 配置。更新规则前，先读[规则维护说明](rulesets/README.md)和[仓库更新流程](README.md#更新和交接)。

## 修改规则

- 在 [rulesets/policy.json](rulesets/policy.json) 修改 `rules`（匹配顺序和出口）、`rule-providers`（远程规则集）或 `proxy-groups`（策略组）。FlClash 的节点过滤和地区识别在 [dynamic-country.source.js](configs/flclash/dynamic-country.source.js) 修改。
- 将应用专用规则放在可能抢先匹配的宽泛规则之前，保留末尾的 `MATCH`。检查策略组和规则集引用是否存在。新增远程规则集时，核对源文件格式、匹配类型和 Loon 对应来源。
- 核对各客户端的实际生成结果。OpenClash 会跳过进程和指定的 FlClash 专用规则，Loon 会省略进程匹配，且同类规则中本地规则优先于插件和订阅规则。
- 规则提交应修改源文件，由构建脚本生成客户端文件。保留已有 Raw 订阅地址及 Loon 规则列表文件名；必要时用旧地址检查兼容性。机场订阅地址、令牌和节点凭据留在客户端。

## 提交前验证

在仓库根目录用 Python 3.12 和 Node.js 执行以下命令。

```sh
python -m pip install -r requirements.txt
python build.py
python build.py --check
node --check configs/flclash/dynamic-country.js
git diff --check
```

针对本次修改检查三端生成结果里的规则顺序、预期出口和订阅链接。检查受阻时，说明未验证的部分及原因。

## 发布和核对

- 按用户指定的分支或 PR 方式提交规则源改动。进入 `main` 后，由 [GitHub Actions](https://github.com/SrCheung/rules-and-configs/actions/workflows/publish-routing.yml) 构建并发布三端生成文件。
- 确认这次提交对应的工作流成功，并从远端回读受影响的生成文件或 Raw 链接。交付时说明改了什么、验证结果以及当前发布状态。
