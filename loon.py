from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from hashlib import sha256
from ipaddress import ip_network
from pathlib import Path
import re
import subprocess
from urllib.parse import urlencode, urlsplit


DIRECTORY = Path(__file__).resolve().parent / "configs" / "loon"
RAW = "https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/configs/loon/"
META = "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/"
MATRIX = "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/"
REGION_PLACEHOLDERS = {"香港自动", "日本自动", "美国自动"}
PROCESS_RULE = re.compile(r"(?:^|\()PROCESS-(?:NAME|PATH)(?:-WILDCARD|-REGEX)?,")
ALNUM_REGEX = re.compile(r"\^\[a-zA-Z0-9\]\{(\d+)\}((?:\[a-zA-Z0-9\]\?)*)\\\.\(([^()]+)\)\$")
RULE_TYPES = {
    "DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "DOMAIN-WILDCARD",
    "IP-CIDR", "IP-CIDR6", "GEOIP", "IP-ASN",
    "NETWORK", "SRC-PORT", "DST-PORT", "PROTOCOL", "DEST-PORT",
    "AND", "OR", "NOT", "USER-AGENT", "URL-REGEX",
}
RULE_TRANSLATIONS = {"NETWORK": "PROTOCOL", "DST-PORT": "DEST-PORT"}
RULE_KEY = re.compile(r"(^|\()([A-Z][A-Z0-9-]*),")
# Only the complete Loon profile may reference this device-local node.
HOME_ROUTE = "IP-CIDR,192.168.100.0/24,Tailscale,no-resolve"
NON_NODES = r"(?:[剩余餘]+流量|流量[剩余餘]+|套餐到期|到期时间|重置时间|机场公告|备用网址|官网[：:]|联系客服|客服交流群|remaining (?:traffic|data)|subscription expires)"
# Loon 的筛选器不指定订阅名，覆盖设备当前可用的全部来源。
REGION_ALIASES = {
    "香港自动测速": "九龙|九龍|Kowloon",
    "台湾自动测速": "台北|臺北|高雄|Taipei|Kaohsiung",
    "日本自动测速": "东京|東京|大阪|福冈|福岡|Tokyo|Osaka|Fukuoka",
    "韩国自动测速": "首尔|首爾|Seoul",
    "马来西亚自动测速": "吉隆坡|Kuala[ _-]*Lumpur",
    "美国自动测速": "洛杉矶|洛杉磯|西雅图|西雅圖|纽约|紐約|硅谷|矽谷|Los[ _-]*Angeles|Seattle|New[ _-]*York|(?:^|[^a-z])USA(?:[^a-z]|$)",
    "英国自动测速": "伦敦|倫敦|London",
    "德国自动测速": "法兰克福|法蘭克福|Frankfurt",
    "荷兰自动测速": "阿姆斯特丹|Amsterdam",
    "阿尔巴尼亚自动测速": "地拉那|Tirana",
    "加拿大自动测速": "多伦多|多倫多|温哥华|溫哥華|Toronto|Vancouver",
    "澳大利亚自动测速": "悉尼|雪梨|墨尔本|墨爾本|Sydney|Melbourne",
}
INLINE_FEED_NAMES = {
    "DIRECT": "direct",
    "REJECT": "shared-reject",
    "默认代理": "default-proxy",
    "手动节点": "manual",
    "Muse": "muse",
    "Google": "google",
    "Google Play": "google-play",
    "Disney+": "disney-plus",
}
SUBSCRIPTION_LABELS = {
    "inline-muse": "Muse（Meta AI）",
    "lan-domain": "局域网域名",
    "lan-ip-no-resolve": "局域网 IP",
    "china-domain": "国内域名",
    "china-ip": "国内 IP",
    "overseas": "海外域名",
    "download": "下载",
    "inline-direct": "App Store、Windows Update",
    "inline-direct-2": "Autodesk 中国域名",
    "inline-direct-3": "NVIDIA",
    "inline-direct-4": "UU 远程、Parsec STUN",
    "inline-default-proxy-2": "Parsec 登录",
    "inline-google-play": "Google Play 下载补充",
    "inline-disney-plus": "Disney+ 补充",
}


