// FlClash 动态国家分流
// 每家机场单独用 URL 导入，再把这份脚本选为扩展脚本。
// 国家和地区按节点名称、旗帜或常见简称识别，节点名称不明确时仍可手动选择。
// 在默认代理直接选自动测速组，具体线路在手动节点里选择。

// 节点名称按完整名称匹配。机场例外可用独有节点名 matchNode 或节点服务器域名后缀 serverSuffix 定位。
const NODE_FILTER = {
  keepNames: [],
  excludeNames: [],
  airports: [
    // { serverSuffix: "nodes.example.com", keepNames: ["保留的节点全名"], excludeNames: ["排除的节点全名"] },
  ],
};

const NOTICE_TITLES = [
  "官网", "官網", "官方网站", "官方網站", "官网地址", "官網地址", "官网入口", "官網入口",
  "官方地址", "官方入口", "网站地址", "網站地址", "官方站点", "官方站點", "官方站",
  "主页", "主頁", "首页", "首頁", "备用网址", "備用網址", "备用地址", "備用地址",
  "用户面板", "用戶面板", "面板地址", "面板入口", "登录入口", "登入入口", "个人中心", "個人中心",
  "订阅地址", "訂閱地址", "订阅链接", "訂閱連結", "訂閱鏈接", "订阅入口", "訂閱入口",
  "订阅信息", "訂閱資訊", "订阅状态", "訂閱狀態", "导入链接", "匯入連結",
  "客服", "在线客服", "線上客服", "联系客服", "聯絡客服", "客服交流群", "客服群", "客服链接", "客服連結", "官方群",
  "交流群", "官方群组", "官方群組", "用户群", "用戶群", "加群", "电报群", "電報群", "电报频道", "電報頻道",
  "剩余流量", "剩餘流量", "流量剩余", "流量剩餘", "剩余数据", "剩餘數據", "剩余配额", "剩餘配額",
  "已用流量", "已使用流量", "流量已用", "总流量", "總流量", "可用流量", "流量用量", "流量余量",
  "流量資訊", "流量信息", "流量用尽", "流量用盡", "流量耗尽", "流量耗盡",
  "到期时间", "到期時間", "到期日期", "订阅到期", "訂閱到期", "套餐到期", "套餐已到期", "套餐已过期",
  "套餐已過期", "有效期", "有效期限", "有效期至", "剩余天数", "剩餘天數", "剩余时间", "剩餘時間",
  "距离到期", "距離到期", "下次重置", "距离下次重置", "距離下次重置", "距下次重置",
  "重置时间", "重置時間", "重置日期", "重置周期", "重置週期", "流量重置", "下次流量重置", "更新时间", "更新時間",
  "套餐信息", "套餐資訊", "当前套餐", "目前套餐", "购买套餐", "購買套餐", "套餐续费", "套餐續費",
  "续费提示", "續費提示", "续费入口", "續費入口", "请续费", "請續費",
  "账号过期", "帳號過期", "账号到期", "帳號到期", "订阅已过期", "訂閱已過期",
  "公告", "机场公告", "機場公告", "重要公告", "维护公告", "維護公告", "节点维护公告", "節點維護公告",
  "维护中", "維護中", "节点停用", "節點停用", "节点公告", "節點公告", "升级通知", "升級通知",
  "节点故障通知", "節點故障通知", "使用教程", "使用教學", "使用说明", "使用說明",
  "导入教程", "匯入教學", "使用须知", "使用須知", "新手教程", "新手教學",
  "节点总数", "节点数量", "節點數量", "占位节点", "佔位節點", "占位", "佔位",
  "official website", "official site", "homepage", "website", "user panel", "dashboard url",
  "subscription url", "subscription link", "subscription info", "subscription status",
  "customer support", "support link", "contact support", "telegram group", "discord server",
  "remaining data", "data remaining", "data left", "remaining traffic", "traffic remaining",
  "traffic left", "remaining quota", "data usage", "used traffic", "used data", "total traffic",
  "total data", "traffic reset", "next reset", "reset date", "remaining days", "expires", "expire date",
  "valid until", "expiration", "expiry date", "subscription expires", "subscription expired",
  "plan expired", "renew subscription", "account expired", "announcement", "maintenance notice",
  "last updated", "setup guide", "import guide", "tutorial", "placeholder",
];

