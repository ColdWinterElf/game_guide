import requests
import re
import json
import time
from bs4 import BeautifulSoup
import warnings
warnings.filterwarnings('ignore', category=requests.packages.urllib3.exceptions.InsecureRequestWarning)

BASE_URLS = {
    "fandom": "https://sonsoftheforest.wiki.gg/wiki/Console_Commands",
    "japanese_wiki": "https://w.atwiki.jp/sonsoftheforest/?page=%E3%82%B3%E3%83%B3%E3%82%BD%E3%83%BC%E3%83%AB%E3%82%B3%E3%83%9E%E3%83%B3%E3%83%89",
    "ali213": "https://3g.ali213.net/gl/html/1034579.html",
    "rbk": "https://rbkgames.com/games/sons-of-the-forest/article/vse-konsolnye-komandy-i-chity-v-sons-of-the-forest/",
    "xmodhub": "https://www.xmodhub.com/info/ru/xmod-blog-ru/ru-sons-of-the-forest-console-commands-list/"
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1"
}

KNOWN_COMMANDS = [
    'godmode on', 'godmode off',
    'buildermode on', 'buildermode off',
    'speedyrun on', 'speedyrun off',
    'superjump on', 'superjump off',
    'loghack on', 'loghack off',
    'instantbookbuild on', 'instantbookbuild off',
    'buildhack on', 'buildhack off',
    'cavelight on', 'cavelight off',
    'freecamera on', 'freecamera off',
    'showhud on', 'showhud off',
    'showui on', 'showui off',
    'aipause on', 'aipause off',
    'aighostplayer on', 'aighostplayer off',
    'aidummy on',
    'locktimeofday on', 'locktimeofday night', 'locktimeofday morning',
    'regenhealth', 'buffstats',
    'addallitems', 'removeallitems', 'addallstoryitems',
    'treescutall', 'removedead', 'save',
    'additem', 'spawnitem',
    'addcharacter', 'addcharacter cannibal', 'addcharacter mutant', 'addcharacter robby',
    'addprefab', 'addprefab golfcart 1', 'addprefab knightv 1',
    'setstrengthlevel', 'settimeofday', 'timescale', 'killradius', 'clearbushradius',
    'season', 'season spring', 'season summer', 'season autumn', 'season winter',
    'forcerain', 'forcerain heavy', 'forcerain off', 'forcerain sunny', 'forcerainheavy',
    'virginiasentiment', 'enemies on', 'enemies off',
    'addvirginia',
    'gotocoords', 'gotoxyz', 'goto', 'gotovillage',
    'togglego waterlevelsensor', 'togglego cresocean',
    'creepyvillage', 'aishowhealth on', 'aishowstats on'
]

def fetch_page(url, timeout=30):
    try:
        session = requests.Session()
        session.verify = False
        session.trust_env = False
        session.headers.update(HEADERS)
        response = session.get(url, timeout=timeout)
        response.raise_for_status()
        response.encoding = response.apparent_encoding
        return response.text
    except requests.exceptions.RequestException as e:
        print(f"❌ 获取页面失败 {url}: {e}")
        return None

def clean_command(cmd):
    cmd = cmd.strip().lower()
    cmd = re.sub(r'[—–—]', '', cmd)
    cmd = re.sub(r'\[\w+\.\.\w+\]', '[名称]', cmd)
    cmd = re.sub(r'\[\w+\]', '[参数]', cmd)
    cmd = re.sub(r'\[\d+\-\d+\]', '[数值]', cmd)
    cmd = re.sub(r'\[число\]', '[数值]', cmd)
    cmd = re.sub(r'\[номер.*\]', '[参数]', cmd)
    cmd = re.sub(r'\[название.*\]', '[名称]', cmd)
    cmd = re.sub(r'\([^)]*\)', '', cmd)
    cmd = re.sub(r'\s+', ' ', cmd)
    return cmd.strip()

