import json
import unittest

import yaml

from build import POLICY_PATH, region_filters, render_flclash, render_openclash, shared_policy
from loon import DIRECTORY, render_loon


class SoftwareDisconnectTest(unittest.TestCase):
    def test_only_flclash_gets_the_switch_and_loon_keeps_legacy_urls(self):
        policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
        switch = "Rhino / Adobe 断联"
        group = next((group for group in policy["proxy-groups"] if group["name"] == switch), None)
        self.assertIsNotNone(group, "FlClash disconnect selector is missing")
        self.assertEqual(group["type"], "select")
        self.assertEqual(group["proxies"], ["REJECT", "PASS"])

        matchers = [rule.rsplit(",", 1)[0] for rule in policy["rules"] if rule.endswith("," + switch)]
        self.assertEqual(len(matchers), 8)
        self.assertIn("DOMAIN,api.mcneel.com", matchers)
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


if __name__ == "__main__":
    unittest.main()
