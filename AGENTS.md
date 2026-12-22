# AGENTS.md

本仓库使用同一份规则生成 FlClash、OpenClash 和 Loon 配置。更新规则前，先读[规则维护说明](rulesets/README.md)和[仓库更新流程](README.md#更新和交接)。

## 默认发布流程

用户要求实际增删或修改分流规则、策略组、节点筛选或地区识别时，默认授权完成测试、直接推送到 `SrCheung/rules-and-configs` 的 `main` 并验证发布，无需再次询问是否推送。仅咨询、评审或要求先出方案时不发布。用户指定只改本地、暂缓发布、其他分支或 PR 时按当次要求执行。

先读[发布指南](PUBLISH.md)，核对远端和工作区。以最新 `origin/main` 为基础，在干净的 main 上执行 `git pull --ff-only origin main`。有未提交改动或分支分叉时保留现场，必要时另建干净工作区。不要用旧导出文件覆盖远端新规则。

## 修改规则

- 在 [rulesets/policy.json](rulesets/policy.json) 修改 `rules`（匹配顺序和出口）、`rule-providers`（远程规则集）或 `proxy-groups`（策略组）。FlClash 的节点过滤和地区识别在 [dynamic-country.source.js](configs/flclash/dynamic-country.source.js) 修改。
- 将应用专用规则放在可能抢先匹配的宽泛规则之前，保留末尾的 `MATCH`。检查策略组和规则集引用是否存在。新增远程规则集时，核对源文件格式、匹配类型和 Loon 对应来源。
- 核对各客户端的实际生成结果。OpenClash 会跳过进程和指定的 FlClash 专用规则，Loon 会省略进程匹配，且同类规则中本地规则优先于插件和订阅规则。
- 规则提交应修改源文件，由构建脚本生成客户端文件。保留已有 Raw 订阅地址及 Loon 规则列表文件名；必要时用旧地址检查兼容性。机场订阅地址、令牌和节点凭据留在客户端。

## 提交前验证

在仓库根目录用 Python 3.12 和 Node.js 执行以下命令。

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python build.py
python build.py --check
node --check configs/flclash/dynamic-country.js
git diff --check
```

针对本次修改检查三端生成结果里的规则顺序、预期出口和订阅链接。检查受阻时，说明未验证的部分及原因。

## 发布和核对

1. 本地检查通过后，仅暂存本次相关源文件、测试和文档。上游地址变动时同步更新首页 URL 表。检查 `git diff --cached` 和 `git diff --cached --check`，排除凭据、无关改动和本地预览产物。提交并执行 `git push origin main`，记录源提交 SHA。远端有新提交时，整合后重新验证，禁止强推。
2. 按源提交 SHA 跟踪 [GitHub Actions](https://github.com/SrCheung/rules-and-configs/actions/workflows/publish-routing.yml) 至结束。若没有触发，检查[触发路径](.github/workflows/publish-routing.yml)，需要生成时在 main 手动运行。失败时查看日志并修复重试。若被后续运行取代，确认新运行包含本次改动且成功。
3. 回读远端 main，核对源提交和生成结果。产物未变化时工作流可能跳过自动提交，需确认符合预期。逐一下载受影响客户端正在使用的[固定 Raw 地址](README.md#仓库文件地址)，包括有变化的 [Loon 订阅列表](configs/loon/subscriptions.md)。与已发布版本逐字节或按哈希比对，并检查规则增删、顺序与出口。仅 HTTP 200 不足以确认更新。
4. 原地址仍显示旧内容时，核对分支与路径，等待缓存刷新并用原链接重试。无法完成时明确报告阻塞点、已完成步骤和未验证项。回退时恢复相应源改动并按同一流程重新发布。
5. 交付时列出改动、源提交和工作流链接、各受影响客户端的 Raw 核验结果。区分 GitHub 发布、原链接可用和设备已应用这三个状态。只有实际检查设备后才能确认客户端已生效。
