#!/usr/bin/env python3
"""Fetch freeSub clash.yaml; proxy names keep only the Chinese country name + number."""
import re
import urllib.request

UPSTREAM = "https://raw.githubusercontent.com/Ruk1ng001/freeSub/main/clash.yaml"

NAMES = {
    "HK": "香港", "TW": "台湾", "MO": "澳门", "CN": "中国", "JP": "日本", "KR": "韩国",
    "SG": "新加坡", "MY": "马来西亚", "TH": "泰国", "VN": "越南", "PH": "菲律宾", "ID": "印尼",
    "IN": "印度", "PK": "巴基斯坦", "BD": "孟加拉国", "LK": "斯里兰卡", "NP": "尼泊尔", "MM": "缅甸",
    "KH": "柬埔寨", "LA": "老挝", "MN": "蒙古", "KZ": "哈萨克斯坦", "UZ": "乌兹别克斯坦",
    "AE": "阿联酋", "SA": "沙特阿拉伯", "QA": "卡塔尔", "IL": "以色列", "TR": "土耳其", "IR": "伊朗", "IQ": "伊拉克",
    "GB": "英国", "DE": "德国", "FR": "法国", "NL": "荷兰", "BE": "比利时", "LU": "卢森堡",
    "CH": "瑞士", "AT": "奥地利", "IT": "意大利", "ES": "西班牙", "PT": "葡萄牙", "IE": "爱尔兰",
    "DK": "丹麦", "SE": "瑞典", "NO": "挪威", "FI": "芬兰", "IS": "冰岛", "PL": "波兰",
    "CZ": "捷克", "SK": "斯洛伐克", "HU": "匈牙利", "RO": "罗马尼亚", "BG": "保加利亚", "HR": "克罗地亚",
    "RS": "塞尔维亚", "BA": "波黑", "AL": "阿尔巴尼亚", "GR": "希腊", "EE": "爱沙尼亚", "LV": "拉脱维亚",
    "LT": "立陶宛", "UA": "乌克兰", "RU": "俄罗斯", "BY": "白俄罗斯", "MD": "摩尔多瓦", "MT": "马耳他", "CY": "塞浦路斯",
    "US": "美国", "CA": "加拿大", "MX": "墨西哥", "BR": "巴西", "AR": "阿根廷", "CL": "智利",
    "CO": "哥伦比亚", "PE": "秘鲁", "EC": "厄瓜多尔", "VE": "委内瑞拉", "PA": "巴拿马", "CR": "哥斯达黎加",
    "AU": "澳大利亚", "NZ": "新西兰", "ZA": "南非", "EG": "埃及", "NG": "尼日利亚", "KE": "肯尼亚", "MA": "摩洛哥",
}

FLAG_RE = re.compile(r"[\U0001F1E6-\U0001F1FF]{2}")
# Upstream YAML stores flags as literal \U0001F1xx escape text, not emoji.
ESCAPE_RE = re.compile(r"\\U0001F1([E-F][0-9A-F])\\U0001F1([E-F][0-9A-F])")

def replace_escape(match):
    code = "".join(chr(int(g, 16) - 0xE6 + 65) for g in match.groups())
    return NAMES.get(code, code)

def replace_flag(match):
    code = "".join(chr(ord(c) - 0x1F1E6 + 65) for c in match.group(0))
    return NAMES.get(code, code)

def rename_proxies(text):
    """Keep only the Chinese country name in each proxy name.

    e.g. A\\U0001F7E2台湾res[...]..._dokng.com_e811e61f -> 台湾1
    The trailing number keeps same-country proxies distinct (and avoids
    clashing with proxy-group names like 香港/美国). Group references to
    the old quoted name are rewritten to the new name too.
    """
    start = text.find("\nproxies:")
    if start == -1:
        start = 0 if text.startswith("proxies:") else -1
    end = text.find("\nproxy-groups:", start) if start != -1 else -1
    if start == -1 or end == -1:
        return text
    names = re.findall(r'(?m)^[ \t]*(?:-[ \t]+)?name:[ \t]*"([^"]+)"', text[start:end])
    counts = {}
    mapping = {}
    for old in names:
        if old in mapping:
            continue
        m = re.search(r"[\u4e00-\u9fff]+", old)
        country = m.group(0) if m else "未知"
        counts[country] = counts.get(country, 0) + 1
        mapping[old] = f"{country}{counts[country]}"
    for old, new in mapping.items():
        text = text.replace(f'"{old}"', f'"{new}"')
    return text

def transform(text):
    text = ESCAPE_RE.sub(replace_escape, text)
    text = text.replace("\\U0001F3F3\uFE0F", "未知").replace("\\U0001F3F3", "未知")
    text = FLAG_RE.sub(replace_flag, text)
    text = text.replace("🏳️", "未知").replace("🏳", "未知")
    text = rename_proxies(text)
    return text

def main():
    req = urllib.request.Request(UPSTREAM, headers={"User-Agent": "freeSub-cn-updater"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        text = resp.read().decode("utf-8")
    out = transform(text)
    assert "proxies:" in out, "upstream content unexpected"
    with open("clash.yaml", "w", encoding="utf-8") as f:
        f.write(out)
    print("written clash.yaml", len(out))

if __name__ == "__main__":
    main()
