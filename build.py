import argparse
import json
import re
import unicodedata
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


def openclash_lookup():
    """Read the literal tables from FlClash without executing subscription code."""
    source = (FLCLASH / "dynamic-country.source.js").read_text(encoding="utf-8")

    def table(key):
        raw = source.split("const " + key + " = ", 1)[1].split(";\n", 1)[0]
        raw = re.sub(r'(\s)([A-Z]{2,3}): ', r'\1"\2": ', raw)
        return json.loads(re.sub(r",\s*([}\]])", r"\1", raw))

    regions = table("REGIONS")
    aliases = table("REGION_ALIASES")
    names, flags = {}, {}
    for code, labels in regions.items():
        flags["".join(chr(0x1F1E6 + ord(c) - 65) for c in code)] = labels[0]
        for alias in labels + aliases.get(code, []):
            key = unicodedata.normalize("NFKC", alias).lower()
            if names.setdefault(key, labels[0]) != labels[0]:
                names[key] = None

    def alternatives(items):
        return "|".join(re.sub(r"([\\.*+?^$(){}|\[\]])", r"\\\1", item)
                        for item in sorted(items, key=len, reverse=True))

    han = [key for key in names if re.search(r"[\u3400-\u9fff]", key)]
    latin = [key for key in names if key not in han]
    titles = alternatives(table("NOTICE_TITLES") + ["发布页", "發布頁"])
    notice = (
        r"(?i)^[\s★☆|·•!！:：=_~📢📣🔔📅⏳💡📊🚀️🇦-🇿-]*(?:(?:【[^】]{1,32}】|\[[^\]]{1,32}\])\s*){0,2}"
        r"(?:(?:" + titles + r")(?:$|[\s\d:=：|,，。!！?/【(_-]|剩余|剩餘|https?://)|https?://|www\.|t\.me/"
        r"|(?:流量|剩余|剩餘|已用|用量|到期|重置|expire|reset)\s*[:：=]\s*\d"
        r"|\d{4}[-/.年]\d{1,2}[-/.月]\d{1,2}日?$|\d+([.,]\d+)*\s*[kmgt]i?b\s*(/|$)|[-=─━]{3,}$)"
    )
    return {
        "flags": flags, "names": names, "han": alternatives(han), "latin": alternatives(latin),
        "codes": {key: regions[code][0] for key, code in table("REGION_CODES").items()},
        "numbered": {code: labels[0] for code, labels in regions.items() if code != "AI"},
    }, notice


def router_settings():
    # OpenClash 0.48 writes these before it applies the remote module.
    # The module owns upstream DNS and routing. Do not copy airport policies.
    return {
        "runtime": (
            "proxies proxy-providers proxy-groups rule-providers rules "
            "port socks-port redir-port tproxy-port mixed-port bind-address allow-lan "
            "authentication skip-auth-prefix lan-allowed-ips lan-disallowed-ips "
            "external-controller external-controller-cors secret external-ui external-ui-name "
            "external-ui-url ipv6 interface-name routing-mark mode log-level global-ua "
            "tun sniffer profile dns hosts"
        ).split(),
        "dns-runtime": (
            "enable listen enhanced-mode fake-ip-range fake-ip-range6 ipv6 respect-rules"
        ).split(),
        "dns-base": {
            "use-hosts": True,
            "use-system-hosts": True,
            "default-nameserver": ["223.5.5.5", "119.29.29.29"],
            "nameserver": ["https://dns.alidns.com/dns-query", "https://doh.pub/dns-query"],
            "proxy-server-nameserver": ["223.5.5.5", "119.29.29.29"],
            "fake-ip-filter-mode": "blacklist",
            "fake-ip-filter": ["+.lan", "+.local", "+.home.arpa", "+.localhost",
                               "+.pool.ntp.org", "time.*.com", "rule-set:private_domain"],
        },
    }


