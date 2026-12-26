from ipaddress import ip_address, ip_network
import json
import re
import subprocess
import unittest

import yaml

from build import POLICY_PATH, region_filters, render_flclash, render_openclash, shared_policy
from loon import DIRECTORY, render_loon


class LoonNodeTest(unittest.TestCase):
    def test_home_route_only_in_loon_full_config(self):
        policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
        shared = shared_policy(policy)
        config, _, artifacts = render_loon(shared, region_filters())
        local, remote = config.split("[Rule]\n")[1].split("[Remote Rule]\n")
        expected = "IP-CIDR,192.168.100.0/24,Tailscale,no-resolve"
        self.assertEqual(local.splitlines()[0], expected)
        self.assertEqual([r for r in config.splitlines() if ",Tailscale" in r], [expected])
        self.assertEqual(local.strip().splitlines()[-1], "FINAL,默认代理")
        self.assertNotIn("[Proxy]", config)
        self.assertNotIn("[Remote Proxy]", config)
        self.assertNotIn("Tailscale", render_flclash(policy))
        self.assertNotIn("Tailscale", render_openclash(shared))
        for content in artifacts.values():
            self.assertNotIn("Tailscale", content)

        lan = "lan-ip-no-resolve.list"
        self.assertRegex(remote, rf"/rules/{re.escape(lan)},policy=DIRECT,.*enabled=true")
        entries = (DIRECTORY / "rules" / lan).read_text(encoding="utf-8").splitlines()
        self.assertIn("IP-CIDR,192.168.0.0/16,no-resolve", entries)
        routes = []
        for rule in local.splitlines():
            if rule.startswith("IP-CIDR,"):
                _, network, target, *_ = rule.split(",")
                routes.append((ip_network(network), target))
        routes += [(ip_network(r.split(",")[1]), "DIRECT") for r in entries if r.startswith("IP-CIDR,")]
        for addr in ("192.168.100.1", "192.168.100.203", "192.168.0.1", "192.168.99.255", "192.168.101.0"):
            target = next(t for net, t in routes if ip_address(addr) in net)
            self.assertEqual(target, "Tailscale" if addr.startswith("192.168.100.") else "DIRECT", addr)

    def test_unscoped_filters(self):
        policy = shared_policy(json.loads(POLICY_PATH.read_text(encoding="utf-8")))
        regions = region_filters()
        config, _, _ = render_loon(policy, regions)
        self.assertNotIn("[Remote Proxy]", config)
        filters = dict(re.findall(r'^(.+?) = NameRegex,FilterKey="(.+)"$', config, re.M))
        self.assertEqual(len(filters), 1 + len(regions))
        valid = re.compile(filters["有效节点"])
        for label in ("甲 HK01", "乙 Tokyo 02", "未知线路"):
            self.assertRegex(label, valid)
        for label in ("Tailscale", "剩余流量 10GB", "香港 到期时间", "JP 套餐到期", "官网：HK"):
            for pattern in filters.values():
                self.assertNotRegex(label, pattern)
        for label, region in [("甲 HK01", "香港"), ("乙 🇭🇰 02", "香港"),
                              ("乙 Tokyo 02", "日本"), ("甲 大阪", "日本"),
                              ("USA-1", "美国"), ("台北 03", "台湾"),
                              ("新加坡 SG01", "新加坡"), ("Business", None)]:
            matches = [name for i, name in enumerate(regions, 1)
                       if re.search(filters[f"地区节点{i}"], label)]
            self.assertEqual(matches, [region + "自动测速"] if region else [], label)