def extract_commands(html):
    commands = []
    patterns = [
        r'\b(godmode|buildermode|speedyrun|superjump|loghack|instantbookbuild|buildhack|cavelight|freecamera|showhud|showui|aipause|aighostplayer|aidummy|locktimeofday)\s+(on|off|morning|night)\b',
        r'\b(regenhealth|buffstats|addallitems|removeallitems|addallstoryitems|treescutall|removedead|save|creepyvillage|aishowhealth|aishowstats)\b',
        r'\b(additem|spawnitem)\s+\[?[\w\s\-\]]+\]?',
        r'\b(addcharacter)\s+\w+',
        r'\b(addprefab)\s+\w+\s+\d+',
        r'\b(setstrengthlevel|settimeofday|timescale|killradius|clearbushradius)\s+\[?\d*[\-\d]*\]?',
        r'\b(season|forcerain|virginiasentiment|enemies)\s+\w+',
        r'\b(addvirginia)\s+\d*',
        r'\b(gotocoords|gotoxyz|goto|gotovillage)\s+\S+',
        r'\b(togglego)\s+\w+'
    ]
    for pattern in patterns:
        matches = re.findall(pattern, html, re.IGNORECASE)
        for match in matches:
            if isinstance(match, tuple):
                cmd = " ".join(match).strip()
            else:
                cmd = match.strip()
            cmd = clean_command(cmd)
            if cmd and len(cmd) < 60:
                commands.append(cmd)
    return commands

def parse_ali213(html):
    commands = []
    soup = BeautifulSoup(html, 'html.parser')
    for p in soup.find_all('p'):
        text = p.get_text()
        for part in text.split('。'):
            if '：' in part or ':' in part:
                cmd_part = part.split('：')[0].split(':')[0].strip()
                clean = clean_command(cmd_part)
                if clean and any(c.isalpha() for c in clean):
                    commands.append(clean)
    return commands

def parse_japanese_wiki(html):
    commands = []
    soup = BeautifulSoup(html, 'html.parser')
    for td in soup.find_all('td'):
        text = td.get_text()
        match = re.search(r'(\w+)\s*\[', text)
        if match:
            commands.append(match.group(1).lower())
        elif re.match(r'^\w+\s+(on|off)$', text.lower()):
            commands.append(text.lower().strip())
    return commands

def parse_fandom(html):
    commands = []
    soup = BeautifulSoup(html, 'html.parser')
    for code in soup.find_all('code'):
        text = code.get_text().strip()
        if text and len(text) < 60 and text[0].isalpha():
            commands.append(text.lower())
    for pre in soup.find_all('pre'):
        for line in pre.get_text().split('\n'):
            line = line.strip()
            if line and len(line) < 60 and line[0].isalpha():
                commands.append(line.lower())
    return commands

def parse_rbk(html):
    commands = []
    soup = BeautifulSoup(html, 'html.parser')
    for li in soup.find_all('li'):
        text = li.get_text()
        match = re.search(r'(\w+\s+(?:on|off|morning|night)|[\w_]+\s+\S+)', text)
        if match:
            cmd = clean_command(match.group(1))
            commands.append(cmd)
    return commands

def parse_xmodhub(html):
    commands = []
    soup = BeautifulSoup(html, 'html.parser')
    for li in soup.find_all('li'):
        text = li.get_text()
        match = re.search(r'(\w+\s+(?:on|off)|[\w_]+)', text)
        if match:
            cmd = clean_command(match.group(1))
            commands.append(cmd)
    return commands

def load_existing_commands():
    commands = []
    try:
        with open('森林之子.md', 'r', encoding='utf-8') as f:
            content = f.read()
        for line in content.split('\n'):
            if '：' in line or ':' in line:
                cmd_part = line.split('：')[0].split(':')[0].strip()
                clean = clean_command(cmd_part)
                if clean and any(c.isalpha() for c in clean) and len(clean) < 60:
                    commands.append(clean)
    except FileNotFoundError:
        pass
    return commands

def verify_commands(fetched_commands, existing_commands):
    verified = []
    in_both = []
    only_fetched = []
    only_existing = []
    
    fetched_set = set(fetched_commands)
    existing_set = set(existing_commands)
    
    for cmd in KNOWN_COMMANDS:
        if cmd in fetched_set or cmd in existing_set:
            verified.append(cmd)
    
    for cmd in fetched_set:
        if cmd in existing_set:
            in_both.append(cmd)
        else:
            only_fetched.append(cmd)
    
    for cmd in existing_set:
        if cmd not in fetched_set:
            only_existing.append(cmd)
    
    return {
        'verified': verified,
        'in_both': in_both,
        'only_fetched': only_fetched,
        'only_existing': only_existing
    }

