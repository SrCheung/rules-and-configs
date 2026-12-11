# 软件配置

| 客户端 | 应用文件 | 使用说明 |
| --- | --- | --- |
| FlClash | [dynamic-country.js](flclash/dynamic-country.js) | [扩展脚本的导入、绑定和更新](flclash/README.md) |
| OpenClash | [personal-routing.conf](openclash/personal-routing.conf) | [覆写模块的添加、匹配和验收](openclash/README.md) |
| Loon | [personal-routing.lcf](loon/personal-routing.lcf) | [远程配置、节点订阅与更新](loon/README.md) |

更新分流时先改[共用策略](../rulesets/policy.json)，然后按[仓库首页](../README.md)重建对应文件。部署时使用仓库里的应用文件，各客户端的订阅地址和节点继续在设备上管理。

接手新软件时，在这里新建该软件的目录和 README，写清适用版本、配置来源、更新步骤、验证方法和回退入口。
