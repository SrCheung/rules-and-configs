# 推送规则到 GitHub，让客户端沿用原链接更新

**日常只改规则源，提交到 main。** GitHub Actions 会把新版写回原文件。客户端首次保存远程地址后，后续点同步或等定时刷新即可。GitHub 发布完成和设备应用成功需要分别检查。

## 首次设置客户端

在[首页地址表](README.md#仓库文件地址)复制对应的 Raw URL。地址中保留 `main` 和原文件路径。含 `/blob/` 的链接打开的是网页，写死提交号的链接会停留在指定版本。

| 客户端 | 固定 Raw URL | 如何应用新版 |
| --- | --- | --- |
| [FlClash](configs/flclash/README.md) | <https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/configs/flclash/dynamic-country.js> | 在「脚本 → 通过 URL 导入」添加一次。每家机场在「扩展 → 扩展脚本」绑定同一条远程脚本。点脚本旁的同步，或开启「资源 → 自动更新」。用规则模式检查预览。 |
| [OpenClash](configs/openclash/README.md) | <https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/configs/openclash/personal-routing.conf> | 在「覆写模块」添加远程订阅，启用并应用。可设更新周期，也可手动更新模块后检查运行配置。 |
| [Loon 完整配置](configs/loon/README.md) | <https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/configs/loon/personal-routing.lcf> | 在远程配置中导入，机场地址只在设备填写。先备份，避免全覆盖，按[家庭子网与更新](configs/loon/README.md#家庭子网与更新)核对本地节点、机场与规则。 |
| Loon 已有配置 | [逐条复制订阅地址](configs/loon/subscriptions.md) | 在「订阅规则」刷新已添加的列表。新增列表、调整顺序或更改策略绑定时，按订阅页手动核对。 |

仅粘贴过脚本全文的设备，需要先导入远程脚本并重新绑定。更新机场订阅只刷新节点来源。上游规则集按各自的 `interval` 下载，调整策略顺序或出口后仍需刷新脚本、模块或配置。

仓库当前公开，机场链接、节点密码和令牌只保存在设备上。若以后转为私有，匿名 Raw 访问会失效，需另行配置支持鉴权的下载方式。

## 方法一　在 GitHub 网页修改

1. 在 `main` 打开[共用策略](rulesets/policy.json)，点铅笔编辑。分流顺序改 `rules`，规则集来源改 `rule-providers`，策略组选项改 `proxy-groups`。保留末尾的 `MATCH`。仅调整节点过滤或地区识别时，改 [FlClash 脚本源文件](configs/flclash/dynamic-country.source.js)。
2. 检查差异，填写提交说明，点 **Commit changes** 提交到 `main`，或通过 PR 合并到 `main`。变更上游地址时同步维护[首页 URL 表](README.md#规则集-url)。
3. 按下方步骤核对发布。请保留原文件名和路径，直接编辑生成文件会在下次构建时被覆盖。

## 方法二　在本地用 Git 推送

首次在新目录执行以下命令。已有克隆时进入仓库根目录，先用 `git status` 确认没有待保留的本地改动。使用有写权限的 GitHub 账号、Python 3.12 和 Node.js。

```powershell
git clone https://github.com/SrCheung/rules-and-configs.git
cd rules-and-configs
```

每次修改前先拉取最新版本，包括自动发布产生的提交。

```powershell
git switch main
git pull --ff-only origin main
python -m pip install -r requirements.txt
```

编辑并保存源文件后执行以下检查。任一步报错先修复。检查生成结果中的规则顺序、出口和节点分组，注意[三端适用范围](rulesets/README.md)。

```powershell
python -m unittest discover -s tests
python build.py
python build.py --check
node --check configs/flclash/dynamic-country.js
git diff --check
git status --short
```

下例只提交共用策略。改节点筛选时，将第一行路径换成 `configs/flclash/dynamic-country.source.js`。有其他源文件或文档改动时，按需逐项添加。确认暂存差异中没有生成文件或私密信息再提交。

```powershell
git add -- rulesets/policy.json
git diff --cached
git commit -m "更新共用分流策略"
git push origin main
```

本地预览会改写生成文件。推送后用 `git diff -- configs` 复核。确认只有本次可重新生成的预览差异时，可用 `git restore -- 文件路径` 逐个还原这些文件。等自动发布结束，工作区干净后再运行 `git pull --ff-only origin main`。若推送被拒绝，先保留本地修改并核对远端新增提交，解决冲突后重新验证，避免强制推送。

## 确认发布与排错

1. 打开 [Actions 发布记录](https://github.com/SrCheung/rules-and-configs/actions/workflows/publish-routing.yml)，按源提交号检查运行结果。[工作流](.github/workflows/publish-routing.yml)在指定源文件进入 main 后执行，每天也会定时运行。只改 README 不触发发布。必要时选 **Run workflow** 并指定 main。
2. 工作流成功后看 [main 提交记录](https://github.com/SrCheung/rules-and-configs/commits/main/)。生成文件有变化时会出现自动提交，内容相同则跳过提交。若运行失败，打开失败步骤修复源文件并重新提交。
3. 直接打开上表中设备保存的原始链接，搜索这次修改的域名或策略名。若 main 中的文件已更新而 Raw 仍旧，稍后用同一地址重试。遇到 404 先核对公开状态、分支、路径和大小写。
4. 在设备上刷新对应资源，检查预览或连接日志中的命中规则和实际出口。若 Raw 已更新而设备仍旧，检查当前启用的配置、脚本绑定和本地优先规则。FlClash 专用规则只在 FlClash 核验。

## 回退

在[策略历史](https://github.com/SrCheung/rules-and-configs/commits/main/rulesets/policy.json)找到正常版本。仅撤销一条规则时，在当前源文件中还原对应内容，保留其他人的后续修改。若要撤销整个普通源提交，在已同步且干净的 main 上执行 `git revert 源提交号`，重新检查后推送。等待工作流发布，再按原地址刷新设备。只回退机器人生成的文件会在下次构建时被覆盖。