def main():
    all_commands = {}
    existing_commands = load_existing_commands()
    
    print("开始抓取各网站的控制台命令...")
    
    for site_name, url in BASE_URLS.items():
        print(f"\n🌐 正在抓取: {site_name}")
        html = fetch_page(url)
        if not html:
            continue
        
        time.sleep(1)
        
        site_commands = []
        
        if site_name == 'ali213':
            site_commands = parse_ali213(html)
        elif site_name == 'japanese_wiki':
            site_commands = parse_japanese_wiki(html)
        elif site_name == 'fandom':
            site_commands = parse_fandom(html)
        elif site_name == 'rbk':
            site_commands = parse_rbk(html)
        elif site_name == 'xmodhub':
            site_commands = parse_xmodhub(html)
        
        site_commands += extract_commands(html)
        
        site_commands = [clean_command(cmd) for cmd in site_commands]
        valid_commands = [cmd for cmd in site_commands if cmd and len(cmd) >= 3]
        valid_commands = list(set(valid_commands))
        
        all_commands[site_name] = valid_commands
        
        print(f"✅ 从 {site_name} 获取到 {len(valid_commands)} 个有效命令")
        for cmd in sorted(valid_commands)[:5]:
            print(f"   - {cmd}")
        if len(valid_commands) > 5:
            print(f"   ... 还有 {len(valid_commands) - 5} 个命令")
    
    all_fetched = set()
    for site, commands in all_commands.items():
        all_fetched.update(commands)
    
    print(f"\n📊 汇总结果:")
    print(f"抓取到的唯一命令: {len(all_fetched)}")
    print(f"已有文档中的命令: {len(existing_commands)}")
    
    verification = verify_commands(all_fetched, existing_commands)
    
    print(f"\n✅ 交叉验证结果:")
    print(f"已验证命令（在已知列表中）: {len(verification['verified'])}")
    print(f"双方都有的命令: {len(verification['in_both'])}")
    print(f"仅抓取到的命令: {len(verification['only_fetched'])}")
    print(f"仅文档有的命令: {len(verification['only_existing'])}")
    
    if verification['only_fetched']:
        print(f"\n🔍 新增命令（仅网络抓取到）:")
        for cmd in sorted(verification['only_fetched']):
            print(f"   + {cmd}")
    
    if verification['only_existing']:
        print(f"\n⚠️ 缺失命令（仅文档有）:")
        for cmd in sorted(verification['only_existing']):
            print(f"   - {cmd}")
    
    categorized = {
        '玩家状态': [],
        '移动能力': [],
        '物品与资源': [],
        '建造': [],
        '时间与天气': [],
        'AI与生物': [],
        '传送与视角': [],
        '载具与特殊': []
    }
    
    category_rules = {
        '玩家状态': ['godmode', 'regenhealth', 'buffstats', 'setstrengthlevel', 'aighostplayer'],
        '移动能力': ['superjump', 'speedyrun', 'cavelight', 'togglego'],
        '物品与资源': ['addallitems', 'addallstoryitems', 'additem', 'spawnitem', 'removeallitems', 'loghack'],
        '建造': ['instantbookbuild', 'buildhack', 'buildermode', 'treescutall', 'clearbushradius', 'removedead'],
        '时间与天气': ['settimeofday', 'timescale', 'locktimeofday', 'forcerain', 'season'],
        'AI与生物': ['addvirginia', 'addcharacter', 'virginiasentiment', 'aipause', 'aidummy', 'killradius', 'creepyvillage', 'enemies', 'aishowhealth', 'aishowstats'],
        '传送与视角': ['gotocoords', 'gotoxyz', 'goto', 'gotovillage', 'freecamera', 'showhud', 'showui'],
        '载具与特殊': ['addprefab', 'save']
    }
    
    for cmd in sorted(all_fetched):
        matched = False
        for category, keywords in category_rules.items():
            for keyword in keywords:
                if cmd.startswith(keyword):
                    categorized[category].append(cmd)
                    matched = True
                    break
            if matched:
                break
    
    output_lines = []
    output_lines.append("## 《森林之子》控制台命令（自动抓取）")
    output_lines.append("")
    output_lines.append("> 数据来源：游侠网、RBK Games、Xmod Hub")
    output_lines.append("")
    
    for category, commands in categorized.items():
        if commands:
            output_lines.append(f"### {category}")
            for cmd in sorted(commands):
                output_lines.append(f"{cmd}")
            output_lines.append("")
    
    with open("森林之子_自动抓取命令.md", "w", encoding="utf-8") as f:
        f.write("\n".join(output_lines))
    
    with open("commands_verification.json", "w", encoding="utf-8") as f:
        json.dump({
            "total_fetched": len(all_fetched),
            "total_existing": len(existing_commands),
            "commands_by_site": all_commands,
            "verification": verification,
            "categorized": categorized
        }, f, ensure_ascii=False, indent=2)
    
    print(f"\n📝 结果已保存到: 森林之子_自动抓取命令.md")
    print(f"📊 验证数据已保存到: commands_verification.json")

if __name__ == "__main__":
    main()