class SoftwareDisconnectTest(unittest.TestCase):
    def test_only_flclash_gets_the_switch_and_loon_keeps_legacy_urls(self):
        policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
        for switch in ("Rhino 断联", "Adobe 断联"):
            with self.subTest(switch=switch):
                self.check_switch(policy, switch)

    def check_switch(self, policy, switch):
        self.assertIn(switch, policy["flclash-only-groups"])
        group = next((group for group in policy["proxy-groups"] if group["name"] == switch), None)
        self.assertIsNotNone(group, "FlClash disconnect selector is missing")
        self.assertEqual(group["type"], "select")
        self.assertEqual(group["proxies"], ["REJECT", "PASS"])

        matchers = [rule.rsplit(",", 1)[0] for rule in policy["rules"] if rule.endswith("," + switch)]
        if switch == "Rhino 断联":
            self.assertEqual(matchers, ["DOMAIN,api.mcneel.com"])
        else:
            self.assertEqual(len(matchers), 7)
            self.assertTrue(all("adobe" in rule for rule in matchers))
        flclash = render_flclash(policy)
        self.assertNotIn('"flclash-only-groups"', flclash)
        for rule in matchers:
            self.assertIn(json.dumps(rule + "," + switch, ensure_ascii=False), flclash)

        shared = shared_policy(policy)
        openclash = yaml.safe_load(render_openclash(shared).split("[YAML]\n", 1)[1])
        self.assertNotIn(switch, [group["name"] for group in openclash["proxy-groups!"]])
        for rule in matchers:
            self.assertFalse(any(entry.startswith(rule + ",") for entry in openclash["rules!"]))

        loon, _, artifacts = render_loon(shared, region_filters())
        manifest = artifacts[DIRECTORY / "rule-subscriptions.conf"]
        catalog = artifacts[DIRECTORY / "subscriptions.md"]
        retired_list = artifacts[DIRECTORY / "rules" / "inline-reject.list"]
        self.assertNotIn(switch, loon)
        self.assertNotIn("inline-reject.list", manifest)
        self.assertNotIn("inline-reject.list", catalog)
        for source in (loon, *artifacts.values()):
            self.assertNotRegex(source, r"(?i)adobegenuine\.com|adobe\.io|adobestats\.io|api\.mcneel\.com|,adobe\.com(?:,|\n)")
        self.assertEqual(
            [line for line in retired_list.splitlines() if line and not line.startswith("#")],
            ["DOMAIN,retired-inline-reject.invalid"],
        )
        for filename, example in {
            "inline-direct.list": "DOMAIN-SUFFIX,windowsupdate.com",
            "inline-direct-2.list": "DOMAIN-SUFFIX,autodesk.com.cn",
            "inline-direct-3.list": "DOMAIN-KEYWORD,nvidia",
            "inline-direct-4.list": "DOMAIN-SUFFIX,uuyc.163.com",
        }.items():
            self.assertIn(filename, manifest)
            self.assertIn(example, artifacts[DIRECTORY / "rules" / filename])