@dataclass(frozen=True)
class Feed:
    name: str
    source: str
    behavior: str
    no_resolve: bool

    @property
    def path(self):
        return DIRECTORY / "rules" / f"{self.name}.list"

    @property
    def header(self):
        return f"# Source: {self.source}\n# Converted from MetaCubeX/meta-rules-dat. See LICENSE in this directory.\n"


def validate_target(target, targets):
    if target not in targets:
        raise ValueError(f"未知的 Loon 分流目标：{target}")


def translate_local(rule):
    if PROCESS_RULE.search(rule):
        return []
    if rule.startswith("MATCH,"):
        return ["FINAL," + rule.split(",", 1)[1]]
    if rule.startswith("DOMAIN-REGEX,"):
        expression, target = rule[len("DOMAIN-REGEX,"):].rsplit(",", 1)
        match = ALNUM_REGEX.fullmatch(expression)
        if not match:
            raise ValueError(f"Loon 无法转换该 DOMAIN-REGEX：{rule}")
        domains = [domain.replace(r"\.", ".") for domain in match[3].split("|")]
        first, optional = int(match[1]), match[2].count("?")
        return [
            "DOMAIN-WILDCARD," + "[a-zA-Z0-9]" * length + f".{domain},{target}"
            for domain in domains for length in range(first, first + optional + 1)
        ]

    def translate_key(match):
        marker, kind = match.groups()
        if kind not in RULE_TYPES:
            raise ValueError(f"Loon 无法转换规则类型 {kind}：{rule}")
        return f"{marker}{RULE_TRANSLATIONS.get(kind, kind)},"

    return [RULE_KEY.sub(translate_key, rule)]


def subscription_for(name, provider, options):
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
        raise ValueError(f"Loon 规则集名称不可用：{name}")
    url = provider["url"]
    if options and (options != ["no-resolve"] or provider["behavior"] != "ipcidr"):
        raise ValueError(f"Loon 规则集选项不可用：{name} {options}")
    if provider["format"] == "mrs" and url.startswith(META) and urlsplit(url).path.endswith(".mrs"):
        tag = name + "-no-resolve" if options else name
        feed = Feed(tag, url[:-4] + ".list", provider["behavior"], bool(options))
        return RAW + f"rules/{tag}.list", feed
    if provider["format"] == "yaml" and url.startswith(MATRIX + "Clash/") and url.endswith(".yaml"):
        return MATRIX + "Loon/" + url[len(MATRIX + "Clash/"):-5] + ".list", None
    raise ValueError(f"Loon 规则集需要 MetaCubeX 文本清单或 blackmatrix7 Loon 清单：{url}")