def openclash_command():
    # OpenClash applies YAML before ruby_edit. Keep one expression so failures
    # leave the complete static provider-compatible groups in place.
    script = r"""
    Value["proxy-groups"].then { |groups|
      data = Value.delete("x-personal-routing");
      Value.keep_if { |key, val| data["runtime"].include?(key) };
      previous = Value["dns"] || {};
      dns = previous.select { |key, val| data["dns-runtime"].include?(key) }.merge(data["dns-base"]);
      filters = (previous["fake-ip-filter"] || []).to_a;
      if filters.include?("rule-set:oc-cn-domain") || filters.include?("RULE-SET,oc-cn-domain,real-ip") then
        dns["fake-ip-filter"] << "rule-set:oc-cn-domain";
      elsif filters.include?("geosite:cn") || filters.include?("GEOSITE,cn,real-ip") then
        dns["fake-ip-filter"] << "geosite:cn";
      end;
      Value["dns"] = dns;
      Value["hosts"] = (Value["hosts"] || {}).select { |host, target| target == "lan" };
      Value["profile"] = (Value["profile"] || {}).slice("store-selected", "store-fake-ip");
      Value.delete("sniffer") unless Value.dig("sniffer", "enable");
      next groups unless (Value["proxy-providers"] || {}).empty?;
      nodes = (Value["proxies"] || []).map { |p| p["name"] }.compact.uniq;
      auto = groups.find { |g| g["name"] == "全局自动测速" };
      notice = /#{auto["exclude-filter"]}/;
      nodes = nodes.reject { |n| n.strip.match?(notice) && !n.match?(/^(官网|官網|官方入口)\s+(专线|專線|线路|線路)/) };
      han = /#{data["han"]}/;
      latin = /(?<![a-z0-9])(?:#{data["latin"]})(?![a-z])/;
      bins = nodes.group_by { |n|
        hits = [];
        region_name = n.gsub(/🇨🇳(?=\s*(?:台湾|台灣|臺灣|Taiwan))/i, "🇹🇼");
        region_name.gsub(/[🇦-🇿]{2}/) { |flag| hits << data["flags"][flag] };
        hits.compact!;
        if hits.empty? then
          lower = n.downcase;
          lower.gsub(han) { |key| hits << data["names"][key] };
          lower.gsub(latin) { |key| hits << data["names"][key] };
        end;
        if hits.empty? then
          n.gsub(/(?<![a-zA-Z0-9])[a-zA-Z]{2,3}(?:[-_ ]?\d+)?(?![a-zA-Z0-9])/) { |word|
            code = word[/[a-zA-Z]+/].upcase;
            num = word[/\d+/];
            if (num || word == code) && !(code == "CN" && num == "2") then
              hits << (data["codes"][code] || (num && data["numbered"][code]));
            end;
          };
          hits.compact!;
        end;
        hits.uniq.size == 1 ? hits.first : nil
      };
      icons = groups.map { |g| [g["name"], g["icon"]] }.to_h;
      base = groups.reject { |g| data["fallback"].include?(g["name"]) };
      used = base.map { |g| g["name"] } + nodes;
      unique = lambda { |key|
        label = key;
        used.each { |item| break unless used.include?(label); label = label + "组" };
        used << label;
        label
      };
      speeds = [];
      play = [];
      explicit = lambda { |g, members| g.reject { |k,v| ["include-all","filter","exclude-filter"].include?(k) }.merge("proxies" => members) };
      (bins.keys.compact.sort + [nil]).each { |key|
        if bins.key?(key) then
          options = bins[key].dup;
          icon = icons[key.to_s + "自动测速"] || auto["icon"];
          if key then
            label = unique.call(key + "自动测速");
            speeds << explicit.call(auto, options.dup).merge("name" => label, "icon" => icon);
            options.unshift(label);
          end;
          play << {"name" => unique.call(key || "未识别地区"), "type" => "select", "icon" => icon, "proxies" => options};
        end;
      };
      labels = speeds.map { |g| g["name"] };
      base.map { |g|
        case g["name"]
        when "全局自动测速", "手动节点" then explicit.call(g, nodes.empty? ? ["REJECT"] : nodes.dup)
        when "默认代理" then g.merge("proxies" => ["全局自动测速"] + labels + ["手动节点"])
        when "Google Play" then g.merge("proxies" => (g["proxies"] - data["fallback"] - ["手动节点"]) + play.map { |p| p["name"] })
        else g.merge("proxies" => g["proxies"].flat_map { |p| data["fallback"].include?(p) ? labels : [p] }.uniq)
        end
      } + speeds + play
    }
    """
    code = " ".join(line.strip() for line in script.strip().splitlines())
    if "'" in code:
        raise ValueError("OpenClash 的单引号参数中不能包含单引号")
    return f"""ruby_edit "$CONFIG_FILE" '["proxy-groups"]' '{code}'"""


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
    lookup, notice = openclash_lookup()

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
    for group in groups:
        group["icon"] = policy["group-icons"][group["name"]]
        if group.get("include-all"):
            group["exclude-filter"] = notice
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

    header = """# OpenClash 远程覆写模块
# 在匹配配置文件中选用现有的机场配置，节点由该配置提供。
# 机场仅提供节点，统一接管 DNS 上游、策略组、规则集和分流规则。
[General]
RESTART=true
[Overwrite]
"""
    header += openclash_command() + "\n[YAML]\n"
    lookup.update(router_settings())
    lookup["fallback"] = list(regions)
    overlay = {"x-personal-routing!": lookup, "proxy-groups!": groups, "rule-providers!": providers, "rules!": rules}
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