class OpenClashRoutingTest(unittest.TestCase):
    def setUp(self):
        policy = shared_policy(json.loads(POLICY_PATH.read_text(encoding="utf-8")))
        header, body = render_openclash(policy).split("[YAML]\n")
        self.assertIn("[General]\nRESTART=true\n", header)
        command = header.split("[Overwrite]\n")[1].strip()
        prefix = """ruby_edit "$CONFIG_FILE" '["proxy-groups"]' '"""
        self.assertTrue(command.startswith(prefix) and command.endswith("'"))
        self.expression = command[len(prefix):-1]
        self.assertNotIn("'", self.expression)
        self.overlay = {k.removesuffix("!"): v for k, v in yaml.safe_load(body).items()}

    def apply_groups(self, names, providers=None, base=None):
        value = {**(base or {}), **self.overlay, "proxies": [{"name": n} for n in names],
                 "proxy-providers": providers or {}}
        program = ('require "json"; Value = JSON.parse(STDIN.read); '
                   'Value["proxy-groups"] = ' + self.expression + '; puts JSON.generate(Value)')
        output = subprocess.run(
            ["ruby", "-EUTF-8", "-e", program], input=json.dumps(value),
            capture_output=True, text=True, check=True)
        self.running = json.loads(output.stdout)
        groups = self.running["proxy-groups"]
        indexed = {g["name"]: g for g in groups}
        self.assertEqual(len(indexed), len(groups))
        return indexed

    def test_muse_routes(self):
        policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
        shared = shared_policy(policy)
        loon, _, files = render_loon(shared, region_filters())
        rules = ["DOMAIN-SUFFIX,muse.ai,Muse", "DOMAIN-SUFFIX,meta.ai,Muse"]
        for lines in (policy["rules"], self.overlay["rules"], loon.splitlines()):
            for rule in rules:
                self.assertEqual(lines.count(rule), 1)
                if "DOMAIN-KEYWORD,meta,默认代理" in lines:
                    self.assertLess(lines.index(rule), lines.index("DOMAIN-KEYWORD,meta,默认代理"))
            self.assertFalse(any(line.startswith("DOMAIN-KEYWORD,muse,") for line in lines))
        self.assertEqual(files[DIRECTORY / "rules/inline-muse.list"].splitlines()[1:],
                         ["DOMAIN-SUFFIX,muse.ai", "DOMAIN-SUFFIX,meta.ai"])
        self.assertIn("inline-muse.list,policy=Muse,", files[DIRECTORY / "rule-subscriptions.conf"])
        self.assertIn("Muse = select,默认代理,", loon)
        self.assertEqual(self.apply_groups(["HK01"])["Muse"]["proxies"][0], "默认代理")

    def test_icons_across_clients(self):
        policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
        icons = policy["group-icons"]
        loon, _, _ = render_loon(shared_policy(policy), region_filters())
        section = loon.split("[Proxy Group]\n")[1].split("\n\n")[0]
        names = [line.split(" = ")[0] for line in section.splitlines()]
        exclusive = set(policy["flclash-only-groups"])
        self.assertEqual(set(names), set(icons) - exclusive)
        self.assertEqual(len(set(icons.values())), len(icons))
        for line in section.splitlines():
            name = line.split(" = ")[0]
            self.assertTrue(line.endswith(",img-url=" + icons[name]), name)
            self.assertRegex(icons[name], r"^https://[^,\s]+$")
        nodes = [name.removesuffix("自动测速") + " 01" for name in region_filters()]
        js = render_flclash(policy) + "\nconsole.log(JSON.stringify(main(JSON.parse(process.argv[1]))));"
        payload = {"proxies": [{"name": n, "type": "ss", "server": "node.example.org", "port": 443} for n in nodes]}
        config = json.loads(subprocess.check_output(["node", "-e", js, json.dumps(payload)], text=True))
        self.assertNotIn("group-icons", config)
        fl = {g["name"]: g for g in config["proxy-groups"]}
        for name, url in icons.items():
            self.assertEqual(fl[name]["icon"], url, name)
        for name in exclusive | {"JAVDb", "Muse"}:
            self.assertRegex(fl[name]["icon"], r"^https://raw[.]githubusercontent[.]com/SrCheung/rules-and-configs/main/rulesets/icons/[a-z]+[.]png$")
            asset = POLICY_PATH.parent / "icons" / fl[name]["icon"].split("/")[-1]
            self.assertTrue(asset.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        for groups in (self.apply_groups(nodes), self.apply_groups([], {"sub": {"type": "http"}})):
            self.assertTrue(exclusive.isdisjoint(groups))
            for name in names:
                self.assertEqual(groups[name]["icon"], icons[name], name)
        for groups in (fl, self.apply_groups(nodes)):
            for label in region_filters():
                self.assertEqual(groups[label.removesuffix("自动测速")]["icon"], icons[label])

    def test_provider_dns_dependencies_are_removed_before_group_selection(self):
        for providers in (None, {"airport": {"type": "http"}}):
            base = {
                "dns": {
                    "listen": "0.0.0.0:7874", "enhanced-mode": "fake-ip",
                    "fake-ip-filter": ["rule-set:stale", "rule-set:oc-cn-domain"],
                    "nameserver-policy": {"rule-set:awavenue-ads,category-ads-all": "rcode://success"},
                    "proxy-server-nameserver-policy": {"rule-set:cn": "system"},
                    "nameserver": ["192.0.2.1"], "fallback": ["192.0.2.2"],
                },
                "hosts": {"router.lan": "lan", "test.invalid": "192.0.2.3"},
                "sub-rules": {"old": ["RULE-SET,stale,REJECT"]},
                "authentication": ["test:sample"], "mixed-port": 7893,
                "tun": {"enable": True}, "ntp": {"enable": True},
            }
            self.apply_groups(["HK01"], providers, base)
            running = self.running
            for key in ("authentication", "mixed-port", "tun"):
                self.assertEqual(running[key], base[key])
            self.assertEqual(running["hosts"], {"router.lan": "lan"})
            self.assertNotIn("sub-rules", running)
            self.assertNotIn("ntp", running)
            self.assertNotIn("x-personal-routing", running)
            dns = running["dns"]
            self.assertEqual(dns["listen"], "0.0.0.0:7874")
            self.assertEqual(dns["enhanced-mode"], "fake-ip")
            self.assertNotIn("nameserver-policy", dns)
            self.assertNotIn("proxy-server-nameserver-policy", dns)
            self.assertNotIn("192.0.2.", json.dumps(dns))
            self.assertIn("rule-set:oc-cn-domain", dns["fake-ip-filter"])
            for entry in dns["fake-ip-filter"]:
                if entry.startswith("rule-set:"):
                    self.assertIn(entry.split(":")[1], running["rule-providers"])

    def test_direct_nodes(self):
        names = ["东京 01", "HKG-1", "🇺🇸 Tokyo", "巴黎", "法兰西 FR02", "未知", "HK US", "CN2"]
        groups = self.apply_groups(names + ["官网: example.org", "剩余流量：8GB", "套餐到期: 明天"])
        self.assertEqual(groups["手动节点"]["proxies"], names)
        self.assertEqual(groups["全局自动测速"]["proxies"], names)
        self.assertEqual(groups["美国自动测速"]["proxies"], ["🇺🇸 Tokyo"])
        self.assertEqual(groups["香港"]["proxies"], ["香港自动测速", "HKG-1"])
        self.assertIn("法国自动测速", groups["OpenAI"]["proxies"])
        self.assertNotIn("台湾自动测速", groups)
        self.assertIn("日本", groups["Google Play"]["proxies"])
        self.assertEqual(groups["未识别地区"]["proxies"], ["未知", "HK US", "CN2"])
        for group in groups.values():
            self.assertNotIn("include-all", group)
            self.assertTrue(group["proxies"])

    def test_flagged_notices_and_taiwan_label(self):
        node = "🇨🇳台湾高速02"
        groups = self.apply_groups([node, "🇦🇱 剩余流量：10 GB", "🇺🇳 官网 example.org",
                                    "距离下次重置剩余：2 天", "发布页: example.org", "🇦🇱 套餐到期：明天"])
        self.assertEqual(groups["手动节点"]["proxies"], [node])
        self.assertEqual(groups["台湾自动测速"]["proxies"], [node])
        self.assertNotIn("中国自动测速", groups)
        self.assertNotIn("未识别地区", groups)

    def test_provider_and_mixed_subscriptions(self):
        for names in ([], ["HK-1"]):
            groups = self.apply_groups(names, {"airport": {"type": "http"}})
            self.assertTrue(groups["手动节点"]["include-all"])
            self.assertIn("剩余流量", groups["香港自动测速"]["exclude-filter"])
            self.assertIn("日本自动测速", groups["默认代理"]["proxies"])

    def test_empty_and_colliding_region_names(self):
        self.assertEqual(self.apply_groups(["剩余流量: 0GB"])["手动节点"]["proxies"], ["REJECT"])
        groups = self.apply_groups(["香港", "香港自动测速"])
        self.assertNotIn("香港", groups)
        self.assertIn("香港自动测速组", groups["默认代理"]["proxies"])


if __name__ == "__main__":
    unittest.main()
