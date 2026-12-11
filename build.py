import argparse
import json
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parent
POLICY_PATH = ROOT / "rulesets" / "policy.json"
FLCLASH = ROOT / "configs" / "flclash"
OPENCLASH = ROOT / "configs" / "openclash"
POLICY_MARKER = "/* GENERATED_POLICY */ null"
BUILTIN_TARGETS = {"DIRECT", "REJECT", "REJECT-DROP", "PASS", "COMPATIBLE", "GLOBAL"}
FLCLASH_ONLY_RULE_MATCHES = {
    "AND,((PROCESS-NAME,cloudflared.exe),(NETWORK,TCP),(DST-PORT,7844))",
    "DOMAIN-KEYWORD,muse",
    "DOMAIN-KEYWORD,meta",
    "DOMAIN-KEYWORD,nvidia",
    "DOMAIN-KEYWORD,camel-hub",
    "DOMAIN-SUFFIX,photo-api.adobe.io",
    "DOMAIN-SUFFIX,ic.adobe.io",
    "DOMAIN-SUFFIX,cc-api-data.adobe.io",
    "DOMAIN-SUFFIX,prod.adobegenuine.com",
    "DOMAIN-REGEX,^[a-zA-Z0-9]{10}[a-zA-Z0-9]?[a-zA-Z0-9]?\\.(adobe\\.io|adobestats\\.io|prod\\.cloud\\.adobe\\.io)$",
    "DOMAIN-KEYWORD,adobe.com",
    "DOMAIN-KEYWORD,adobestats.io",
    "DOMAIN,api.mcneel.com",
    "DOMAIN-SUFFIX,autodesk.com",
    "DOMAIN-SUFFIX,autodesk.net",
    "DOMAIN-SUFFIX,autodesk.io",
    "DOMAIN-SUFFIX,autodesk.com.cn",
    "DOMAIN-SUFFIX,adsk.com.cn",
}


def render_flclash(policy):
    source = (FLCLASH / "dynamic-country.source.js").read_text(encoding="utf-8")
    if source.count(POLICY_MARKER) != 1:
        raise ValueError("FlClash 源文件需要一个策略占位符")
    override = json.loads((FLCLASH / "policy-overrides.json").read_text(encoding="utf-8"))
    replacements = override["rule-replacements"]
    groups_before = override["groups-before"]
    omit_groups = set(override.get("omit-groups", []))
    groups = policy["proxy-groups"]
    if replacements.keys() - set(policy["rules"]):
        raise ValueError("FlClash 规则覆写找不到对应的共用规则")
    if (groups_before.keys() | omit_groups) - {group["name"] for group in groups}:
        raise ValueError("FlClash 策略组覆写找不到对应的共用策略组")
    flclash_policy = {
        **policy,
        "rules": [item for rule in policy["rules"] for item in replacements.get(rule, [rule])],
        "proxy-groups": [
            item for group in groups for item in [*groups_before.get(group["name"], []), group]
            if item["name"] not in omit_groups
        ],
    }
    return source.replace(POLICY_MARKER, json.dumps(flclash_policy, ensure_ascii=False, indent=2))


def render_openclash(policy):
    group_names = {group["name"] for group in policy["proxy-groups"]}
    # Existing DNS nameserver policies reference these two rule-set names.
    dns_provider_names = {"lan-domain": "private_domain", "china-domain": "cn_domain"}
    provider_names = {
        name: dns_provider_names.get(name, "personal-" + name)
        for name in policy["rule-providers"]
    }
    default_group = "默认代理"
    basic_exits = ["全局自动测速", "手动节点"]

    groups = []
    for original in policy["proxy-groups"]:
        name = original["name"]
        group = original.copy()
        if name in {"全局自动测速", "手动节点"}:
            group.pop("proxies", None)
            group["include-all"] = True
        elif name == "默认代理":
            group["proxies"] = basic_exits.copy()
        elif name != "下载":
            group["proxies"] = [default_group, *basic_exits]
        groups.append(group)

    providers = {}
    for name, original in policy["rule-providers"].items():
        path = "./rule_provider/personal-" + Path(original["path"]).name
        providers[provider_names[name]] = {**original, "path": path}
    # OpenClash mainland bypass adds a Fake-IP filter that uses this rule-set name.
    providers["oc-cn-domain"] = {
        **providers["cn_domain"],
        "path": "./rule_provider/oc-cn-domain.mrs",
        "interval": 43200,
    }

    def validate_target(target):
        if target not in BUILTIN_TARGETS and target not in group_names:
            raise ValueError(f"未知的分流目标：{target}")

    rules = []
    for rule in policy["rules"]:
        expression, _, target = rule.rpartition(",")
        if expression in FLCLASH_ONLY_RULE_MATCHES:
            continue
        if rule.startswith("RULE-SET,"):
            kind, provider, target, *options = rule.split(",")
            validate_target(target)
            rules.append(",".join([kind, provider_names[provider], target, *options]))
        else:
            validate_target(target)
            rules.append(rule)

    header = """# OpenClash 本地覆写模块
# 在匹配配置文件中选用现有的机场配置，节点由该配置提供。
# 本模块以自用策略组、规则集和分流规则完整替换配置中的对应字段。
[YAML]
"""
    overlay = {"proxy-groups!": groups, "rule-providers!": providers, "rules!": rules}
    return header + yaml.safe_dump(overlay, allow_unicode=True, sort_keys=False, width=200)


def main():
    parser = argparse.ArgumentParser(description="从共用策略生成 FlClash 和 OpenClash 应用文件")
    parser.add_argument("--check", action="store_true", help="校验已生成的文件")
    args = parser.parse_args()
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    rendered = {
        FLCLASH / "dynamic-country.js": render_flclash(policy),
        OPENCLASH / "personal-routing.conf": render_openclash(policy),
    }
    if args.check:
        stale = [
            path.relative_to(ROOT).as_posix()
            for path, content in rendered.items()
            if not path.is_file() or path.read_bytes() != content.encode("utf-8")
        ]
        if stale:
            raise SystemExit("请运行 python build.py 重新生成 " + "、".join(stale))
        print("FlClash 和 OpenClash 应用文件均与共用策略一致")
        return

    for path, content in rendered.items():
        path.write_text(content, encoding="utf-8", newline="\n")
        print(path.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()