def render_loon(policy, regions):
    groups = {group["name"]: group for group in policy["proxy-groups"]}
    targets = set(groups) | {"DIRECT", "REJECT"}
    local, subscriptions, feeds = [], [], {}
    for rule in policy["rules"]:
        if rule is None:
            local.append(None)
            continue
        if rule.startswith("RULE-SET,"):
            _, name, target, *options = rule.split(",")
            validate_target(target, targets)
            url, feed = subscription_for(name, policy["rule-providers"][name], options)
            subscriptions.append(f"{url},policy={target},tag={name}-{len(subscriptions) + 1},enabled=true")
            if feed:
                feeds[feed.name] = feed
        else:
            for item in translate_local(rule):
                fields = item.split(",")
                target = fields[-2] if fields[-1] == "no-resolve" else fields[-1]
                validate_target(target, targets)
                local.append(item)
    if not local or not local[-1] or not local[-1].startswith("FINAL,"):
        raise ValueError("Loon 需要以 FINAL 作为最后一条本地规则")

    filters = [f'有效节点 = NameRegex,FilterKey="(?i)^(?!Tailscale$)(?!.*{NON_NODES}).+"']
    group_lines = []

    def add_group(name, kind, options):
        icon = policy["group-icons"][name]
        group_lines.append(f"{name} = " + ",".join([kind, *options, f"img-url={icon}"]))

    for group in groups.values():
        name = group["name"]
        options = [
            option for target in group.get("proxies", [])
            for option in (regions if target in REGION_PLACEHOLDERS else [target])
        ]
        if name == "手动节点":
            options = ["有效节点"]
        elif name == "全局自动测速":
            options = ["有效节点", *options]
        elif name == "Google Play":
            options.extend([*regions, "手动节点"])
        options = list(dict.fromkeys(options))
        if not options:
            raise ValueError(f"Loon 策略组缺少可用选项：{name}")
        add_group(name, group["type"], options + speed_options(group))
    for index, (name, pattern) in enumerate(regions.items(), start=1):
        filter_name = f"地区节点{index}"
        match = pattern.removeprefix("(?i)")
        if name in REGION_ALIASES:
            match = f"(?:{match}|{REGION_ALIASES[name]})"
        filters.append(f'{filter_name} = NameRegex,FilterKey="(?i)^(?!.*{NON_NODES}).*{match}"')
        add_group(name, "url-test", [filter_name, *speed_options(groups["全局自动测速"])])

    sections = [
        "# 由 policy.json 生成。建议使用 Loon 3.5.3（1008）或以上版本。",
        "[General]\ndns-server = system",
        "# 请在 Loon 的节点订阅中添加机场，名称自定。筛选范围包含本地和订阅节点。",
        "[Remote Filter]\n" + "\n".join(filters),
        "[Proxy Group]\n" + "\n".join(group_lines),
        f"[Rule]\n{HOME_ROUTE}\n" + "\n".join(rule for rule in local if rule is not None),
        "[Remote Rule]\n" + "\n".join(subscriptions),
    ]
    return "\n\n".join(sections) + "\n", list(feeds.values()), rule_subscriptions(local, subscriptions)


def rule_subscriptions(local_rules, subscriptions):
    batches = []
    start_batch = True
    for rule in local_rules:
        if rule is None:
            start_batch = True
            continue
        if rule.startswith("FINAL,"):
            continue
        matcher, _, target = rule.rpartition(",")
        if target == "no-resolve":
            matcher, _, target = matcher.rpartition(",")
            matcher += ",no-resolve"
        if start_batch or batches[-1][0] != target:
            batches.append((target, []))
            start_batch = False
        batches[-1][1].append(matcher)

    artifacts = {
        DIRECTORY / "rules" / "inline-reject.list": (
            "# 此订阅已停用；保留旧地址供客户端刷新缓存。\n"
            "DOMAIN,retired-inline-reject.invalid\n"
        ),
    }
    lines = []
    occurrences = Counter()
    for target, entries in batches:
        suffix = INLINE_FEED_NAMES.get(target)
        if suffix is None:
            suffix = sha256(target.encode("utf-8")).hexdigest()[:16]
        occurrences[target] += 1
        occurrence = occurrences[target]
        name = "inline-" + suffix + (f"-{occurrence}" if occurrence > 1 else "")
        artifacts[DIRECTORY / "rules" / f"{name}.list"] = (
            "# 从 rulesets/policy.json 生成；订阅时选择对应的本地策略。\n"
            + "\n".join(entries) + "\n"
        )
        lines.append(f"{RAW}rules/{name}.list,policy={target},tag={name},enabled=true")

    all_subscriptions = [*lines, *subscriptions]
    artifacts[DIRECTORY / "rule-subscriptions.conf"] = (
        "# 将以下订阅行添加到现有 Loon 配置的 [Remote Rule] 段。\n"
        "# 按当前配置的策略组名称调整 policy。保留文件中的顺序。\n"
        "[Remote Rule]\n" + "\n".join(all_subscriptions) + "\n"
    )
    artifacts[DIRECTORY / "subscriptions.md"] = subscription_catalog(all_subscriptions)
    return artifacts


