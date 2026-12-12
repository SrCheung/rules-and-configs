import argparse
import json
import re
from pathlib import Path

import yaml
from loon import DIRECTORY as LOON, check_feeds, download_feeds, render_loon


ROOT = Path(__file__).resolve().parent
POLICY_PATH = ROOT / "rulesets" / "policy.json"
FLCLASH = ROOT / "configs" / "flclash"
OPENCLASH = ROOT / "configs" / "openclash"
POLICY_MARKER = "/* GENERATED_POLICY */ null"
BUILTIN_TARGETS = {"DIRECT", "REJECT", "REJECT-DROP", "PASS", "COMPATIBLE", "GLOBAL"}
FLCLASH_ONLY_RULE_MATCHES = {
    "DOMAIN-KEYWORD,muse",
    "DOMAIN-KEYWORD,meta",
    "DOMAIN-KEYWORD,nvidia",
    "DOMAIN-KEYWORD,camel-hub",
    "DOMAIN-SUFFIX,autodesk.com",
    "DOMAIN-SUFFIX,autodesk.net",
    "DOMAIN-SUFFIX,autodesk.io",
    "DOMAIN-SUFFIX,autodesk.com.cn",
    "DOMAIN-SUFFIX,adsk.com.cn",
}
PROCESS_MATCH = re.compile(r"(?:^|\()PROCESS-(?:NAME|PATH)(?:-WILDCARD|-REGEX)?,")
REGION_PLACEHOLDERS = {"香港自动", "日本自动", "美国自动"}
OPENCLASH_REGIONS = {
    "香港": ("HK", "香港|Hong[ _-]*Kong|🇭🇰"),
    "台湾": ("TW", "台湾|臺灣|台灣|Taiwan|🇹🇼"),
    "日本": ("JP", "日本|Japan|🇯🇵"),
    "新加坡": ("SG", "新加坡|狮城|獅城|Singapore|🇸🇬"),
    "韩国": ("KR", "韩国|韓國|Korea|🇰🇷"),
    "马来西亚": ("MY", "马来西亚|馬來西亞|Malaysia|🇲🇾"),
    "美国": ("US", "美国|美國|United[ _-]*States|🇺🇸"),
    "英国": ("UK|GB", "英国|英國|United[ _-]*Kingdom|🇬🇧"),
    "德国": ("DE", "德国|德國|Germany|🇩🇪"),
    "荷兰": ("NL", "荷兰|荷蘭|Netherlands|🇳🇱"),
    "阿尔巴尼亚": ("AL", "阿尔巴尼亚|阿爾巴尼亞|Albania|🇦🇱"),
    "加拿大": ("CA", "加拿大|Canada|🇨🇦"),
    "澳大利亚": ("AU", "澳大利亚|澳洲|Australia|🇦🇺"),
}


def region_filters():
    return {
        name + "自动测速": f"(?i)(?:{alternatives}|(?:^|[^a-z])(?:{code})(?:[^a-z]|$))"
        for name, (code, alternatives) in OPENCLASH_REGIONS.items()
    }


def render_flclash(policy):
    source = (FLCLASH / "dynamic-country.source.js").read_text(encoding="utf-8")
    if source.count(POLICY_MARKER) != 1:
        raise ValueError("FlClash 源文件需要一个策略占位符")
    config = {key: value for key, value in policy.items() if key != "flclash-only-groups"}
    return source.replace(POLICY_MARKER, json.dumps(config, ensure_ascii=False, indent=2))


def split_rule(rule):
    matcher, _, target = rule.rpartition(",")
    while target in {"no-resolve", "src"}:
        matcher, _, target = matcher.rpartition(",")
    return matcher, target


def shared_policy(policy):
    excluded = set(policy.get("flclash-only-groups", []))
    groups = policy["proxy-groups"]
    missing = excluded - {group["name"] for group in groups}
    if missing:
        raise ValueError("未知的 FlClash 专用策略组：" + "、".join(sorted(missing)))
    return {
        **policy,
        "proxy-groups": [group for group in groups if group["name"] not in excluded],
        # Keep a gap for Loon so the names of surrounding subscription lists stay stable.
        "rules": [None if split_rule(rule)[1] in excluded else rule for rule in policy["rules"]],
    }


def render_openclash(policy):
    # Existing DNS nameserver policies reference these two rule-set names.
    dns_provider_names = {"lan-domain": "private_domain", "china-domain": "cn_domain"}
    provider_names = {
        name: dns_provider_names.get(name, "personal-" + name)
        for name in policy["rule-providers"]
    }
    auto_group = "全局自动测速"
    manual_group = "手动节点"
    auto = next(group for group in policy["proxy-groups"] if group["name"] == auto_group)
    regions = region_filters()

    groups = []
    for original in policy["proxy-groups"]:
        name = original["name"]
        group = original.copy()
        if name in {auto_group, manual_group}:
            group.pop("proxies", None)
            group["include-all"] = True
        elif "proxies" in group:
            options = [
                item for target in original["proxies"]
                for item in (regions if target in REGION_PLACEHOLDERS else [target])
            ]
            if name == "Google Play":
                options.extend([*regions, manual_group])
            group["proxies"] = list(dict.fromkeys(options))
        groups.append(group)
    for name, pattern in regions.items():
        group = {**auto, "name": name, "include-all": True, "filter": pattern}
        group.pop("proxies", None)
        groups.append(group)
    group_names = {group["name"] for group in groups}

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
        if rule is None:
            continue
        expression, target = split_rule(rule)
        if expression in FLCLASH_ONLY_RULE_MATCHES or PROCESS_MATCH.search(expression):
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
    parser = argparse.ArgumentParser(description="从共用策略生成 FlClash、OpenClash 和 Loon 应用文件")
    parser.add_argument("--check", action="store_true", help="校验已生成的文件")
    args = parser.parse_args()
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    shared = shared_policy(policy)
    loon_config, loon_feeds, loon_rules = render_loon(shared, region_filters())
    rendered = {
        FLCLASH / "dynamic-country.js": render_flclash(policy),
        OPENCLASH / "personal-routing.conf": render_openclash(shared),
        LOON / "personal-routing.lcf": loon_config,
        **loon_rules,
    }
    if args.check:
        stale = [
            path.relative_to(ROOT).as_posix()
            for path, content in rendered.items()
            if not path.is_file() or path.read_bytes() != content.encode("utf-8")
        ]
        if stale:
            raise SystemExit("请运行 python build.py 重新生成 " + "、".join(stale))
        check_feeds(loon_feeds)
        print("FlClash、OpenClash 和 Loon 应用文件均与共用策略一致")
        return

    rendered.update(download_feeds(loon_feeds))
    for path, content in rendered.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        print(path.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()