const NOTICE_SENTENCE = /^(?:请|請)(?:先|及时|及時|尽快|儘快)?(?:更新订阅|更新訂閱|刷新订阅|刷新訂閱|重新导入订阅|重新匯入訂閱|登录官网|登入官網|联系客服|聯絡客服|购买套餐|購買套餐)|^please (?:update|refresh|reimport|renew) (?:your |the )?subscription/u;
const INFO_BOUNDARY = /^[\s\d:=|,，。；;!！?？/\\\[\](){}【】〔〕「」『』<>《》._–—-]|^(?:请|請|已|还有|還有|剩[余餘]?|为|為|耗[尽盡]|不足|于|於)/u;
const DECORATIVE_PREFIX = /^[\s[\](){}【】〔〕「」『』<>《》|·•★☆_=+*~!！:–—\-\u2500-\u259f\u2600-\u27bf\u{1F000}-\u{1FAFF}]+/u;
const LEADING_SYMBOLS = /^[\s|·•★☆_=+*~!！:–—\-\u2500-\u259f\u2600-\u27bf\u{1F000}-\u{1FAFF}]+/u;
const BRACKETED_PREFIX = /^(?:\[[^\]]{1,32}\]|【[^】]{1,32}】|〔[^〕]{1,32}〕|「[^」]{1,32}」|\([^)]{1,32}\))\s*/u;
const DIVIDER = /^[\s[\](){}【】〔〕「」『』<>《》:：|·•…★☆_=+*~#.–—\-\u2500-\u259f]+$/u;
const DATE_LABEL = /^\d{4}(?:年\d{1,2}月\d{1,2}日|[-/.]\d{1,2}[-/.]\d{1,2})(?: +\d{1,2}:\d{2}(?::\d{2})?)?$/u;
const DATA_LABEL = /^\d+(?:[.,]\d+)*\s*(?:[kmgt]i?b|字节|字節|兆字节|吉字节)(?:\s*\/\s*\d+(?:[.,]\d+)*\s*(?:[kmgt]i?b|字节|字節))?$/u;
const WEBSITE_LABEL = /^(?:https?:\/\/|www\.|(?:t\.me|telegram\.me|discord\.gg|discord\.com\/invite)\/)\S+$/u;
const SERVER_PROXIES = new Set([
  "ss", "ssr", "vmess", "vless", "trojan", "hysteria", "hysteria2", "tuic", "anytls",
  "socks5", "http", "snell", "wireguard", "ssh", "mieru", "masque",
]);

function normalizeLabel(value) {
  return typeof value === "string"
    ? value.normalize("NFKC").toLowerCase()
      .replace(/[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff\ufe0e\ufe0f]/gu, "")
      .replace(/\s+/gu, " ").trim()
    : "";
}

function normalizedServer(node) {
  return normalizeLabel(node.server).replace(/^\[|\]$/gu, "").replace(/\.$/u, "");
}

function hasValidEndpoint(node) {
  const type = normalizeLabel(node.type);
  if (type === "wireguard" && Array.isArray(node.peers) && node.peers.length) return true;
  const server = normalizedServer(node);
  if (!type || (SERVER_PROXIES.has(type) && !server)) return false;
  if (/^(?:0\.0\.0\.0|::|::0|0:0:0:0:0:0:0:0|invalid)$/u.test(server) || server.endsWith(".invalid")) return false;
  if (/^[a-z][a-z0-9+.-]*:\/\//u.test(server) || /\s/u.test(server)) return false;
  if (node.port === undefined || node.port === null || node.port === "") return true;
  if ((type === "hysteria" || type === "hysteria2") && node.ports) return true;
  const port = Number(node.port);
  return Number.isInteger(port) && port >= 1 && port <= 65535;
}

function isNoticeLabel(label, node) {
  if (DATE_LABEL.test(label) || DATA_LABEL.test(label) || NOTICE_SENTENCE.test(label)) return true;
  const traffic = label.match(/^(?:流量|剩余|剩餘|已用|用量|traffic|data|quota)\s*[:=]\s*(.+)$/u);
  if (traffic && DATA_LABEL.test(traffic[1])) return true;
  const time = label.match(/^(?:到期|过期|過期|重置|更新|expire|reset)\s*[:=]\s*(.+)$/u);
  if (time && DATE_LABEL.test(time[1])) return true;
  if (WEBSITE_LABEL.test(label)) {
    const address = label.replace(/^https?:\/\//u, "").split(/[/?#]/u, 1)[0];
    const server = normalizedServer(node);
    return address !== server + ":" + node.port && address !== "[" + server + "]:" + node.port;
  }
  if (/^(?:官网|官網|官方入口)\s+(?:专线|專線|线路|線路)(?:$|[\s\d_-])/u.test(label)) return false;
  return NOTICE_TITLES.some((title) => {
    if (!label.startsWith(title)) return false;
    const tail = label.slice(title.length);
    return !tail || INFO_BOUNDARY.test(tail) || WEBSITE_LABEL.test(tail);
  });
}

function isAirportNotice(node) {
  const label = normalizeLabel(node.name);
  if (DIVIDER.test(label) || isNoticeLabel(label.replace(DECORATIVE_PREFIX, ""), node)) return true;

  let rest = label.replace(LEADING_SYMBOLS, "");
  for (let count = 0; count < 2; count++) {
    const remainder = rest.replace(BRACKETED_PREFIX, "");
    if (remainder === rest) break;
    if (isNoticeLabel(remainder.replace(DECORATIVE_PREFIX, ""), node)) return true;
    rest = remainder.replace(LEADING_SYMBOLS, "");
  }
  return false;
}

function filterSettings(nodes) {
  const names = new Set(nodes.map((node) => normalizeLabel(node.name)));
  const servers = new Set(nodes.map(normalizedServer));
  const matchingAirports = NODE_FILTER.airports.filter((airport) => {
    const matchName = normalizeLabel(airport.matchNode);
    const suffix = normalizeLabel(airport.serverSuffix).replace(/^\.+|\.+$/gu, "");
    return (matchName && names.has(matchName)) ||
      (suffix && [...servers].some((server) => server === suffix || server.endsWith("." + suffix)));
  });
  const settings = [NODE_FILTER, ...matchingAirports];
  return {
    keep: new Set(settings.flatMap((item) => item.keepNames || []).map(normalizeLabel)),
    exclude: new Set(settings.flatMap((item) => item.excludeNames || []).map(normalizeLabel)),
  };
}

function dialerName(node) {
  const name = node["dialer-proxy"];
  return typeof name === "string" && name && !BUILTIN_OUTBOUNDS.has(name) ? name : "";
}

function filterAirportNodes(sourceNodes) {
  const named = sourceNodes.filter((node) => node && normalizeLabel(node.name));
  const settings = filterSettings(named);
  const candidates = named.filter((node) =>
    hasValidEndpoint(node) && !settings.exclude.has(normalizeLabel(node.name))
  );
  const byName = new Map(candidates.map((node) => [node.name, node]));
  const excluded = new Set(named.filter((node) => !byName.has(node.name)).map((node) => node.name));
  const dependents = new Map();
  for (const node of candidates) {
    const dialer = dialerName(node);
    if (!dialer) continue;
    const children = dependents.get(dialer) || [];
    children.push(node.name);
    dependents.set(dialer, children);
  }
  // 明确无效或手工排除的拨号节点会使其下游节点不可用。
  for (const name of excluded) {
    for (const child of dependents.get(name) || []) excluded.add(child);
  }

  const selectable = candidates.filter((node) => !excluded.has(node.name) &&
    (settings.keep.has(normalizeLabel(node.name)) || !isAirportNotice(node))
  );
  const included = new Set(selectable.map((node) => node.name));
  // 名称像通知的可用前置节点仅在真实线路依赖它时保留连接定义。
  for (const name of included) {
    const dialer = dialerName(byName.get(name));
    if (dialer && byName.has(dialer) && !excluded.has(dialer)) included.add(dialer);
  }
  return { selectable, effective: candidates.filter((node) => included.has(node.name)) };
}

const POLICY = {
  "mode": "rule",
  "group-icons": {
    "默认代理": "https://raw.githubusercontent.com/Koolson/Qure/master/IconSet/Color/Proxy.png",
    "全局自动测速": "https://raw.githubusercontent.com/Koolson/Qure/master/IconSet/Color/Auto.png",
    "Muse": "https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/rulesets/icons/muse.png",
    "OpenAI": "https://raw.githubusercontent.com/Koolson/Qure/master/IconSet/Color/ChatGPT.png",
    "Claude": "https://raw.githubusercontent.com/Koolson/Qure/master/IconSet/Color/Claude.png",
    "Google": "https://raw.githubusercontent.com/Koolson/Qure/master/IconSet/Color/Google_Search.png",
    "GitHub": "https://raw.githubusercontent.com/Koolson/Qure/master/IconSet/Color/GitHub.png",
    "YouTube": "https://raw.githubusercontent.com/Koolson/Qure/master/IconSet/Color/YouTube.png",
    "Netflix": "https://raw.githubusercontent.com/Koolson/Qure/master/IconSet/Color/Netflix_Letter.png",
    "Disney+": "https://raw.githubusercontent.com/Koolson/Qure/master/IconSet/Color/Disney+.png",
    "手动节点": "https://raw.githubusercontent.com/fmz200/wool_scripts/main/icons/apps/select.png",
    "Gemini": "https://raw.githubusercontent.com/fmz200/wool_scripts/main/icons/apps/Gemini_01.png",
    "PikPak": "https://raw.githubusercontent.com/fmz200/wool_scripts/main/icons/apps/PikPak.png",
    "Google Play": "https://raw.githubusercontent.com/homarr-labs/dashboard-icons/main/png/google-play.png",
    "JAVDb": "https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/rulesets/icons/javdb.png",
    "Rhino 断联": "https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/rulesets/icons/rhino.png",
    "Adobe 断联": "https://raw.githubusercontent.com/SrCheung/rules-and-configs/main/rulesets/icons/adobe.png",
    "香港自动测速": "https://raw.githubusercontent.com/jdecked/twemoji/main/assets/72x72/1f1ed-1f1f0.png",
    "台湾自动测速": "https://raw.githubusercontent.com/jdecked/twemoji/main/assets/72x72/1f1f9-1f1fc.png",
    "日本自动测速": "https://raw.githubusercontent.com/jdecked/twemoji/main/assets/72x72/1f1ef-1f1f5.png",
    "新加坡自动测速": "https://raw.githubusercontent.com/jdecked/twemoji/main/assets/72x72/1f1f8-1f1ec.png",
    "韩国自动测速": "https://raw.githubusercontent.com/jdecked/twemoji/main/assets/72x72/1f1f0-1f1f7.png",
    "马来西亚自动测速": "https://raw.githubusercontent.com/jdecked/twemoji/main/assets/72x72/1f1f2-1f1fe.png",
    "美国自动测速": "https://raw.githubusercontent.com/jdecked/twemoji/main/assets/72x72/1f1fa-1f1f8.png",
    "英国自动测速": "https://raw.githubusercontent.com/jdecked/twemoji/main/assets/72x72/1f1ec-1f1e7.png",
    "德国自动测速": "https://raw.githubusercontent.com/jdecked/twemoji/main/assets/72x72/1f1e9-1f1ea.png",
    "荷兰自动测速": "https://raw.githubusercontent.com/jdecked/twemoji/main/assets/72x72/1f1f3-1f1f1.png",
    "阿尔巴尼亚自动测速": "https://raw.githubusercontent.com/jdecked/twemoji/main/assets/72x72/1f1e6-1f1f1.png",
    "加拿大自动测速": "https://raw.githubusercontent.com/jdecked/twemoji/main/assets/72x72/1f1e8-1f1e6.png",
    "澳大利亚自动测速": "https://raw.githubusercontent.com/jdecked/twemoji/main/assets/72x72/1f1e6-1f1fa.png"
  },
  "rule-providers": {
    "lan-domain": {
      "type": "http",
      "behavior": "domain",
      "format": "mrs",
      "url": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/private.mrs",
      "proxy": "DIRECT",
      "path": "./rule_providers/lan-domain.mrs",
      "interval": 86400
    },
    "lan-ip": {
      "type": "http",
      "behavior": "ipcidr",
      "format": "mrs",
      "url": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geoip/private.mrs",
      "proxy": "DIRECT",
      "path": "./rule_providers/lan-ip.mrs",
      "interval": 86400
    },
    "openai": {
      "type": "http",
      "behavior": "domain",
      "format": "mrs",
      "url": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/openai.mrs",
      "proxy": "DIRECT",
      "path": "./rule_providers/openai.mrs",
      "interval": 86400
    },
    "gemini": {
      "type": "http",
      "behavior": "domain",
      "format": "mrs",
      "url": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/google-gemini.mrs",
      "proxy": "DIRECT",
      "path": "./rule_providers/google-gemini.mrs",
      "interval": 86400
    },
    "claude": {
      "type": "http",
      "behavior": "classical",
      "format": "yaml",
      "url": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Clash/Claude/Claude.yaml",
      "proxy": "DIRECT",
      "path": "./rule_providers/claude.yaml",
      "interval": 86400
    },
    "github": {
      "type": "http",
      "behavior": "domain",
      "format": "mrs",
      "url": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/github.mrs",
      "proxy": "DIRECT",
      "path": "./rule_providers/github.mrs",
      "interval": 86400
    },
    "youtube": {
      "type": "http",
      "behavior": "domain",
      "format": "mrs",
      "url": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/youtube.mrs",
      "proxy": "DIRECT",
      "path": "./rule_providers/youtube.mrs",
      "interval": 86400
    },
    "download": {
      "type": "http",
      "behavior": "classical",
      "format": "yaml",
      "url": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Clash/Download/Download.yaml",
      "proxy": "DIRECT",
      "path": "./rule_providers/download.yaml",
      "interval": 86400
    },
    "china-domain": {
      "type": "http",
      "behavior": "domain",
      "format": "mrs",
      "url": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/cn.mrs",
      "proxy": "DIRECT",
      "path": "./rule_providers/china-domain.mrs",
      "interval": 86400
    },
    "china-ip": {
      "type": "http",
      "behavior": "ipcidr",
      "format": "mrs",
      "url": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geoip/cn.mrs",
      "proxy": "DIRECT",
      "path": "./rule_providers/china-ip.mrs",
      "interval": 86400
    },
    "overseas": {
      "type": "http",
      "behavior": "domain",
      "format": "mrs",
      "url": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/geolocation-!cn.mrs",
      "proxy": "DIRECT",
      "path": "./rule_providers/overseas.mrs",
      "interval": 86400
    },
    "google-play": {
      "type": "http",
      "behavior": "domain",
      "format": "mrs",
      "url": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/google-play.mrs",
      "proxy": "DIRECT",
      "path": "./rule_providers/google-play.mrs",
      "interval": 86400
    },
    "netflix": {
      "type": "http",
      "behavior": "domain",
      "format": "mrs",
      "url": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/netflix.mrs",
      "proxy": "DIRECT",
      "path": "./rule_providers/netflix.mrs",
      "interval": 86400
    },
    "disney": {
      "type": "http",
      "behavior": "domain",
      "format": "mrs",
      "url": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/disney.mrs",
      "proxy": "DIRECT",
      "path": "./rule_providers/disney.mrs",
      "interval": 86400
    },
    "javdb": {
      "type": "http",
      "behavior": "domain",
      "format": "mrs",
      "url": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/javdb.mrs",
      "proxy": "DIRECT",
      "path": "./rule_providers/javdb.mrs",
      "interval": 86400
    },
    "pikpak": {
      "type": "http",
      "behavior": "domain",
      "format": "mrs",
      "url": "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/pikpak.mrs",
      "proxy": "DIRECT",
      "path": "./rule_providers/pikpak.mrs",
      "interval": 86400
    }
  },
  "rules": [
    "RULE-SET,lan-domain,DIRECT",
    "RULE-SET,lan-ip,DIRECT,no-resolve",
    "DOMAIN-SUFFIX,apps.apple.com,DIRECT",
    "DOMAIN-SUFFIX,itunes.apple.com,DIRECT",
    "DOMAIN-SUFFIX,mzstatic.com,DIRECT",
    "DOMAIN-SUFFIX,apple.com,DIRECT",
    "DOMAIN-SUFFIX,cdn-apple.com,DIRECT",
    "DOMAIN-SUFFIX,icloud.com,DIRECT",
    "DOMAIN-SUFFIX,windowsupdate.com,DIRECT",
    "DOMAIN-SUFFIX,delivery.mp.microsoft.com,DIRECT",
    "DOMAIN-SUFFIX,update.microsoft.com,DIRECT",
    "DOMAIN-SUFFIX,do.dsp.mp.microsoft.com,DIRECT",
    "DOMAIN,emdl.ws.microsoft.com,DIRECT",
    "DOMAIN,tsfe.trafficshaping.dsp.mp.microsoft.com,DIRECT",
    "AND,((PROCESS-NAME,cloudflared.exe),(NETWORK,TCP),(DST-PORT,7844)),DIRECT",
    "DOMAIN-SUFFIX,photo-api.adobe.io,Adobe 断联",
    "DOMAIN-SUFFIX,ic.adobe.io,Adobe 断联",
    "DOMAIN-SUFFIX,cc-api-data.adobe.io,Adobe 断联",
    "DOMAIN-SUFFIX,prod.adobegenuine.com,Adobe 断联",
    "DOMAIN-REGEX,^[a-zA-Z0-9]{10}[a-zA-Z0-9]?[a-zA-Z0-9]?\\.(adobe\\.io|adobestats\\.io|prod\\.cloud\\.adobe\\.io)$,Adobe 断联",
    "DOMAIN-KEYWORD,adobe.com,Adobe 断联",
    "DOMAIN-KEYWORD,adobestats.io,Adobe 断联",
    "DOMAIN,api.mcneel.com,Rhino 断联",
    "DOMAIN-SUFFIX,autodesk.com.cn,DIRECT",
    "DOMAIN-SUFFIX,adsk.com.cn,DIRECT",
    "DOMAIN-SUFFIX,autodesk.com,手动节点",
    "DOMAIN-SUFFIX,autodesk.net,手动节点",
    "DOMAIN-SUFFIX,autodesk.io,手动节点",
    "DOMAIN-KEYWORD,nvidia,DIRECT",
    "DOMAIN-KEYWORD,camel-hub,Google",
    "DOMAIN-SUFFIX,muse.ai,Muse",
    "DOMAIN-SUFFIX,meta.ai,Muse",
    "DOMAIN-KEYWORD,meta,默认代理",
    "DOMAIN-SUFFIX,uuyc.163.com,DIRECT",
    "OR,((PROCESS-NAME,com.netease.uuremote),(PROCESS-NAME,GameViewer.exe),(PROCESS-NAME,GameViewerServer.exe),(PROCESS-NAME,GameViewerService.exe),(PROCESS-NAME,GameViewerLauncher.exe),(PROCESS-NAME,GameViewerHealthd.exe),(PROCESS-NAME,uuyc-cli.exe),(PROCESS-NAME,uuyc-mux.exe)),DIRECT",
    "AND,((NETWORK,UDP),(OR,((DOMAIN,stun.parsec.app),(DOMAIN,stun6.parsec.app)))),DIRECT",
    "AND,((NETWORK,UDP),(OR,((PROCESS-NAME,parsecd.exe),(PROCESS-NAME,pservice.exe),(PROCESS-NAME,tv.parsec.client),(PROCESS-PATH-WILDCARD,*/Parsec.app/Contents/MacOS/parsecd),(PROCESS-PATH,/usr/bin/parsecd)))),DIRECT",
    "AND,((NETWORK,TCP),(OR,((DOMAIN-SUFFIX,parsec.app),(DOMAIN-SUFFIX,parsecgaming.com),(DOMAIN-SUFFIX,parsecusercontent.com)))),默认代理",
    "AND,((NETWORK,TCP),(OR,((PROCESS-NAME,parsecd.exe),(PROCESS-NAME,pservice.exe),(PROCESS-NAME,tv.parsec.client),(PROCESS-PATH-WILDCARD,*/Parsec.app/Contents/MacOS/parsecd),(PROCESS-PATH,/usr/bin/parsecd)))),默认代理",
    "PROCESS-NAME,com.android.vending,Google Play",
    "PROCESS-NAME,com.google.android.apps.bard,Gemini",
    "PROCESS-NAME,com.google.android.youtube,YouTube",
    "RULE-SET,google-play,Google Play",
    "DOMAIN,android.apis.google.com,Google Play",
    "DOMAIN,android.clients.google.com,Google Play",
    "DOMAIN,services.googleapis.cn,Google Play",
    "DOMAIN,services.googleapis.com,Google Play",
    "DOMAIN,dl.google.com,Google Play",
    "DOMAIN,dl-ssl.google.com,Google Play",
    "DOMAIN-SUFFIX,gvt1.com,Google Play",
    "DOMAIN-SUFFIX,gvt2.com,Google Play",
    "DOMAIN-SUFFIX,gvt3.com,Google Play",
    "RULE-SET,openai,OpenAI",
    "RULE-SET,gemini,Gemini",
    "RULE-SET,claude,Claude",
    "RULE-SET,github,GitHub",
    "RULE-SET,youtube,YouTube",
    "RULE-SET,netflix,Netflix",
    "RULE-SET,disney,Disney+",
    "RULE-SET,javdb,JAVDb",
    "RULE-SET,pikpak,PikPak",
    "DOMAIN-SUFFIX,dssedge.com,Disney+",
    "RULE-SET,download,DIRECT",
    "RULE-SET,china-domain,DIRECT",
    "RULE-SET,overseas,默认代理",
    "RULE-SET,china-ip,DIRECT",
    "MATCH,默认代理"
  ],
  "proxy-groups": [
    {
      "name": "默认代理",
      "type": "select",
      "proxies": [
        "全局自动测速",
        "手动节点",
        "香港自动",
        "日本自动",
        "美国自动"
      ]
    },
    {
      "name": "全局自动测速",
      "type": "url-test",
      "url": "https://www.gstatic.com/generate_204",
      "interval": 600,
      "tolerance": 50,
      "empty-fallback": "REJECT",
      "hidden": true
    },
    {
      "name": "手动节点",
      "type": "select",
      "empty-fallback": "REJECT"
    },
    {
      "name": "Rhino 断联",
      "type": "select",
      "proxies": [
        "REJECT",
        "PASS"
      ]
    },
    {
      "name": "Adobe 断联",
      "type": "select",
      "proxies": [
        "REJECT",
        "PASS"
      ]
    },
    {
      "name": "OpenAI",
      "type": "select",
      "proxies": [
        "默认代理",
        "美国自动",
        "日本自动",
        "香港自动",
        "手动节点"
      ]
    },
    {
      "name": "Muse",
      "type": "select",
      "proxies": [
        "默认代理",
        "美国自动",
        "日本自动",
        "香港自动",
        "手动节点"
      ]
    },
    {
      "name": "Gemini",
      "type": "select",
      "proxies": [
        "默认代理",
        "美国自动",
        "日本自动",
        "香港自动",
        "手动节点"
      ]
    },
    {
      "name": "Google",
      "type": "select",
      "proxies": [
        "默认代理",
        "美国自动",
        "日本自动",
        "香港自动",
        "手动节点"
      ]
    },
    {
      "name": "Google Play",
      "type": "select",
      "proxies": [
        "全局自动测速"
      ]
    },
    {
      "name": "Claude",
      "type": "select",
      "proxies": [
        "默认代理",
        "美国自动",
        "日本自动",
        "香港自动",
        "手动节点"
      ]
    },
    {
      "name": "GitHub",
      "type": "select",
      "proxies": [
        "默认代理",
        "美国自动",
        "日本自动",
        "香港自动",
        "手动节点"
      ]
    },
    {
      "name": "YouTube",
      "type": "select",
      "proxies": [
        "默认代理",
        "香港自动",
        "日本自动",
        "美国自动",
        "手动节点"
      ]
    },
    {
      "name": "Netflix",
      "type": "select",
      "proxies": [
        "默认代理",
        "美国自动",
        "日本自动",
        "香港自动",
        "手动节点"
      ]
    },
    {
      "name": "Disney+",
      "type": "select",
      "proxies": [
        "默认代理",
        "美国自动",
        "日本自动",
        "香港自动",
        "手动节点"
      ]
    },
    {
      "name": "JAVDb",
      "type": "select",
      "proxies": [
        "默认代理",
        "美国自动",
        "日本自动",
        "香港自动",
        "手动节点"
      ]
    },
    {
      "name": "PikPak",
      "type": "select",
      "proxies": [
        "默认代理",
        "美国自动",
        "日本自动",
        "香港自动",
        "手动节点"
      ]
    }
  ]
};
const REGIONS = {
  AC: ["阿森松岛", "阿森松島", "Ascension Island"],
  AD: ["安道尔", "安道爾", "Andorra"],
  AE: ["阿拉伯联合酋长国", "阿拉伯聯合大公國", "United Arab Emirates"],
  AF: ["阿富汗", "Afghanistan"],
  AG: ["安提瓜和巴布达", "安地卡及巴布達", "Antigua & Barbuda"],
  AI: ["安圭拉", "安奎拉", "Anguilla"],
  AL: ["阿尔巴尼亚", "阿爾巴尼亞", "Albania"],
  AM: ["亚美尼亚", "亞美尼亞", "Armenia"],
  AN: ["库拉索", "庫拉索", "Curaçao"],
  AO: ["安哥拉", "Angola"],
  AQ: ["南极洲", "南極洲", "Antarctica"],
  AR: ["阿根廷", "Argentina"],
  AS: ["美属萨摩亚", "美屬薩摩亞", "American Samoa"],
  AT: ["奥地利", "奧地利", "Austria"],
  AU: ["澳大利亚", "澳洲", "Australia"],
  AW: ["阿鲁巴", "荷屬阿魯巴", "Aruba"],
  AX: ["奥兰群岛", "奧蘭群島", "Åland Islands"],
  AZ: ["阿塞拜疆", "亞塞拜然", "Azerbaijan"],
  BA: ["波斯尼亚和黑塞哥维那", "波士尼亞與赫塞哥維納", "Bosnia & Herzegovina"],
  BB: ["巴巴多斯", "巴貝多", "Barbados"],
  BD: ["孟加拉国", "孟加拉", "Bangladesh"],
  BE: ["比利时", "比利時", "Belgium"],
  BF: ["布基纳法索", "布吉納法索", "Burkina Faso"],
  BG: ["保加利亚", "保加利亞", "Bulgaria"],
  BH: ["巴林", "Bahrain"],
  BI: ["布隆迪", "蒲隆地", "Burundi"],
  BJ: ["贝宁", "貝南", "Benin"],
  BL: ["圣巴泰勒米", "聖巴瑟米", "St. Barthélemy"],
  BM: ["百慕大", "百慕達", "Bermuda"],
  BN: ["文莱", "汶萊", "Brunei"],
  BO: ["玻利维亚", "玻利維亞", "Bolivia"],
  BQ: ["荷属加勒比区", "荷蘭加勒比區", "Caribbean Netherlands"],
  BR: ["巴西", "Brazil"],
  BS: ["巴哈马", "巴哈馬", "Bahamas"],
  BT: ["不丹", "Bhutan"],
  BU: ["缅甸", "緬甸", "Myanmar (Burma)"],
  BV: ["布韦岛", "布威島", "Bouvet Island"],
  BW: ["博茨瓦纳", "波札那", "Botswana"],
  BY: ["白俄罗斯", "白俄羅斯", "Belarus"],
  BZ: ["伯利兹", "貝里斯", "Belize"],
  CA: ["加拿大", "Canada"],
  CC: ["科科斯（基林）群岛", "科克斯（基靈）群島", "Cocos (Keeling) Islands"],
  CD: ["刚果（金）", "剛果（金夏沙）", "Congo - Kinshasa"],
  CF: ["中非共和国", "中非共和國", "Central African Republic"],
  CG: ["刚果（布）", "剛果（布拉薩）", "Congo - Brazzaville"],
  CH: ["瑞士", "Switzerland"],
  CI: ["科特迪瓦", "象牙海岸", "Côte d’Ivoire"],
  CK: ["库克群岛", "庫克群島", "Cook Islands"],
  CL: ["智利", "Chile"],
  CM: ["喀麦隆", "喀麥隆", "Cameroon"],
  CN: ["中国", "中國", "China"],
  CO: ["哥伦比亚", "哥倫比亞", "Colombia"],
  CP: ["克利珀顿岛", "克里派頓島", "Clipperton Island"],
  CQ: ["萨克岛", "薩克島", "Sark"],
  CR: ["哥斯达黎加", "哥斯大黎加", "Costa Rica"],
  CS: ["塞尔维亚", "塞爾維亞", "Serbia"],
  CU: ["古巴", "Cuba"],
  CV: ["佛得角", "維德角", "Cape Verde"],
  CW: ["库拉索", "庫拉索", "Curaçao"],
  CX: ["圣诞岛", "聖誕島", "Christmas Island"],
  CY: ["塞浦路斯", "賽普勒斯", "Cyprus"],
  CZ: ["捷克", "Czechia"],
  DD: ["德国", "德國", "Germany"],
  DE: ["德国", "德國", "Germany"],
  DG: ["迪戈加西亚岛", "迪亞哥加西亞島", "Diego Garcia"],
  DJ: ["吉布提", "吉布地", "Djibouti"],
  DK: ["丹麦", "丹麥", "Denmark"],
  DM: ["多米尼克", "Dominica"],
  DO: ["多米尼加共和国", "多明尼加共和國", "Dominican Republic"],
  DY: ["贝宁", "貝南", "Benin"],
  DZ: ["阿尔及利亚", "阿爾及利亞", "Algeria"],
  EA: ["休达及梅利利亚", "休達與梅利利亞", "Ceuta & Melilla"],
  EC: ["厄瓜多尔", "厄瓜多", "Ecuador"],
  EE: ["爱沙尼亚", "愛沙尼亞", "Estonia"],
  EG: ["埃及", "Egypt"],
  EH: ["西撒哈拉", "Western Sahara"],
  ER: ["厄立特里亚", "厄利垂亞", "Eritrea"],
  ES: ["西班牙", "Spain"],
  ET: ["埃塞俄比亚", "衣索比亞", "Ethiopia"],
  FI: ["芬兰", "芬蘭", "Finland"],
  FJ: ["斐济", "斐濟", "Fiji"],
  FK: ["福克兰群岛", "福克蘭群島", "Falkland Islands"],
  FM: ["密克罗尼西亚", "密克羅尼西亞", "Micronesia"],
  FO: ["法罗群岛", "法羅群島", "Faroe Islands"],
  FR: ["法国", "法國", "France"],
  FX: ["法国", "法國", "France"],
  GA: ["加蓬", "加彭", "Gabon"],
  GB: ["英国", "英國", "United Kingdom"],
  GD: ["格林纳达", "格瑞那達", "Grenada"],
  GE: ["格鲁吉亚", "喬治亞", "Georgia"],
  GF: ["法属圭亚那", "法屬圭亞那", "French Guiana"],
  GG: ["根西岛", "根息", "Guernsey"],
  GH: ["加纳", "迦納", "Ghana"],
  GI: ["直布罗陀", "直布羅陀", "Gibraltar"],
  GL: ["格陵兰", "格陵蘭", "Greenland"],
  GM: ["冈比亚", "甘比亞", "Gambia"],
  GN: ["几内亚", "幾內亞", "Guinea"],
  GP: ["瓜德罗普", "瓜地洛普", "Guadeloupe"],
  GQ: ["赤道几内亚", "赤道幾內亞", "Equatorial Guinea"],
  GR: ["希腊", "希臘", "Greece"],
  GS: ["南乔治亚和南桑威奇群岛", "南喬治亞與南三明治群島", "South Georgia & South Sandwich Islands"],
  GT: ["危地马拉", "瓜地馬拉", "Guatemala"],
  GU: ["关岛", "關島", "Guam"],
  GW: ["几内亚比绍", "幾內亞比索", "Guinea-Bissau"],
  GY: ["圭亚那", "蓋亞那", "Guyana"],
  HK: ["香港", "中国香港特别行政区", "中國香港特別行政區", "Hong Kong SAR China"],
  HM: ["赫德岛和麦克唐纳群岛", "赫德島及麥唐納群島", "Heard & McDonald Islands"],
  HN: ["洪都拉斯", "宏都拉斯", "Honduras"],
  HR: ["克罗地亚", "克羅埃西亞", "Croatia"],
  HT: ["海地", "Haiti"],
  HU: ["匈牙利", "Hungary"],
  HV: ["布基纳法索", "布吉納法索", "Burkina Faso"],
  IC: ["加纳利群岛", "加那利群島", "Canary Islands"],
  ID: ["印度尼西亚", "印尼", "Indonesia"],
  IE: ["爱尔兰", "愛爾蘭", "Ireland"],
  IL: ["以色列", "Israel"],
  IM: ["马恩岛", "曼島", "Isle of Man"],
  IN: ["印度", "India"],
  IO: ["英属印度洋领地", "英屬印度洋領地", "British Indian Ocean Territory"],
  IQ: ["伊拉克", "Iraq"],
  IR: ["伊朗", "Iran"],
  IS: ["冰岛", "冰島", "Iceland"],
  IT: ["意大利", "義大利", "Italy"],
  JE: ["泽西岛", "澤西島", "Jersey"],
  JM: ["牙买加", "牙買加", "Jamaica"],
  JO: ["约旦", "約旦", "Jordan"],
  JP: ["日本", "Japan"],
  KE: ["肯尼亚", "肯亞", "Kenya"],
  KG: ["吉尔吉斯斯坦", "吉爾吉斯", "Kyrgyzstan"],
  KH: ["柬埔寨", "Cambodia"],
  KI: ["基里巴斯", "吉里巴斯", "Kiribati"],
  KM: ["科摩罗", "葛摩", "Comoros"],
  KN: ["圣基茨和尼维斯", "聖克里斯多福及尼維斯", "St. Kitts & Nevis"],
  KP: ["朝鲜", "北韓", "North Korea"],
  KR: ["韩国", "南韓", "South Korea"],
  KW: ["科威特", "Kuwait"],
  KY: ["开曼群岛", "開曼群島", "Cayman Islands"],
  KZ: ["哈萨克斯坦", "哈薩克", "Kazakhstan"],
  LA: ["老挝", "寮國", "Laos"],
  LB: ["黎巴嫩", "Lebanon"],
  LC: ["圣卢西亚", "聖露西亞", "St. Lucia"],
  LI: ["列支敦士登", "列支敦斯登", "Liechtenstein"],
  LK: ["斯里兰卡", "斯里蘭卡", "Sri Lanka"],
  LR: ["利比里亚", "賴比瑞亞", "Liberia"],
  LS: ["莱索托", "賴索托", "Lesotho"],
  LT: ["立陶宛", "Lithuania"],
  LU: ["卢森堡", "盧森堡", "Luxembourg"],
  LV: ["拉脱维亚", "拉脫維亞", "Latvia"],
  LY: ["利比亚", "利比亞", "Libya"],
  MA: ["摩洛哥", "Morocco"],
  MC: ["摩纳哥", "摩納哥", "Monaco"],
  MD: ["摩尔多瓦", "摩爾多瓦", "Moldova"],
  ME: ["黑山", "蒙特內哥羅", "Montenegro"],
  MF: ["法属圣马丁", "法屬聖馬丁", "St. Martin"],
  MG: ["马达加斯加", "馬達加斯加", "Madagascar"],
  MH: ["马绍尔群岛", "馬紹爾群島", "Marshall Islands"],
  MK: ["北马其顿", "北馬其頓", "North Macedonia"],
  ML: ["马里", "馬利", "Mali"],
  MM: ["缅甸", "緬甸", "Myanmar (Burma)"],
  MN: ["蒙古", "Mongolia"],
  MO: ["澳门", "中国澳门特别行政区", "中國澳門特別行政區", "Macao SAR China"],
  MP: ["北马里亚纳群岛", "北馬利安納群島", "Northern Mariana Islands"],
  MQ: ["马提尼克", "馬丁尼克", "Martinique"],
  MR: ["毛里塔尼亚", "茅利塔尼亞", "Mauritania"],
  MS: ["蒙特塞拉特", "蒙哲臘", "Montserrat"],
  MT: ["马耳他", "馬爾他", "Malta"],
  MU: ["毛里求斯", "模里西斯", "Mauritius"],
  MV: ["马尔代夫", "馬爾地夫", "Maldives"],
  MW: ["马拉维", "馬拉威", "Malawi"],
  MX: ["墨西哥", "Mexico"],
  MY: ["马来西亚", "馬來西亞", "Malaysia"],
  MZ: ["莫桑比克", "莫三比克", "Mozambique"],
  NA: ["纳米比亚", "納米比亞", "Namibia"],
  NC: ["新喀里多尼亚", "新喀里多尼亞", "New Caledonia"],
  NE: ["尼日尔", "尼日", "Niger"],
  NF: ["诺福克岛", "諾福克島", "Norfolk Island"],
  NG: ["尼日利亚", "奈及利亞", "Nigeria"],
  NH: ["瓦努阿图", "萬那杜", "Vanuatu"],
  NI: ["尼加拉瓜", "Nicaragua"],
  NL: ["荷兰", "荷蘭", "Netherlands"],
  NO: ["挪威", "Norway"],
  NP: ["尼泊尔", "尼泊爾", "Nepal"],
  NR: ["瑙鲁", "諾魯", "Nauru"],
  NU: ["纽埃", "紐埃島", "Niue"],
  NZ: ["新西兰", "紐西蘭", "New Zealand"],
  OM: ["阿曼", "Oman"],
  PA: ["巴拿马", "巴拿馬", "Panama"],
  PE: ["秘鲁", "秘魯", "Peru"],
  PF: ["法属波利尼西亚", "法屬玻里尼西亞", "French Polynesia"],
  PG: ["巴布亚新几内亚", "巴布亞紐幾內亞", "Papua New Guinea"],
  PH: ["菲律宾", "菲律賓", "Philippines"],
  PK: ["巴基斯坦", "Pakistan"],
  PL: ["波兰", "波蘭", "Poland"],
  PM: ["圣皮埃尔和密克隆群岛", "聖皮埃與密克隆群島", "St. Pierre & Miquelon"],
  PN: ["皮特凯恩群岛", "皮特肯群島", "Pitcairn Islands"],
  PR: ["波多黎各", "Puerto Rico"],
  PS: ["巴勒斯坦领土", "巴勒斯坦自治區", "Palestinian Territories"],
  PT: ["葡萄牙", "Portugal"],
  PW: ["帕劳", "帛琉", "Palau"],
  PY: ["巴拉圭", "Paraguay"],
  QA: ["卡塔尔", "卡達", "Qatar"],
  RE: ["留尼汪", "留尼旺", "Réunion"],
  RH: ["津巴布韦", "辛巴威", "Zimbabwe"],
  RO: ["罗马尼亚", "羅馬尼亞", "Romania"],
  RS: ["塞尔维亚", "塞爾維亞", "Serbia"],
  RU: ["俄罗斯", "俄羅斯", "Russia"],
  RW: ["卢旺达", "盧安達", "Rwanda"],
  SA: ["沙特阿拉伯", "沙烏地阿拉伯", "Saudi Arabia"],
  SB: ["所罗门群岛", "索羅門群島", "Solomon Islands"],
  SC: ["塞舌尔", "塞席爾", "Seychelles"],
  SD: ["苏丹", "蘇丹", "Sudan"],
  SE: ["瑞典", "Sweden"],
  SG: ["新加坡", "Singapore"],
  SH: ["圣赫勒拿", "聖赫勒拿島", "St. Helena"],
  SI: ["斯洛文尼亚", "斯洛維尼亞", "Slovenia"],
  SJ: ["斯瓦尔巴和扬马延", "挪威屬斯瓦巴及尖棉", "Svalbard & Jan Mayen"],
  SK: ["斯洛伐克", "Slovakia"],
  SL: ["塞拉利昂", "獅子山", "Sierra Leone"],
  SM: ["圣马力诺", "聖馬利諾", "San Marino"],
  SN: ["塞内加尔", "塞內加爾", "Senegal"],
  SO: ["索马里", "索馬利亞", "Somalia"],
  SR: ["苏里南", "蘇利南", "Suriname"],
  SS: ["南苏丹", "南蘇丹", "South Sudan"],
  ST: ["圣多美和普林西比", "聖多美普林西比", "São Tomé & Príncipe"],
  SU: ["俄罗斯", "俄羅斯", "Russia"],
  SV: ["萨尔瓦多", "薩爾瓦多", "El Salvador"],
  SX: ["荷属圣马丁", "荷屬聖馬丁", "Sint Maarten"],
  SY: ["叙利亚", "敘利亞", "Syria"],
  SZ: ["斯威士兰", "史瓦帝尼", "Eswatini"],
  TA: ["特里斯坦-达库尼亚群岛", "特里斯坦達庫尼亞群島", "Tristan da Cunha"],
  TC: ["特克斯和凯科斯群岛", "土克斯及開科斯群島", "Turks & Caicos Islands"],
  TD: ["乍得", "查德", "Chad"],
  TF: ["法属南部领地", "法屬南部屬地", "French Southern Territories"],
  TG: ["多哥", "Togo"],
  TH: ["泰国", "泰國", "Thailand"],
  TJ: ["塔吉克斯坦", "塔吉克", "Tajikistan"],
  TK: ["托克劳", "托克勞群島", "Tokelau"],
  TL: ["东帝汶", "東帝汶", "Timor-Leste"],
  TM: ["土库曼斯坦", "土庫曼", "Turkmenistan"],
  TN: ["突尼斯", "突尼西亞", "Tunisia"],
  TO: ["汤加", "東加", "Tonga"],
  TP: ["东帝汶", "東帝汶", "Timor-Leste"],
  TR: ["土耳其", "Türkiye"],
  TT: ["特立尼达和多巴哥", "千里達及托巴哥", "Trinidad & Tobago"],
  TV: ["图瓦卢", "吐瓦魯", "Tuvalu"],
  TW: ["台湾", "台灣", "Taiwan"],
  TZ: ["坦桑尼亚", "坦尚尼亞", "Tanzania"],
  UA: ["乌克兰", "烏克蘭", "Ukraine"],
  UG: ["乌干达", "烏干達", "Uganda"],
  UK: ["英国", "英國", "United Kingdom"],
  UM: ["美国本土外小岛屿", "美國本土外小島嶼", "U.S. Outlying Islands"],
  US: ["美国", "美國", "United States"],
  UY: ["乌拉圭", "烏拉圭", "Uruguay"],
  UZ: ["乌兹别克斯坦", "烏茲別克", "Uzbekistan"],
  VA: ["梵蒂冈", "梵蒂岡", "Vatican City"],
  VC: ["圣文森特和格林纳丁斯", "聖文森及格瑞那丁", "St. Vincent & Grenadines"],
  VD: ["越南", "Vietnam"],
  VE: ["委内瑞拉", "委內瑞拉", "Venezuela"],
  VG: ["英属维尔京群岛", "英屬維京群島", "British Virgin Islands"],
  VI: ["美属维尔京群岛", "美屬維京群島", "U.S. Virgin Islands"],
  VN: ["越南", "Vietnam"],
  VU: ["瓦努阿图", "萬那杜", "Vanuatu"],
  WF: ["瓦利斯和富图纳", "瓦利斯群島和富圖那群島", "Wallis & Futuna"],
  WS: ["萨摩亚", "薩摩亞", "Samoa"],
  XK: ["科索沃", "Kosovo"],
  YD: ["也门", "葉門", "Yemen"],
  YE: ["也门", "葉門", "Yemen"],
  YT: ["马约特", "馬約特島", "Mayotte"],
  YU: ["塞尔维亚", "塞爾維亞", "Serbia"],
  ZA: ["南非", "South Africa"],
  ZM: ["赞比亚", "尚比亞", "Zambia"],
  ZR: ["刚果（金）", "剛果（金夏沙）", "Congo - Kinshasa"],
  ZW: ["津巴布韦", "辛巴威", "Zimbabwe"]
};

const PRESET_REGIONAL_GROUPS = new Set(["香港自动", "日本自动", "美国自动"]);
const BUILTIN_OUTBOUNDS = new Set(["DIRECT", "REJECT", "REJECT-DROP", "PASS", "COMPATIBLE", "GLOBAL"]);

const REGION_ALIASES = {
  AE: ["阿联酋", "阿聯酋", "迪拜", "杜拜", "Dubai", "UAE"],
  AR: ["布宜诺斯艾利斯", "Buenos Aires"],
  AT: ["维也纳", "維也納", "Vienna"],
  AU: ["澳洲", "悉尼", "雪梨", "墨尔本", "墨爾本", "Sydney", "Melbourne", "Australia"],
  BR: ["圣保罗", "聖保羅", "Sao Paulo", "São Paulo"],
  CA: ["加拿大", "多伦多", "多倫多", "温哥华", "溫哥華", "蒙特利尔", "Toronto", "Vancouver", "Montreal"],
  CH: ["苏黎世", "蘇黎世", "Zurich", "Zürich"],
  CN: ["中国大陆", "中國大陸", "中国内地", "中國內地"],
  CZ: ["捷克共和国", "捷克共和國", "布拉格", "Czech Republic", "Prague"],
  DE: ["法兰克福", "法蘭克福", "柏林", "Frankfurt", "Berlin"],
  DK: ["哥本哈根", "Copenhagen"],
  ES: ["马德里", "馬德里", "Madrid", "Barcelona"],
  FI: ["赫尔辛基", "赫爾辛基", "Helsinki"],
  FR: ["巴黎", "Paris"],
  GB: ["英国", "英國", "伦敦", "倫敦", "London", "Great Britain", "United Kingdom"],
  HK: ["中国香港", "中國香港", "Hong Kong SAR China", "Hong Kong"],
  ID: ["印尼", "雅加达", "雅加達", "Jakarta"],
  IE: ["都柏林", "Dublin"],
  IN: ["孟买", "孟買", "新德里", "Mumbai", "New Delhi"],
  IT: ["米兰", "米蘭", "Milan", "Rome"],
  JP: ["东京", "東京", "大阪", "名古屋", "埼玉", "札幌", "Tokyo", "Osaka", "Nagoya"],
  KR: ["南韩", "南韓", "首尔", "首爾", "仁川", "Seoul", "Incheon", "South Korea"],
  MO: ["中国澳门", "中國澳門", "Macau", "Macao", "Macao SAR China"],
  MX: ["墨西哥城", "Mexico City"],
  MY: ["大马", "大馬", "吉隆坡", "Kuala Lumpur"],
  NL: ["阿姆斯特丹", "Amsterdam"],
  NO: ["奥斯陆", "奧斯陸", "Oslo"],
  NZ: ["奥克兰", "奧克蘭", "Auckland"],
  PH: ["马尼拉", "馬尼拉", "Manila"],
  PL: ["华沙", "華沙", "Warsaw"],
  RU: ["莫斯科", "Moscow"],
  SE: ["斯德哥尔摩", "斯德哥爾摩", "Stockholm"],
  SG: ["狮城", "獅城", "星加坡", "Singapore"],
  TH: ["曼谷", "Bangkok"],
  TR: ["伊斯坦布尔", "伊斯坦布爾", "Istanbul", "Turkey"],
  TW: ["台湾", "臺灣", "台灣", "中国台湾", "中國臺灣", "中國台灣", "台北", "臺北", "Taipei", "Taiwan Province of China"],
  UA: ["基辅", "基輔", "Kyiv"],
  US: ["美国", "美國", "洛杉矶", "洛杉磯", "旧金山", "舊金山", "圣何塞", "聖荷西", "西雅图", "西雅圖",
    "纽约", "紐約", "达拉斯", "達拉斯", "芝加哥", "洛城", "硅谷", "矽谷", "United States of America",
    "Los Angeles", "San Francisco", "San Jose", "Seattle", "New York", "Dallas", "Chicago"],
  VN: ["胡志明", "河内", "河內", "Ho Chi Minh", "Hanoi"],
  ZA: ["约翰内斯堡", "約翰內斯堡", "Johannesburg"],
};

const REGION_CODES = {
  AE: "AE", AR: "AR", AT: "AT", AU: "AU", AUS: "AU", BNE: "AU", MEL: "AU", SYD: "AU",
  BR: "BR", CA: "CA", CAN: "CA", YVR: "CA", YYZ: "CA", CH: "CH", CN: "CN", CZ: "CZ",
  DE: "DE", DEU: "DE", FRA: "DE", DK: "DK", ES: "ES", FI: "FI", FR: "FR", CDG: "FR",
  GB: "GB", UK: "GB", GBR: "GB", LHR: "GB", HK: "HK", HKG: "HK",
  ID: "ID", IE: "IE", IN: "IN", IT: "IT",
  JP: "JP", JPN: "JP", NRT: "JP", HND: "JP", KIX: "JP",
  KR: "KR", KOR: "KR", ICN: "KR", MO: "MO", MAC: "MO", MX: "MX", MY: "MY",
  NL: "NL", NLD: "NL", AMS: "NL", NO: "NO", NZ: "NZ", PH: "PH", PL: "PL",
  RU: "RU", SE: "SE", SG: "SG", SGP: "SG", SIN: "SG", TH: "TH", TR: "TR",
  TW: "TW", TWN: "TW", TPE: "TW", UA: "UA", US: "US", USA: "US", LAX: "US",
  SFO: "US", SJC: "US", SEA: "US", NYC: "US", IAD: "US", DFW: "US", VN: "VN", ZA: "ZA",
};

function escapeRegex(text) {
  return text.replace(/[\\^$.*+?()\[\]{}|]/g, "\\$&");
}

function buildNamePattern(names) {
  return [...names.keys()].sort((left, right) => right.length - left.length)
    .map(escapeRegex).join("|");
}

function createRegionMatcher() {
  const ideographicNames = new Map();
  const latinNames = new Map();
  for (const [code, officialNames] of Object.entries(REGIONS)) {
    const aliases = officialNames.concat(REGION_ALIASES[code] || []);
    for (const alias of aliases) {
      const label = alias.normalize("NFKC").toLowerCase();
      const names = /[\u3400-\u9fff]/u.test(label) ? ideographicNames : latinNames;
      const previous = names.get(label);
      // GB/UK 和 DE/DD 等同名代码共用一个地区组。
      if (previous === undefined) names.set(label, code);
      else if (previous && REGIONS[previous][0] !== officialNames[0]) names.set(label, null);
    }
  }
  const ideographicPattern = new RegExp(buildNamePattern(ideographicNames), "gu");
  const latinPattern = new RegExp("(?:^|[^a-z0-9])(" + buildNamePattern(latinNames) + ")(?=$|[^a-z])", "gu");

  return function identifyRegion(name) {
    const normalized = name.normalize("NFKC");
    const flags = new Set();
    for (const flag of normalized.matchAll(/[\u{1F1E6}-\u{1F1FF}]{2}/gu)) {
      const code = Array.from(flag[0], (letter) =>
        String.fromCharCode(letter.codePointAt(0) - 0x1F1E6 + 65)
      ).join("");
      if (REGIONS[code]) flags.add(code);
    }
    if (flags.size) return flags.size === 1 ? [...flags][0] : null;

    const explicitNames = new Set();
    const lower = normalized.toLowerCase();
    for (const match of lower.matchAll(ideographicPattern)) {
      explicitNames.add(ideographicNames.get(match[0]));
    }
    for (const match of lower.matchAll(latinPattern)) {
      explicitNames.add(latinNames.get(match[1]));
    }
    if (explicitNames.size) return explicitNames.size === 1 ? [...explicitNames][0] : null;

    const shortCodes = new Set();
    for (const match of normalized.matchAll(/(?:^|[^a-zA-Z0-9])([a-zA-Z]{2,3})(?:[-_ ]?(\d+))?(?=$|[^a-zA-Z0-9])/g)) {
      const upper = match[1].toUpperCase();
      if (upper !== match[1] && !match[2]) continue;
      if (upper === "CN" && match[2] === "2") continue;
      const numberedRegion = upper.length === 2 && match[2] && upper !== "AI" && REGIONS[upper] ? upper : null;
      const code = REGION_CODES[upper] || numberedRegion;
      if (code) shortCodes.add(code);
    }
    return shortCodes.size === 1 ? [...shortCodes][0] : null;
  };
}

function prepareNodes(sourceNodes, reservedNames) {
  const sourceNames = new Set(sourceNodes.map((node) => node.name));
  if (sourceNames.size !== sourceNodes.length) {
    throw new Error("机场订阅内有重名节点，无法为这些节点建立唯一的策略引用。");
  }
  const occupied = new Set([...sourceNames, ...reservedNames]);
  const renamed = new Map();
  for (const name of sourceNames) {
    if (!reservedNames.has(name)) continue;
    const base = "节点 · " + name;
    let alias = base;
    for (let suffix = 2; occupied.has(alias); suffix++) {
      alias = base + " (" + suffix + ")";
    }
    occupied.add(alias);
    renamed.set(name, alias);
  }
  const proxies = sourceNodes.map((node) => {
    const prepared = { ...node, name: renamed.get(node.name) || node.name };
    const dialer = node["dialer-proxy"];
    if (typeof dialer === "string" && dialer && !BUILTIN_OUTBOUNDS.has(dialer)) {
      if (!sourceNames.has(dialer)) {
        throw new Error("节点「" + node.name + "」引用了机场的拨号组「" + dialer + "」。请使用可独立工作的节点订阅。");
      }
      prepared["dialer-proxy"] = renamed.get(dialer) || dialer;
    }
    return prepared;
  });
  return { proxies, renamed };
}

function main(config) {
  const sourceNodes = config && Array.isArray(config.proxies) ? config.proxies : [];
  if (!sourceNodes.length) {
    throw new Error("请用 FlClash URL 导入直接提供 proxies 节点列表的 Clash/Mihomo 订阅。");
  }
  const { selectable, effective } = filterAirportNodes(sourceNodes);
  if (!selectable.length) {
    throw new Error("筛选后没有可用节点，请核对订阅节点或脚本的排除名单。");
  }

  const identifyRegion = createRegionMatcher();
  const membersByLabel = new Map();
  const unclassified = [];
  for (const node of selectable) {
    const code = identifyRegion(node.name);
    if (!code) {
      unclassified.push(node.name);
      continue;
    }
    const label = REGIONS[code][0] + "自动测速";
    const members = membersByLabel.get(label) || [];
    members.push(node.name);
    membersByLabel.set(label, members);
  }

  const countryLabels = [...membersByLabel.keys()].sort();
  const playRegions = countryLabels.map((label) => ({
    name: label.replace(/自动测速$/, ""),
    autoLabel: label,
    members: membersByLabel.get(label),
  }));
  if (unclassified.length) {
    playRegions.push({ name: "未识别地区", members: unclassified });
  }
  const ownGroups = POLICY["proxy-groups"];
  const reservedNames = new Set([
    ...BUILTIN_OUTBOUNDS,
    ...ownGroups.map((group) => group.name),
    ...countryLabels,
    ...playRegions.map((region) => region.name),
  ]);
  const { proxies, renamed } = prepareNodes(effective, reservedNames);
  const nodeNames = selectable.map((node) => renamed.get(node.name) || node.name);
  const auto = ownGroups.find((group) => group.name === "全局自动测速");
  const countryGroups = countryLabels.map((label) => ({
    ...auto, name: label, proxies: membersByLabel.get(label).map((name) => renamed.get(name) || name),
  }));
  const playGroups = playRegions.map(({ name, autoLabel, members }) => {
    const options = members.map((member) => renamed.get(member) || member);
    if (autoLabel) options.unshift(autoLabel);
    return { name, type: "select", proxies: options };
  });

  const groups = ownGroups.map((group) => {
    if (group.name === "默认代理") {
      return {
        ...group,
        proxies: [auto.name, ...countryLabels, "手动节点"],
      };
    }
    if (group.name === auto.name || group.name === "手动节点") {
      return { ...group, proxies: nodeNames };
    }
    if (group.name === "Google Play") {
      return { ...group, proxies: [...group.proxies, ...playGroups.map((item) => item.name)] };
    }
    const options = group.proxies.flatMap((target) => PRESET_REGIONAL_GROUPS.has(target) ? countryLabels : [target]);
    return { ...group, proxies: [...new Set(options)] };
  });
  const { "group-icons": icons, ...configBase } = POLICY;
  const decorated = [...groups, ...countryGroups, ...playGroups].map((group) => {
    const icon = icons[group.name] || icons[group.name + "自动测速"];
    return icon ? { ...group, icon } : group;
  });
  return { ...configBase, proxies, "proxy-groups": decorated };
}