def subscription_catalog(subscriptions):
    rows = [
        "# Loon 规则订阅",
        "",
        "继续使用当前 Loon 配置和原来的节点订阅。首次添加时，按表中顺序逐条操作。",
        "",
        "1. 在 iPhone 上点对应行的「在 Loon 打开」。也可以复制「Raw」链接，在 Loon 的「配置 → 订阅规则」里添加。",
        "2. 保存前选择表中的策略。如果当前配置使用其他组名，选用途相同的已有策略组。",
        "3. Google Play 和 Disney+ 各有两条链接，同一服务的两条都选同一个组。已经添加过的链接可以跳过。",
        "4. 以后更新已有规则时，刷新 Loon 的订阅规则即可。规则清单新增链接时，在这里补加对应条目。",
        "",
        "旧版订阅若已添加 `inline-reject`，请停用或刷新该条目。",
        "Gemini、YouTube 可以各自选地区组。Google Play 可用独立组选全局自动测速或所需地区。",
        "若已有本地规则匹配相同流量，Loon 会优先执行本地规则。 [Loon 规则顺序](https://nsloon.app/docs/Rule/)",
        "",
        "| 顺序 | 规则 | 在 Loon 选择的策略 | 订阅链接 |",
        "| --- | --- | --- | --- |",
    ]
    for index, subscription in enumerate(subscriptions, start=1):
        url, config = subscription.split(",policy=", 1)
        target = config.split(",tag=", 1)[0].replace("|", "\\|")
        name = Path(urlsplit(url).path).stem.lower()
        label = SUBSCRIPTION_LABELS.get(name, f"{target} 补充" if name.startswith("inline-") else target)
        import_url = "https://www.nsloon.com/openloon/import?" + urlencode({"rules": url})
        rows.append(f"| {index} | {label} | `{target}` | [在 Loon 打开]({import_url}) · [Raw]({url}) |")
    return "\n".join(rows) + "\n"


def speed_options(group):
    if group["type"] != "url-test":
        return []
    return [f"{key}={group[key]}" for key in ("url", "interval", "tolerance") if key in group]


def convert_feed(feed, text):
    result = []
    for line in text.splitlines():
        value = line.strip()
        if not value or value.startswith("#"):
            continue
        if feed.behavior == "domain":
            suffix = value.startswith("+.")
            hostname = value.removeprefix("+.")
            if not hostname or re.search(r"[,\s/]", hostname):
                raise ValueError(f"Loon 规则集 {feed.name} 有无效域名：{value!r}")
            kind = "DOMAIN-SUFFIX" if suffix else "DOMAIN"
            if any(character in hostname for character in "*?["):
                if suffix:
                    raise ValueError(f"Loon 规则集 {feed.name} 含通配符后缀：{value!r}")
                kind = "DOMAIN-WILDCARD"
            result.append(f"{kind},{hostname}")
        elif feed.behavior == "ipcidr":
            network = ip_network(value)
            kind = "IP-CIDR" if network.version == 4 else "IP-CIDR6"
            option = ",no-resolve" if feed.no_resolve else ""
            result.append(f"{kind},{network}{option}")
        else:
            raise ValueError(f"Loon 规则集 {feed.name} 类型不可用：{feed.behavior}")
    if not result:
        raise ValueError(f"Loon 规则集 {feed.name} 是空文件")
    return feed.header + "\n".join(result) + "\n"


def download_feed(feed):
    command = [
        "curl", "--fail", "--silent", "--show-error", "--location",
        "--connect-timeout", "10", "--max-time", "25", "--retry", "2", "--retry-all-errors",
        feed.source,
    ]
    result = subprocess.run(command, capture_output=True, timeout=85)
    if result.returncode:
        error = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"Loon 规则源下载失败：{feed.source}\n{error}")
    return feed.path, convert_feed(feed, result.stdout.decode("utf-8-sig"))


def download_feeds(feeds):
    with ThreadPoolExecutor(max_workers=4) as pool:
        return dict(pool.map(download_feed, feeds))


def check_feeds(feeds):
    for feed in feeds:
        content = feed.path.read_text(encoding="utf-8")
        if not content.startswith(feed.header) or not content[len(feed.header):].strip():
            raise ValueError(f"Loon 规则集缺少对应的生成内容：{feed.path.name}")
