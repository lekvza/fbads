#!/usr/bin/env python3
"""
fb_ads_pro.py  —  Facebook Auto Ads (เวอร์ชันหน้าตาโปร)
ดึงโพสต์จากเพจ -> ติ๊กเลือก -> ยิงแอดทีละโพสต์ (รองรับ 1 โพสต์ = 1 แคมเปญ)
ใช้ Facebook Marketing API อย่างเป็นทางการ

ต้องมี:  Python 3  +  pip install requests
tkinter มากับ Python อยู่แล้ว (Linux: sudo apt install python3-tk)
รัน:  python fb_ads_pro.py
"""

import os
import sys
import json
import base64
import webbrowser
import calendar as _cal
from datetime import date as _date, timedelta as _td
import time
import threading
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, font

try:
    import requests
except ImportError:
    import subprocess, sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])
    import requests

API_VERSION = "v21.0"
GRAPH = f"https://graph.facebook.com/{API_VERSION}"

# ============================================================
#  ระบบอัปเดตอัตโนมัติ
#  เพิ่มเลขเวอร์ชันทุกครั้งที่ปล่อยไฟล์ใหม่ (ผู้สร้างแก้ตรงนี้)
VERSION = "1.3"
#  URL ไฟล์ .pyw ล่าสุด (raw) — ผู้สร้างตั้งเอง เช่น GitHub raw
#  ตัวอย่าง: https://raw.githubusercontent.com/USER/REPO/main/FacebookAutoAds.pyw
UPDATE_PYW_URL = "https://raw.githubusercontent.com/lekvza/fbads/main/FacebookAutoAds.pyw"
#  URL ไฟล์ .exe ล่าสุด (ถ้าแจกเป็น .exe) — ตั้งเพิ่มถ้าต้องการ
UPDATE_EXE_URL = ""
# ============================================================
# ไฟล์จำค่า (เก็บในเครื่องผู้ใช้เท่านั้น)
SETTINGS_FILE = os.path.join(os.path.expanduser("~"), "fb_auto_ads_settings.json")
# โลโก้โปรแกรม (ฝัง base64 ไม่ต้องมีไฟล์แยก)
LOGO_B64 = "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAASdklEQVR4Xu1be4xc1Xn/nXvv3HnuY9a7xmsbbIzBsGkoaIUDBAxNQ2QpQP9pm6KqSosoEmmhRa1I20jYUUUVEClITWlqKIVGatLQqkqVSjQhrUwi4RocjGObhx94ib1+rXd3dud5H+dU33nMnDs7M/uw81c51mju3rn33O/x+37fd757DHw8Ph4fj//Pg10C5ZkQAjt37rwUcy157Ny5UzAmHymWfNMlHOyOHTu8sd/4rg/c4QGXxJDLHYyePbZjh0+yrFSG5XqNjT/4oLfvJzMMh18JSOLtQPq6R/9i2FuzqRAI4SxXCxppAI3mjXLa3oMx7pw5WZ5+5q8uvAzU5cVjY/74bbeJfbt2RctBxXIM4Gy444v+xO6X6+NA6nMv7bmtkt1wbx3+LaEQG7kQBekFg0pGyBQaG/Stkcr4gvMxBCJGl9rX6fsdc5/6W9D8QgjXEeUUw0SGhW/0lc99r/Trn/3JLiDccMcXMxO7XyYr0oMWHUsxAF3jYv3NKZzcU/vyC7u3lfo/+ZVy7H+Op3IIowA8CiBEZClplLcNoOWxfyMpGSnfwVgJg5Fpk3Myh8FJefD8FNygin6H/2DV1LEnnvytu1/HzTdnsWdPCCBeDA2LGcBWPnzkW0cem/ZGd9aRSQXVWeE4IgaEw8jvPZXoZBDR9LxCiuV9+TdvMYttvKQBBSA4B3dThT6WFWE4XJveeeieW5/affPNqaUYoZcB6DdndPzudHHf96NtL334dCm/8eH50qxwEHPmwCVh6F9H2Ld5uqWgAJE3eT0yKJVSkMJtczVRYBswGRJ0jYwKxDFnzOkbHGTF2TN/s/+eW/5kcvzu1Ol93yd60XG3cPQiLUbK0wTbnj/45encxodnZ6YjkNiMubEQiAXAhVAfWN/muPkbl9fQPfTdEByNxH1cSqjuU9e2PvQ3/d79XEzzM7gQHLMzF6Kp4uqHr3/lh39Gso+OjxPHdnV0tx/Y5s3b/aNHX+X3P/Hv2+Yvv+vVUj1iLkJH0hzdZbxiELCIlwxKYiYQShRYnuwO8QWx3wyXRNho5NCcgovYdfiAnxLDh97c/uIfP/D65u3bnaOvvkrEuKBmoPzZaThH5ye9rUNwa2tuerws0h54LY4p2oUhVwuWMhS1sEKfN8+SQhFMFdOHdKwEVUYx1+vr1LDmpt9NZpHHej4KP6lO65x2BhNxiDk37flXXfv4Vgzds3dyksiQ0iN9J0anEGCbt2/3cPZAuPnhV7aVWf/tjWqJE8QUFAn27TC1oGuHgr6OKsVAQ5/OyfChqKVj0EeFR+KcDpnmOXktKS2fgIa0OZ0x89G3+pCsQWWez2XSt1/55Ne24cCBUOrUIRQ6GqD0US1FBBiv/uV7G26OcRGLmEMJaRRoCqxjW9Jh6x/9LcWjeIeQH2MQm5Mo1hWqDHL0MPVCszYgFHHUBUOVOyg4Nfld54StuMVDkm84hIhFI+WzaPOme0iXUk3qtCDkO4WAc/7wQbYhlxusufmbGkFdlx9aSAuGchALC4GQc0Qa6oIJ+C6D5wgEBH1bOcZRDbm8hpRLe0zeS0K3soAOD4tXCPKhcDCaruKro/+NazNn8F79Mnz13J24wDNIsVgizcgECNYIG6imvK0bMDI4cXB3hQzRXiC1G4CNjY05hw8fxtW3/u5IwNz1URSSgtpyVnxbMUtoGM67WJVzpOdJ2Mn5ECVS1KEwt4ogIXBV0ZeKE15OzNWxLu8jm1J/LyRVFecuizHH0/jD/h/j1v73IKI+3Nr/AR6K8vjzc3diwA0Q64SoyIEzEQZouGzd1Z/9/MjEay9VtG4qa+qxAAFBEMhHsqHL+yOOXMwjXY22kZ+GpssE5uox7h8v4oHxQURcwHMY/udEGQ/91yT60o5kHlnmyvgVeOrOddg0kJaw/bXvHcGOW9bh+pEcuFAuIumcNrASQmj1x47HCGdccC8Fj6exPjVHcFcpto2YeRwhdEQ+s3q4n3QyutljAQeEYSgLICHgcSEcFeuGqPS3Ia0mUak8bQYp9isbC7hjQw4zjZDWLprwDC+oK0nhSHAUUpRdAZfWA2yh8jQcpjIw1nwGqYyHtFemxI9/KV2j5TOEapGiIkZHuIwc7WjdEmNBCMRxLLM8jyOHhIuFo6FppSeTdyWBmQJHhx/dTNlSAI/eNILXT5YRkKaaQwxNmtkolJ7dP4nRvC+96DgCjZjjt7esxpbBnLzuZ9NlfPfoWWQ9Bs6G4FR+E4XwCPbX1uL16ihybgOhnYYld5BTmJwziCNydFO3niFgOFh6SKcqFZud8rw6Tw8xYUW6NkKOXMrBtavS+MJ1A3j+wBSGcy5CrkvnRDki8MqRKfieep7jAKUgxKdH+5sGOFKq4tmDExjKeIhp+eEOQDifQopFKLgBIqO8zVEyZTOZiWyd2kfXUlgIzlQ5qktRk/tl5rXLX5l4miHgOgyvvF/CfED3AX9w4wjW5F3UIpWz7VCRxoNAwXcwkHblp+i7KKZdySNmpByGYtrDgO9iMO1h0AtQdCrIOw2ZeYwEqk5pyWNKaMENiS8cXQ2gyiZV7zdjXRcapiih85R6qK4PtKFJ7kNTNXz73Wl5PJLz8NCNqzHToOUyzZU0AQkZ0IerT0PEaFBabOOUBo8R6N/oeVQIUXGl+MlwTPuxMk6v0bODkyBATWC2MWhyKnDqmt3NGEg7+PpbZ1EJFQp+Z2wVPjmSwVwQyfzfDCkdPgnDaqXssp1sq5TUCjcrSFP92YawKkrtsBUbgAtdYdmrMysEyBN1LZitFOX4D6Zr+Pt3zksUpF2Gx24aRS2W67aEPGo+vdqzAGxfRXM34W2FXHMVKs1jwjI5S3vILZkDFEu3xZfFB4EsS/Uylx5jERvVAjnfwXPvnMXEHHWLgO0bB3HXhgFMN0K4Fu5I3GaJbdYHVDhZ85EcLQS0ryNMarbTYOv44kPAXpTo/E+er+nCo7kAsXym2FzgXD3A1948JXM76fOVrevgOZAGMqMVZnatoAomM+hIpuRO8W4tghJcYF2/4hBIrthUNmiQ5zUkm2SYEFelMyI04oJ/fv88/vdMWRY61w/ncd+WYZyqtDq/ZDilXJLQ7EypENAh/tvJz0aBNR8RerfRkwTl0lV7XXZy7FVdkwtMmrQ8pleN9E0LnZ17PpJhQI5/9IZ16PfdpjzNebSBzTOTCLBC0Y5xO+01O0fmilgzQ6LoWB4HGPKTqU7GvFm32+lGeccWWC2FVXqjHP+Dn0/j345NSULc1J/F+Oo+KQj9nfRsCwUJA1Aqbve2HRIJz1vxLziq8rruGOidBrXlW8pbacdKN1R1tdKjYmN1jiMUHCkX2Ln3BKpRrAoXrg3Z7C9Y8W31DRIpdzEOaCNBMmAFHDVwtPC2DAQom7VgL33MaB3fAq2qCVXdTanPZerje6rcppxPRqCy+NCFeXzjwClZ1VGVJ69zHDjM1Icq5xiw5zy3OR8dS2bRNUSy9aKeY+6lb9lzIG7Rxwv6YNbo1hOUPwTUhGACnm6JJNrf1psa1wWOzNbw+qk5OfWxUk2ek8ZxVIjkfBfP/uzn+MSqHAqaAwgplThSadHMR6tCF3jrwqw0Fp3fPzPbmq/5/sB+l9BqilIvgkiaZCd5VdO8++hqAEKA6eSo3r9pViSPCab5tINvvXseLx4+K68jyNM5mc+118iJc2GIe199RzVF9YdWeGQPlUaVH/Oeg8ffflfGvWyG0HwpV3WN5KuyduXVc2zlZXul2b1egQHkkEJa/bpO1icFqQXmAWlK+NLq6lzzXZ++jyKjn9xtzSMrNcsgRrms7BEoBKg6UaFpKcq3nKXCeEUIaBlAT9JF+RZ0TSZoIUTGYKJNrvoHZi7Z2iYD29dowwnKmRp1dogk5Vjo+cTvxokXhwDLAO3eag8LbSTyGYFhKO3KdQDlGklO5oWIDguCOIU5hQfxAR2HlL8Fl/cRiho8QimiVylqztYzeyjflMtcv9IQMORi99o6wNU+R4KmXIaNfWnkfYK7Up5KYDqiqo8UIaUHfA/VOMKFRgOFlDpenc2hL+Xio2pFez6NShTiRKWMUMTKCPo9YpLw2njBIsYVIsB63b1EzxtDrS+kZQFENQABoNQI8fQt10jhH9v7nozoR67ZiGsGcwhijjenZvGPRyfw+csvw/Z1q3G2XsdUo4F/+vAE8p6LQsrF+nwWxyvzTV7pqbyNzEWyQO8dHU2rmp59h2yQIDQuyYuUp4KHIF2PY2wp5mQqpJbYtcU8KnGI1Vkfr02ex46338cXrlyLVZkUfIdhJOPj2HwZb16YlkhSqImlEbKeabvTthCT6tozQhupmveOXcYiW1rMZCYjtLGwpbxJbURYspvFKL4FalGE20cHsSaXxmjOx+1riqjFkUQDxT3BmlIpFUsHZmfx3AfHsC6fxSPXXq1edMhnqjmpgJKeZ4so3562V8wBuphoMnePUDBpL+BqEUI2IKiTYmPFAr757oTME/ddtRZ9vovpRoC71o7gM6PD+I+Tp/FRpYL7rlyPT68exmStJv9WVZ3yEc0Z8ggN/Xa5Kxc1ZTQbLC42DcpUYr3Z6QY53dGl3t1MI8BlWV8uhugV2VMHjmEmCKTQRGbDaR8vHp1A0fdkD/B0rSpD4j8nT+Od2VkZ9x+USzIESHwqrM7WGyjxCJEOi45puVN1eFEGsLOAHQZdqkLyMMF+slaX+X0ok5IcVI4iyQ00XzmKJTGGPMZkPZTX9/ueQovn4kydli8cWddVawlwqfyH9Qpkd7+5k6RzZZo0zEUUQq7gMXNMC9fagNDzwZosIXCqWsNU0JBlruoIKUjK4sfO6bqSVMZu5XpVftNqMsYsj6Be13QhvK6hKbetcYfFXddD7WsBcdJ15WuG+Oy5qst4FY5H78eturqTEFaW0L+Tl4kPaDvMQmh2Ln+TCipjUMyvSHlZOjtwY1FlJy5USaeT7snWGxw9FmaBiQkBFJzST3fPpOPwNEtJKNI78C6KLFTeVHrMobe6kJlBfuzjLueI7dV1DIEDuRpdvuflPQK+g0wcny69sW8GBTggHm4bndIgx+haHG6cLOca8/u9FIFEdjg6EE9n5e00JNfqZh1vjjud0/0AtT2O+o5cdp5XqDxxkGC+i75y8PYJHCtj7agmkOToZABRzEa0yVBkjx56LcvrImZC7QNMoGAR5RcrUJawpF2Z8s2dqCwXxGLgrckfVQFRjOpSp8UQIHE+c/x4iOx6b2LXk3uLweybLJdzGDhtimx6aNE0tEjVmPx9KQub3lVoy1hEtDymhcjwfLj37DPf2YvskDdzfMYYIGGEziEAxIXBuHE6qNQG9+/+xqATRSEVYcSG3arCHkVSb09eSuXlPiIhHMEGBItGfnTkbyeCiVphME2bJTtum+1WCsfl06frmeIm8cZzT+xZe+b9b+YH+mm/AKcHdGqNJZTsUTL/Yjyvjai2Y/L0QJ+z8f3pvzvw9Wf3kA6ky3IMoLqcQFifOVxG/43iyJ8+8PzG8x98Ozc46EpWpj1jS4Zkt3bapfQ82TXmVHxliv3uVccufOf0/X/5QtA/Juozx8ukS7ftst06hnLHCgAfyBfgXzk0EBzMbvnrf3jg1OjVD84y5olaWbhMcDiUrjmTu770IqircawwUTtFWwsb83fXcGmSW8KggtieNmyjkGaDnEVXHDm/a/L3nnhhyt9UQ/DhNFAhA9CrqI4h0KtlSr9RDkwDIwX464sI3k5t/dIf3TL/qV+9fyad31pNpRDTVvnY2pneFRnJgsis52nrbGelu2QZcz0Fb8qF47vIBzFWlYO9xR++8+LBZ55/I/Q/ESI4NwOcJ+Up/rv+J4rePWO1aYuMQEjIo29sAPP7/ZGM23/F739pPLjuhttrhb5fCjzvsoghB5MuO9YMLc+R8iSVal13C5FuTVDZbBUeRDUTRWdzs7WD2Z8e//HU0/+6bxKzc+i7IcD84RJQoX2B5HlSvusuicUMIJfirXBAJpO5rlDn6TyC/dIHa9as6e/fsqXoDQ3luUsNbD2aewvt0SrJ6ajXG5sFo7m7Wu76icX5UmXu0MTMmakTc0AqhH81z+REpT77LnmdSM/AvucWkaUYQC6ItbwaDYV0JnNFtp7KZzBf8YB5WvNR69PMt9R5lzt0Did45AXQz9HnRZkwqtfrH9WAsgSWtTG6dzNgmf/TipQirxtEkDE8oOAhl/WyIqMNkPlFKQ+g1lwS1lido1qLaLGtFTa7wdV/PVisEaDHSoSVXK8NYRtlJXNdzDDp2ijbYcf14uNihe4E+Yudc7GR3DuhxqJQ/3h8PDqP/wMLowZiWIzI2AAAAABJRU5ErkJggg=="

# ---------- ชุดสีธีม ----------
BG      = "#0f1420"   # พื้นหลังหลัก
CARD    = "#1a2133"   # การ์ด
CARD2   = "#232c42"   # การ์ดรอง
ACCENT  = "#1877F2"   # ฟ้า Facebook
ACCENT2 = "#00c389"   # เขียว (ปุ่มยิง)
TEXT    = "#e8edf5"
MUTED   = "#8a94a8"
DANGER  = "#ff5c6c"
OKC     = "#3ddc97"


# ======================= API =======================
def api_get(path, token, params=None):
    params = dict(params or {}); params["access_token"] = token
    r = requests.get(f"{GRAPH}/{path}", params=params, timeout=60)
    data = r.json()
    if r.status_code >= 400 or "error" in data:
        raise RuntimeError(json.dumps(data.get("error", data), ensure_ascii=False))
    return data


def api_post(path, token, params):
    params = dict(params); params["access_token"] = token
    r = requests.post(f"{GRAPH}/{path}", data=params, timeout=60)
    data = r.json()
    if r.status_code >= 400 or "error" in data:
        raise RuntimeError(json.dumps(data.get("error", data), ensure_ascii=False))
    return data


def get_page_token(user_token, page_id):
    """ดึง Page Access Token จาก User Token (ต้องเป็นแอดมินเพจ)
    เพจ New Page experience ต้องใช้ page token ในการอ่านโพสต์"""
    try:
        data = api_get(page_id, user_token, {"fields": "access_token"})
        return data.get("access_token") or user_token
    except Exception:
        # ลองผ่าน me/accounts เผื่อ endpoint แรกไม่คืน token
        try:
            data = api_get("me/accounts", user_token, {"fields": "id,access_token"})
            for pg in data.get("data", []):
                if str(pg.get("id")) == str(page_id):
                    return pg.get("access_token", user_token)
        except Exception:
            pass
    return user_token   # fallback เป็น user token


def fetch_posts(token, page_id, limit=150):
    # เพจแบบใหม่ต้องใช้ page token -> ดึงให้อัตโนมัติ
    page_token = get_page_token(token, page_id)
    posts = []
    after = None
    page_size = min(25, limit)   # ดึงทีละน้อย ๆ กัน error "ขอข้อมูลเยอะเกิน" (code 1)
    fields = "id,message,created_time,permalink_url,full_picture"
    while len(posts) < limit:
        p = {"fields": fields, "limit": page_size}
        if after:
            p["after"] = after
        try:
            data = api_get(f"{page_id}/posts", page_token, p)
        except RuntimeError as e:
            msg = str(e)
            # code 1 = เฟสบอกให้ลดปริมาณข้อมูลต่อรอบ -> ลดขนาดแล้วลองใหม่
            if '"code": 1' in msg or "reduce the amount" in msg:
                if page_size > 5:
                    page_size = max(5, page_size // 2)
                    time.sleep(0.5)
                    continue
                # เล็กสุดแล้วยังไม่ไหว -> ตัดฟิลด์รูป (หนักสุด) ออก
                if "full_picture" in fields:
                    fields = "id,message,created_time,permalink_url"
                    page_size = min(25, limit)
                    time.sleep(0.5)
                    continue
            raise
        batch = data.get("data", [])
        if not batch:
            break
        posts.extend(batch)
        paging = data.get("paging", {})
        after = paging.get("cursors", {}).get("after")
        if not after or not paging.get("next"):
            break
        time.sleep(0.3)
    return posts[:limit]


# ======================= UI helpers =======================
class Pill(tk.Canvas):
    """ปุ่มมุมโค้งแบบ flat"""
    def __init__(self, parent, text, color, command, w=190, h=40, fg="#ffffff"):
        super().__init__(parent, width=w, height=h, bg=parent["bg"],
                         highlightthickness=0, cursor="hand2")
        self.cmd, self.color, self.w, self.h = command, color, w, h
        self.fg, self.text = fg, text
        self._draw(color)
        self.bind("<Button-1>", lambda e: self.cmd())
        self.bind("<Enter>", lambda e: self._draw(self._shade(color, 1.12)))
        self.bind("<Leave>", lambda e: self._draw(color))

    def _rrect(self, x1, y1, x2, y2, r, **kw):
        pts = [x1+r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y2-r, x2, y2,
               x2-r, y2, x1+r, y2, x1, y2, x1, y2-r, x1, y1+r, x1, y1]
        return self.create_polygon(pts, smooth=True, **kw)

    def _draw(self, color):
        self.delete("all")
        self._rrect(1, 1, self.w-1, self.h-1, 12, fill=color, outline=color)
        self.create_text(self.w/2, self.h/2, text=self.text, fill=self.fg,
                         font=("Leelawadee UI", 13, "bold"))

    @staticmethod
    def _shade(hexc, f):
        hexc = hexc.lstrip("#")
        r, g, b = (int(hexc[i:i+2], 16) for i in (0, 2, 4))
        r, g, b = (min(255, int(c*f)) for c in (r, g, b))
        return f"#{r:02x}{g:02x}{b:02x}"


def card(parent, pad=16):
    f = tk.Frame(parent, bg=CARD)
    f.pack_propagate(True)
    inner = tk.Frame(f, bg=CARD)
    inner.pack(fill="both", expand=True, padx=pad, pady=pad)
    return f, inner


def labeled_entry(parent, label, show=None, default="", width=30):
    wrap = tk.Frame(parent, bg=CARD)
    tk.Label(wrap, text=label, bg=CARD, fg=MUTED,
             font=("Leelawadee UI", 13)).pack(anchor="w")
    e = tk.Entry(wrap, show=show, width=width, relief="flat",
                 bg=CARD2, fg=TEXT, insertbackground=TEXT,
                 font=("Leelawadee UI", 15))
    e.insert(0, default)
    e.pack(fill="x", ipady=8, pady=(3, 0))
    return wrap, e


def open_calendar(parent, on_pick, start=None):
    """ปฏิทินเลือกวัน (tkinter ล้วน) -> on_pick('YYYY-MM-DD')"""
    win = tk.Toplevel(parent); win.title("เลือกวันที่"); win.configure(bg=CARD)
    win.resizable(False, False); win.transient(parent); win.grab_set()
    cur = {"y": (start or _date.today()).year, "m": (start or _date.today()).month}
    today = _date.today()

    head = tk.Frame(win, bg=CARD); head.pack(fill="x", padx=10, pady=(10, 4))
    lbl = tk.Label(head, bg=CARD, fg=TEXT, font=("Leelawadee UI", 14, "bold"), width=16)
    grid = tk.Frame(win, bg=CARD); grid.pack(padx=10, pady=(0, 10))

    def draw():
        for w in grid.winfo_children():
            w.destroy()
        lbl.config(text=f"{_cal.month_name[cur['m']]} {cur['y']}")
        for c, d in enumerate(["จ", "อ", "พ", "พฤ", "ศ", "ส", "อา"]):
            tk.Label(grid, text=d, bg=CARD, fg=MUTED, width=4,
                     font=("Leelawadee UI", 11)).grid(row=0, column=c)
        for r, week in enumerate(_cal.Calendar(firstweekday=0).monthdayscalendar(cur["y"], cur["m"]), 1):
            for c, day in enumerate(week):
                if day == 0:
                    continue
                dd = _date(cur["y"], cur["m"], day)
                is_future = dd > today
                is_today = dd == today
                b = tk.Button(grid, text=str(day), width=4, relief="flat",
                              bg=ACCENT if is_today else CARD2,
                              fg="white" if is_today else (MUTED if is_future else TEXT),
                              font=("Leelawadee UI", 11),
                              state="disabled" if is_future else "normal",
                              cursor="hand2",
                              command=lambda ds=dd.isoformat(): (on_pick(ds), win.destroy()))
                b.grid(row=r, column=c, padx=1, pady=1)

    def shift(n):
        m = cur["m"] + n
        cur["y"] += (m - 1) // 12
        cur["m"] = (m - 1) % 12 + 1
        draw()

    tk.Button(head, text="◀", command=lambda: shift(-1), relief="flat", bg=CARD2,
              fg=TEXT, cursor="hand2").pack(side="left")
    lbl.pack(side="left", expand=True)
    tk.Button(head, text="▶", command=lambda: shift(1), relief="flat", bg=CARD2,
              fg=TEXT, cursor="hand2").pack(side="right")
    draw()


def open_calendar_range(parent, on_pick, start=None):
    """ปฏิทินเลือกช่วง -> คลิกวันเริ่ม แล้วคลิกวันจบ -> on_pick('YYYY-MM-DD','YYYY-MM-DD')"""
    win = tk.Toplevel(parent); win.title("เลือกช่วงวันที่"); win.configure(bg=CARD)
    win.resizable(False, False); win.transient(parent); win.grab_set()
    cur = {"y": (start or _date.today()).year, "m": (start or _date.today()).month}
    today = _date.today()
    sel = {"since": None, "until": None}

    head = tk.Frame(win, bg=CARD); head.pack(fill="x", padx=10, pady=(10, 4))
    lbl = tk.Label(head, bg=CARD, fg=TEXT, font=("Leelawadee UI", 14, "bold"), width=16)
    info = tk.Label(win, bg=CARD, fg=ACCENT2, font=("Leelawadee UI", 12),
                    text="แตะ 'วันเริ่มต้น'")
    grid = tk.Frame(win, bg=CARD); grid.pack(padx=10, pady=(0, 6))

    def status_text():
        if not sel["since"]:
            return "แตะ 'วันเริ่มต้น'"
        if not sel["until"]:
            return f"เริ่ม {sel['since']}  →  แตะ 'วันสิ้นสุด'"
        return f"{sel['since']}  ถึง  {sel['until']}"

    def click(dd):
        ds = dd.isoformat()
        if not sel["since"] or sel["until"]:
            # เริ่มเลือกใหม่
            sel["since"], sel["until"] = ds, None
        else:
            # คลิกครั้งที่สอง
            if ds < sel["since"]:
                sel["since"], sel["until"] = ds, None   # ถ้าเลือกย้อน ให้ตั้งเป็นวันเริ่มใหม่
            else:
                sel["until"] = ds
        info.config(text=status_text())
        draw()
        if sel["since"] and sel["until"]:
            win.after(180, lambda: (on_pick(sel["since"], sel["until"]), win.destroy()))

    def draw():
        for w in grid.winfo_children():
            w.destroy()
        lbl.config(text=f"{_cal.month_name[cur['m']]} {cur['y']}")
        for c, d in enumerate(["จ", "อ", "พ", "พฤ", "ศ", "ส", "อา"]):
            tk.Label(grid, text=d, bg=CARD, fg=MUTED, width=4,
                     font=("Leelawadee UI", 11)).grid(row=0, column=c)
        for r, week in enumerate(_cal.Calendar(firstweekday=0).monthdayscalendar(cur["y"], cur["m"]), 1):
            for c, day in enumerate(week):
                if day == 0:
                    continue
                dd = _date(cur["y"], cur["m"], day)
                ds = dd.isoformat()
                is_future = dd > today
                in_range = (sel["since"] and sel["until"]
                            and sel["since"] <= ds <= sel["until"])
                is_edge = ds in (sel["since"], sel["until"])
                if is_edge:
                    bg, fg = ACCENT, "white"
                elif in_range:
                    bg, fg = ACCENT2, "white"
                else:
                    bg, fg = CARD2, (MUTED if is_future else TEXT)
                b = tk.Button(grid, text=str(day), width=4, relief="flat",
                              bg=bg, fg=fg, font=("Leelawadee UI", 11),
                              state="disabled" if is_future else "normal",
                              cursor="hand2", command=lambda d=dd: click(d))
                b.grid(row=r, column=c, padx=1, pady=1)

    def shift(n):
        m = cur["m"] + n
        cur["y"] += (m - 1) // 12
        cur["m"] = (m - 1) % 12 + 1
        draw()

    tk.Button(head, text="◀", command=lambda: shift(-1), relief="flat", bg=CARD2,
              fg=TEXT, cursor="hand2").pack(side="left")
    lbl.pack(side="left", expand=True)
    tk.Button(head, text="▶", command=lambda: shift(1), relief="flat", bg=CARD2,
              fg=TEXT, cursor="hand2").pack(side="right")
    info.pack(pady=(0, 8))
    draw()


# ======================= App =======================
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Facebook Auto Ads  •  Pro")
        self.geometry("1040x860")
        self.minsize(900, 720)
        self.configure(bg=BG)
        self.posts, self.post_vars = [], []

        # ตั้งไอคอนหน้าต่าง/ทาสก์บาร์เป็นโลโก้
        try:
            self._logo_img = tk.PhotoImage(data=LOGO_B64)
            self.iconphoto(True, self._logo_img)
        except Exception:
            self._logo_img = None

        self._header()
        self._dashboard()    # แดชบอร์ดเรียลไทม์
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=18, pady=(0, 10))
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        self._left(body)     # ตั้งค่า
        self._right(body)    # โพสต์ + log

        self.load_settings()   # โหลดค่าที่จำไว้
        # เริ่มรีเฟรชแดชบอร์ดอัตโนมัติ
        self.after(1500, self._auto_dashboard)
        # ตรวจอัปเดตเงียบๆ ตอนเปิด (เตือนเฉพาะถ้ามีเวอร์ชันใหม่)
        self.after(3000, lambda: self.check_update(silent=True))

    # ---------- header ----------
    def _header(self):
        h = tk.Frame(self, bg=BG)
        h.pack(fill="x", padx=18, pady=(16, 10))
        # โลโก้ Facebook "f" บนหัวโปรแกรม (แบบเดิม)
        dot = tk.Canvas(h, width=44, height=44, bg=BG, highlightthickness=0)
        dot.create_oval(2, 2, 42, 42, fill=ACCENT, outline=ACCENT)
        dot.create_text(22, 22, text="f", fill="white", font=("Georgia", 20, "bold"))
        dot.pack(side="left")
        tt = tk.Frame(h, bg=BG); tt.pack(side="left", padx=12)
        tk.Label(tt, text="Facebook Auto Ads", bg=BG, fg=TEXT,
                 font=("Leelawadee UI", 22, "bold")).pack(anchor="w")
        tk.Label(tt, text="ดึงโพสต์จากเพจ → เลือก → ยิงแอดทีละโพสต์",
                 bg=BG, fg=MUTED, font=("Leelawadee UI", 14)).pack(anchor="w")
        # ลายเซ็น + ปุ่มอัปเดต
        rtop = tk.Frame(h, bg=BG); rtop.pack(side="right", anchor="n")
        tk.Label(rtop, text=f"by Nuttakit Aumkanth · v{VERSION}", bg=BG, fg="#5a6b8c",
                 font=("Leelawadee UI", 12, "italic")).pack(anchor="e")
        tk.Button(rtop, text="⬆ ตรวจอัปเดต", command=self.check_update,
                  relief="flat", bg=ACCENT, fg="white", font=("Leelawadee UI", 11, "bold"),
                  cursor="hand2").pack(anchor="e", pady=(4, 0), ipadx=6, ipady=2)

    # ---------- dashboard เรียลไทม์ ----------
    def _dashboard(self):
        wrap = tk.Frame(self, bg=BG)
        wrap.pack(fill="x", padx=18, pady=(0, 10))
        self.tiles = {}
        specs = [("spend", "💸 ใช้จ่าย", "฿0.00", ACCENT2),
                 ("impr", "👁 อิมเพรสชัน", "0", ACCENT),
                 ("reach", "🎯 เข้าถึง", "0", "#00b8d4"),
                 ("clicks", "🖱 คลิก", "0", "#ffb020"),
                 ("camps", "📦 แคมเปญที่เปิด", "0", "#6c5ce7")]
        for i, (key, title, val, col) in enumerate(specs):
            wrap.columnconfigure(i, weight=1)
            # แถบสีด้านบนของแต่ละช่อง
            t = tk.Frame(wrap, bg=col)
            t.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 8, 0))
            tk.Frame(t, bg=col, height=5).pack(fill="x")          # แถบสีบน
            body = tk.Frame(t, bg=CARD); body.pack(fill="both")
            inner = tk.Frame(body, bg=CARD); inner.pack(fill="both", padx=14, pady=11)
            tk.Frame(inner, bg=col, width=5, height=38).pack(side="left", padx=(0, 10))  # แถบสีซ้าย
            txt = tk.Frame(inner, bg=CARD); txt.pack(side="left", anchor="w")
            tk.Label(txt, text=title, bg=CARD, fg=col,
                     font=("Leelawadee UI", 12, "bold")).pack(anchor="w")
            lbl = tk.Label(txt, text=val, bg=CARD, fg=TEXT,
                           font=("Leelawadee UI", 20, "bold"))
            lbl.pack(anchor="w")
            self.tiles[key] = lbl

        foot = tk.Frame(self, bg=BG); foot.pack(fill="x", padx=18, pady=(0, 6))
        self.dash_status = tk.Label(foot, text="⏳ ยังไม่ได้อัปเดต (กรอก Token + Ad Account)",
                                    bg=BG, fg=MUTED, font=("Leelawadee UI", 12))
        self.dash_status.pack(side="left")
        tk.Button(foot, text="⟳ อัปเดตเดี๋ยวนี้", command=self.refresh_dashboard,
                  relief="flat", bg=CARD2, fg=TEXT, font=("Leelawadee UI", 12),
                  cursor="hand2").pack(side="right", ipadx=6, ipady=2)
        # เลือกช่วงวันที่ดูแดชบอร์ด
        self.dash_range = None   # (since, until) จากปฏิทิน หรือ None = ใช้ช่วงเวลาสำเร็จรูป
        tk.Button(foot, text="📅 เลือกช่วงวันที่", command=self._pick_dash_range,
                  relief="flat", bg=CARD2, fg=TEXT, font=("Leelawadee UI", 12),
                  cursor="hand2").pack(side="right", padx=8, ipadx=4, ipady=2)
        self.dash_preset = ttk.Combobox(foot, state="readonly", width=12, values=[
            "วันนี้", "เมื่อวาน", "7 วันล่าสุด", "30 วันล่าสุด"])
        self.dash_preset.current(0)
        self.dash_preset.pack(side="right", padx=8)
        self.dash_preset.bind("<<ComboboxSelected>>",
                              lambda e: (setattr(self, "dash_range", None), self.refresh_dashboard()))
        tk.Label(foot, text="ช่วงเวลา:", bg=BG, fg=MUTED,
                 font=("Leelawadee UI", 12)).pack(side="right")

    def _pick_dash_range(self):
        def picked(since, until):
            self.dash_range = (since, until)
            self.refresh_dashboard()
        open_calendar_range(self, picked)

    def _auto_dashboard(self):
        """รีเฟรชอัตโนมัติทุก 60 วินาที"""
        self.refresh_dashboard()
        self.after(60000, self._auto_dashboard)

    def refresh_dashboard(self):
        token = self.e_token.get().strip()
        acct = self.e_acct.get().strip()
        if not token or not acct.startswith("act_"):
            return
        self.dash_status.config(text="⏳ กำลังอัปเดต...", fg=MUTED)
        pmap = {"วันนี้": "today", "เมื่อวาน": "yesterday",
                "7 วันล่าสุด": "last_7d", "30 วันล่าสุด": "last_30d"}
        preset = pmap.get(self.dash_preset.get(), "today")
        threading.Thread(target=self._dash_worker, args=(token, acct, preset, self.dash_range),
                         daemon=True).start()

    def _dash_worker(self, token, acct, preset="today", rng=None):
        try:
            params = {"level": "account", "fields": "spend,impressions,reach,clicks"}
            if rng:   # ช่วงวันที่จากปฏิทิน
                params["time_range"] = json.dumps({"since": rng[0], "until": rng[1]})
            else:
                params["date_preset"] = preset
            ins = api_get(f"{acct}/insights", token, params)
            d = (ins.get("data") or [{}])[0]
            # นับเฉพาะแคมเปญที่เปิดใช้งานอยู่ (ACTIVE)
            active = self._paged(f"{acct}/campaigns", token,
                                 {"fields": "id", "limit": 200,
                                  "effective_status": json.dumps(["ACTIVE"])})
            n = len(active)
        except Exception as e:
            return self.after(0, lambda: self.dash_status.config(
                text=f"อัปเดตไม่สำเร็จ: {e}", fg=DANGER))

        vals = {
            "spend": f'฿{float(d.get("spend",0) or 0):,.2f}',
            "impr": f'{int(float(d.get("impressions",0) or 0)):,}',
            "reach": f'{int(float(d.get("reach",0) or 0)):,}',
            "clicks": f'{int(float(d.get("clicks",0) or 0)):,}',
            "camps": f'{n:,}',
        }
        now = time.strftime("%H:%M:%S")

        period_label = (f"{rng[0]} ถึง {rng[1]}" if rng
                        else self.dash_preset.get())
        def apply():
            for k, v in vals.items():
                self.tiles[k].config(text=v)
            self.dash_status.config(
                text=f"🟢 {period_label} · อัปเดตล่าสุด {now} (รีเฟรชเองทุก 60 วิ)",
                fg=OKC)
        self.after(0, apply)

    # ---------- left: config ----------
    def _left(self, parent):
        # กรอบเลื่อนได้ (scroll) สำหรับฝั่งซ้ายทั้งหมด
        outer = tk.Frame(parent, bg=BG)
        outer.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        outer.rowconfigure(0, weight=1); outer.columnconfigure(0, weight=1)
        lcanvas = tk.Canvas(outer, bg=BG, highlightthickness=0)
        lsb = ttk.Scrollbar(outer, orient="vertical", command=lcanvas.yview)
        wrap = tk.Frame(lcanvas, bg=BG)
        wrap.bind("<Configure>", lambda e: lcanvas.configure(scrollregion=lcanvas.bbox("all")))
        lwin = lcanvas.create_window((0, 0), window=wrap, anchor="nw")
        lcanvas.bind("<Configure>", lambda e: lcanvas.itemconfig(lwin, width=e.width))
        lcanvas.configure(yscrollcommand=lsb.set)
        lcanvas.grid(row=0, column=0, sticky="nsew")
        lsb.grid(row=0, column=1, sticky="ns")
        def _lw(e): lcanvas.yview_scroll(int(-e.delta / 120), "units")
        lcanvas.bind("<Enter>", lambda e: lcanvas.bind_all("<MouseWheel>", _lw))
        lcanvas.bind("<Leave>", lambda e: lcanvas.unbind_all("<MouseWheel>"))

        c1, in1 = card(wrap)
        c1.pack(fill="x", pady=(0, 10))
        # หัวข้อบัญชี + ปุ่มพับ/กาง
        self._acct_open = True
        acct_body = tk.Frame(in1, bg=CARD)
        def toggle_acct():
            if self._acct_open:
                acct_body.pack_forget(); self._acct_open = False
                btn_acct.config(text="▶  บัญชี  (แตะเพื่อกาง)")
            else:
                acct_body.pack(fill="x"); self._acct_open = True
                btn_acct.config(text="▼  บัญชี")
        btn_acct = tk.Button(in1, text="▼  บัญชี", command=toggle_acct, relief="flat",
                             bg=CARD, fg=TEXT, font=("Leelawadee UI", 16, "bold"),
                             cursor="hand2", anchor="w", padx=0)
        btn_acct.pack(fill="x", pady=(0, 8))
        acct_body.pack(fill="x")
        w, self.e_token = labeled_entry(acct_body, "Access Token", show="•"); w.pack(fill="x", pady=4)
        w, self.e_acct = labeled_entry(acct_body, "Ad Account ID (act_...)"); w.pack(fill="x", pady=4)
        w, self.e_page = labeled_entry(acct_body, "Page ID"); w.pack(fill="x", pady=4)
        w, self.e_ident = labeled_entry(acct_body, "Identity ID ผู้ลงโฆษณา (ไทย)"); w.pack(fill="x", pady=4)

        sb = tk.Frame(acct_body, bg=CARD); sb.pack(fill="x", pady=(8, 0))
        tk.Button(sb, text="💾 บันทึกค่า (จำไว้)", command=self.save_settings,
                  relief="flat", bg=ACCENT, fg="white", font=("Leelawadee UI", 12, "bold"),
                  cursor="hand2").pack(side="left", ipadx=8, ipady=5)
        self.lbl_saved = tk.Label(sb, text="", bg=CARD, fg=OKC,
                                  font=("Leelawadee UI", 11))
        self.lbl_saved.pack(side="left", padx=8)

        c2, in2 = card(wrap)
        c2.pack(fill="x")
        tk.Label(in2, text="ตั้งค่าแอด", bg=CARD, fg=TEXT,
                 font=("Leelawadee UI", 16, "bold")).pack(anchor="w", pady=(0, 8))

        tk.Label(in2, text="วัตถุประสงค์", bg=CARD, fg=MUTED,
                 font=("Leelawadee UI", 13)).pack(anchor="w")
        self.cb_obj = ttk.Combobox(in2, state="readonly", values=[
            "OUTCOME_ENGAGEMENT (ทัก/มีส่วนร่วม)",
            "OUTCOME_TRAFFIC (คนเข้าเว็บ)",
            "OUTCOME_SALES (ยอดขาย)",
            "OUTCOME_LEADS (เก็บรายชื่อ)"])
        self.cb_obj.current(0); self.cb_obj.pack(fill="x", pady=(2, 8))

        row = tk.Frame(in2, bg=CARD); row.pack(fill="x", pady=2)
        self._mini(row, "งบ/วัน (บาท)", "e_budget", "200", 0)
        self._mini(row, "ดึงกี่โพสต์", "e_fetch", "150", 1)
        row2 = tk.Frame(in2, bg=CARD); row2.pack(fill="x", pady=2)
        self._mini(row2, "อายุต่ำสุด", "e_age_min", "20", 0)
        self._mini(row2, "อายุสูงสุด", "e_age_max", "55", 1)

        tk.Label(in2, text="สถานะเริ่มต้น", bg=CARD, fg=MUTED,
                 font=("Leelawadee UI", 13)).pack(anchor="w", pady=(8, 0))
        self.cb_status = ttk.Combobox(in2, state="readonly",
                                      values=["PAUSED (ปลอดภัย)", "ACTIVE (ยิงเลย)"])
        self.cb_status.current(0); self.cb_status.pack(fill="x", pady=(2, 8))

        self.var_split = tk.BooleanVar(value=True)
        tk.Checkbutton(in2, text="1 โพสต์ = 1 แคมเปญ (แยกกัน)",
                       variable=self.var_split, bg=CARD, fg=TEXT,
                       selectcolor=CARD2, activebackground=CARD,
                       activeforeground=TEXT, font=("Leelawadee UI", 14)).pack(anchor="w")

        # ---------- ตั้งค่าละเอียด ----------
        tk.Frame(in2, bg="#2b3550", height=1).pack(fill="x", pady=(10, 6))
        tk.Label(in2, text="⚙️ ตั้งค่าละเอียด", bg=CARD, fg=ACCENT2,
                 font=("Leelawadee UI", 14, "bold")).pack(anchor="w", pady=(0, 4))

        rowg = tk.Frame(in2, bg=CARD); rowg.pack(fill="x", pady=2)
        gf = tk.Frame(rowg, bg=CARD); gf.pack(side="left", fill="x", expand=True, padx=(0, 6))
        tk.Label(gf, text="เพศ", bg=CARD, fg=MUTED,
                 font=("Leelawadee UI", 13)).pack(anchor="w")
        self.cb_gender = ttk.Combobox(gf, state="readonly",
                                      values=["ทุกเพศ", "ชายเท่านั้น", "หญิงเท่านั้น"])
        self.cb_gender.current(0); self.cb_gender.pack(fill="x")
        cf = tk.Frame(rowg, bg=CARD); cf.pack(side="left", padx=(6, 0))
        tk.Label(cf, text="ประเทศ (โค้ด)", bg=CARD, fg=MUTED,
                 font=("Leelawadee UI", 13)).pack(anchor="w")
        self.e_country = tk.Entry(cf, width=8, relief="flat", bg=CARD2, fg=TEXT,
                                  insertbackground=TEXT, font=("Leelawadee UI", 13))
        self.e_country.insert(0, "TH"); self.e_country.pack(ipady=5)

        tk.Label(in2, text="แพลตฟอร์มที่ยิง", bg=CARD, fg=MUTED,
                 font=("Leelawadee UI", 13)).pack(anchor="w", pady=(8, 0))
        rowp = tk.Frame(in2, bg=CARD); rowp.pack(fill="x")
        self.var_fb = tk.BooleanVar(value=True)
        self.var_ig = tk.BooleanVar(value=False)
        tk.Checkbutton(rowp, text="Facebook", variable=self.var_fb, bg=CARD, fg=TEXT,
                       selectcolor=CARD2, activebackground=CARD, activeforeground=TEXT,
                       font=("Leelawadee UI", 13)).pack(side="left")
        tk.Checkbutton(rowp, text="Instagram", variable=self.var_ig, bg=CARD, fg=TEXT,
                       selectcolor=CARD2, activebackground=CARD, activeforeground=TEXT,
                       font=("Leelawadee UI", 13)).pack(side="left", padx=12)

        self.var_adv = tk.BooleanVar(value=False)
        tk.Checkbutton(in2, text="เปิด Advantage+ audience (ขยายกลุ่มอัตโนมัติ)",
                       variable=self.var_adv, bg=CARD, fg=TEXT, selectcolor=CARD2,
                       activebackground=CARD, activeforeground=TEXT,
                       font=("Leelawadee UI", 13)).pack(anchor="w", pady=(6, 0))

        tk.Label(in2, text="เป้าหมายการแสดงผล (optimize)", bg=CARD, fg=MUTED,
                 font=("Leelawadee UI", 13)).pack(anchor="w", pady=(8, 0))
        self.cb_optim = ttk.Combobox(in2, state="readonly", values=[
            "อัตโนมัติ (ตามวัตถุประสงค์)",
            "LINK_CLICKS (คลิกลิงก์)",
            "LANDING_PAGE_VIEWS (เข้าหน้าเว็บ)",
            "REACH (การเข้าถึง)",
            "IMPRESSIONS (การแสดงผล)",
            "POST_ENGAGEMENT (มีส่วนร่วม)",
            "CONVERSATIONS (ทักแชท)"])
        self.cb_optim.current(0); self.cb_optim.pack(fill="x", pady=(2, 4))

        tk.Label(in2, text="กลยุทธ์งบประมาณ", bg=CARD, fg=MUTED,
                 font=("Leelawadee UI", 13)).pack(anchor="w", pady=(8, 0))
        self.cb_budlevel = ttk.Combobox(in2, state="readonly", values=[
            "งบระดับชุดโฆษณา (Ad set)",
            "งบระดับแคมเปญ CBO (Advantage+)"])
        self.cb_budlevel.current(0); self.cb_budlevel.pack(fill="x", pady=(2, 4))

        # การแชร์งบประมาณของชุดโฆษณา (ใช้เฉพาะงบระดับชุดโฆษณา)
        self.var_budshare = tk.BooleanVar(value=False)
        tk.Checkbutton(in2, text="เปิดการแชร์งบประมาณของชุดโฆษณา (แชร์สูงสุด 20%)",
                       variable=self.var_budshare, bg=CARD, fg=TEXT, selectcolor=CARD2,
                       activebackground=CARD, activeforeground=TEXT,
                       font=("Leelawadee UI", 13)).pack(anchor="w", pady=(4, 0))

    def _mini(self, parent, label, attr, default, col):
        f = tk.Frame(parent, bg=CARD)
        f.grid(row=0, column=col, sticky="ew", padx=(0, 8) if col == 0 else (8, 0))
        parent.columnconfigure(col, weight=1)
        tk.Label(f, text=label, bg=CARD, fg=MUTED,
                 font=("Leelawadee UI", 13)).pack(anchor="w")
        e = tk.Entry(f, relief="flat", bg=CARD2, fg=TEXT,
                     insertbackground=TEXT, font=("Leelawadee UI", 15))
        e.insert(0, default); e.pack(fill="x", ipady=8, pady=(3, 0))
        setattr(self, attr, e)

    # ---------- right: posts + log ----------
    def _right(self, parent):
        wrap = tk.Frame(parent, bg=BG)
        wrap.grid(row=0, column=1, sticky="nsew")
        wrap.rowconfigure(1, weight=1)
        wrap.columnconfigure(0, weight=1)

        bar = tk.Frame(wrap, bg=BG)
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        Pill(bar, "⬇  ดึงโพสต์", ACCENT, self.on_fetch, w=140).pack(side="left")
        tk.Button(bar, text="เลือกทั้งหมด", command=lambda: self._toggle(True),
                  relief="flat", bg=CARD2, fg=TEXT, font=("Leelawadee UI", 13),
                  cursor="hand2").pack(side="left", padx=6, ipadx=6, ipady=4)
        tk.Button(bar, text="ล้าง", command=lambda: self._toggle(False),
                  relief="flat", bg=CARD2, fg=TEXT, font=("Leelawadee UI", 13),
                  cursor="hand2").pack(side="left", ipadx=6, ipady=4)
        tk.Button(bar, text="⟳ โหลดรายงานโพสต์", command=self.load_post_reports,
                  relief="flat", bg=CARD2, fg=TEXT, font=("Leelawadee UI", 13),
                  cursor="hand2").pack(side="left", padx=6, ipadx=6, ipady=4)
        self.lbl_count = tk.Label(bar, text="0 โพสต์", bg=BG, fg=MUTED,
                                  font=("Leelawadee UI", 14))
        self.lbl_count.pack(side="left", padx=10)
        Pill(bar, "🚀  สร้างแอด", ACCENT2, self.on_create, w=150,
             fg="#04131a").pack(side="right")
        Pill(bar, "📊  รายงาน", "#6c5ce7", self.open_report, w=130).pack(side="right", padx=(0, 8))
        Pill(bar, "⚙️  กฎสเกล", "#e67e22", self.open_scaler, w=130).pack(side="right", padx=(0, 8))

        # รายการโพสต์
        c, inner = card(wrap, pad=6)
        c.grid(row=1, column=0, sticky="nsew")
        canvas = tk.Canvas(inner, bg=CARD, highlightthickness=0)
        sb = ttk.Scrollbar(inner, orient="vertical", command=canvas.yview)
        self.post_frame = tk.Frame(canvas, bg=CARD)
        self.post_frame.bind("<Configure>",
                             lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        self._cwin = canvas.create_window((0, 0), window=self.post_frame, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(self._cwin, width=e.width))
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        # progress + log
        self.prog = ttk.Progressbar(wrap, mode="determinate")
        self.prog.grid(row=2, column=0, sticky="ew", pady=(8, 4))
        self.log = scrolledtext.ScrolledText(wrap, height=8, state="disabled",
                                             bg="#0b0f18", fg=TEXT, relief="flat",
                                             font=("Leelawadee UI", 13), insertbackground=TEXT)
        self.log.grid(row=3, column=0, sticky="ew")

    # ---------- utils ----------
    def logline(self, msg, color=TEXT):
        self.log.configure(state="normal")
        self.log.insert("end", msg + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _toggle(self, v):
        for var in self.post_vars:
            var.set(v)
        self._update_count()

    def _update_count(self):
        n = sum(1 for v in self.post_vars if v.get())
        self.lbl_count.config(text=f"เลือก {n}/{len(self.posts)} โพสต์")

    # ---------- fetch ----------
    def on_fetch(self):
        token, page = self.e_token.get().strip(), self.e_page.get().strip()
        if not token or not page:
            return messagebox.showwarning("ขาดข้อมูล", "กรอก Access Token และ Page ID ก่อน")
        try:
            n = int(self.e_fetch.get())
        except ValueError:
            n = 150
        self.logline(f"กำลังดึงโพสต์ (สูงสุด {n})...")
        threading.Thread(target=self._fetch_worker, args=(token, page, n),
                         daemon=True).start()

    def _fetch_worker(self, token, page, n):
        try:
            posts = fetch_posts(token, page, limit=n)
        except Exception as e:
            return self.logline(f"❌ ดึงโพสต์ไม่สำเร็จ: {e}")
        self.posts = posts
        self.after(0, self._render)
        self.logline(f"✅ ดึงมา {len(posts)} โพสต์")

    def _render(self):
        for w in self.post_frame.winfo_children():
            w.destroy()
        self.post_vars = []
        self.post_reports = {}   # post_id -> label รายงานท้ายแถว
        for idx, p in enumerate(self.posts):
            var = tk.BooleanVar(value=False)
            var.trace_add("write", lambda *_: self._update_count())
            self.post_vars.append(var)
            bgc = CARD if idx % 2 == 0 else CARD2
            rowf = tk.Frame(self.post_frame, bg=bgc)
            rowf.pack(fill="x", padx=4, pady=1)
            msg = (p.get("message") or "(ไม่มีข้อความ)").replace("\n", " ")
            if len(msg) > 38:
                msg = msg[:38] + "…"
            date = (p.get("created_time") or "")[:10]
            cbtn = tk.Checkbutton(rowf, variable=var, bg=bgc, selectcolor=ACCENT,
                                  activebackground=bgc)
            cbtn.pack(side="left")
            # เลขลำดับโพสต์
            tk.Label(rowf, text=f"{idx+1:>3}.", bg=bgc, fg="#6c7a99",
                     font=("Leelawadee UI", 12), width=4,
                     anchor="e").pack(side="left", padx=(0, 4))
            tk.Label(rowf, text=date, bg=bgc, fg=ACCENT,
                     font=("Leelawadee UI", 13)).pack(side="left", padx=(0, 8))
            # ช่องรายงานท้ายแถว (ต้อง pack ก่อน msg ที่ expand)
            rep = tk.Label(rowf, text="— ยังไม่มีแอด", bg=bgc, fg=MUTED,
                           width=74, anchor="e", font=("Leelawadee UI", 12))
            rep.pack(side="right", padx=(6, 6))
            self.post_reports[p["id"]] = rep
            tk.Label(rowf, text=msg, bg=bgc, fg=TEXT, anchor="w",
                     font=("Leelawadee UI", 14)).pack(side="left", fill="x", expand=True)
        self._update_count()
        # โหลดรายงานต่อโพสต์อัตโนมัติ
        self.after(300, self.load_post_reports)

    # ---------- create ----------
    def on_create(self):
        sel = [p for p, v in zip(self.posts, self.post_vars) if v.get()]
        if not sel:
            return messagebox.showwarning("ยังไม่เลือก", "ติ๊กโพสต์อย่างน้อย 1 โพสต์")
        cfg = self._cfg()
        if not cfg:
            return
        mode = "แยกแคมเปญ (1:1)" if cfg["split"] else "รวมแคมเปญเดียว"
        est = cfg["budget_baht"] * len(sel)
        if not messagebox.askyesno("ยืนยัน",
                f"สร้างแอด {len(sel)} โพสต์\nโครงสร้าง: {mode}\n"
                f"งบ/วันต่อโพสต์ {cfg['budget_baht']} บาท\n"
                f"➜ งบรวม ~{est:,} บาท/วัน\nสถานะ {cfg['status']}\n\n"
                f"จำนวนมากอาจใช้เวลาหลายนาที/ติด rate limit\nดำเนินการ?"):
            return
        self.prog["value"] = 0
        self.prog["maximum"] = len(sel)
        threading.Thread(target=self._create_worker, args=(sel, cfg),
                         daemon=True).start()

    # ---------- จำค่า ----------
    def save_settings(self):
        data = {
            "token": self.e_token.get().strip(),
            "acct": self.e_acct.get().strip(),
            "page": self.e_page.get().strip(),
            "ident": self.e_ident.get().strip(),
            "budget": self.e_budget.get().strip(),
            "fetch": self.e_fetch.get().strip(),
            "age_min": self.e_age_min.get().strip(),
            "age_max": self.e_age_max.get().strip(),
            "obj": self.cb_obj.current(),
            "status": self.cb_status.current(),
            "split": self.var_split.get(),
            "gender": self.cb_gender.current(),
            "country": self.e_country.get().strip(),
            "plat_fb": self.var_fb.get(),
            "plat_ig": self.var_ig.get(),
            "adv": self.var_adv.get(),
            "optim": self.cb_optim.current(),
            "budlevel": self.cb_budlevel.current(),
            "budshare": self.var_budshare.get(),
        }
        try:
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            self.lbl_saved.config(text="✅ บันทึกแล้ว")
            self.after(3000, lambda: self.lbl_saved.config(text=""))
        except Exception as e:
            messagebox.showerror("บันทึกไม่สำเร็จ", str(e))

    def load_settings(self):
        if not os.path.exists(SETTINGS_FILE):
            return
        try:
            with open(SETTINGS_FILE, encoding="utf-8") as f:
                d = json.load(f)
        except Exception:
            return
        def setv(entry, val):
            if val not in (None, ""):
                entry.delete(0, "end"); entry.insert(0, str(val))
        setv(self.e_token, d.get("token"))
        setv(self.e_acct, d.get("acct"))
        setv(self.e_page, d.get("page"))
        setv(self.e_ident, d.get("ident"))
        setv(self.e_budget, d.get("budget"))
        setv(self.e_fetch, d.get("fetch"))
        setv(self.e_age_min, d.get("age_min"))
        setv(self.e_age_max, d.get("age_max"))
        if isinstance(d.get("obj"), int):
            self.cb_obj.current(d["obj"])
        if isinstance(d.get("status"), int):
            self.cb_status.current(d["status"])
        if "split" in d:
            self.var_split.set(bool(d["split"]))
        if isinstance(d.get("gender"), int):
            self.cb_gender.current(d["gender"])
        setv(self.e_country, d.get("country"))
        if "plat_fb" in d: self.var_fb.set(bool(d["plat_fb"]))
        if "plat_ig" in d: self.var_ig.set(bool(d["plat_ig"]))
        if "adv" in d: self.var_adv.set(bool(d["adv"]))
        if isinstance(d.get("optim"), int):
            self.cb_optim.current(d["optim"])
        if isinstance(d.get("budlevel"), int):
            self.cb_budlevel.current(d["budlevel"])
        if "budshare" in d: self.var_budshare.set(bool(d["budshare"]))

    # ---------- อัปเดตอัตโนมัติ ----------
    def check_update(self, silent=False):
        if not UPDATE_PYW_URL:
            if not silent:
                messagebox.showinfo("อัปเดต",
                    "ยังไม่ได้ตั้งค่าลิงก์อัปเดต\n(ผู้สร้างต้องใส่ UPDATE_PYW_URL ในโค้ดก่อน)")
            return
        threading.Thread(target=self._update_worker, args=(silent,), daemon=True).start()

    @staticmethod
    def _ver_tuple(s):
        try:
            return tuple(int(x) for x in str(s).strip().split("."))
        except Exception:
            return (0,)

    def _update_worker(self, silent):
        import re
        try:
            r = requests.get(UPDATE_PYW_URL, timeout=30)
            r.raise_for_status()
            remote_text = r.text
            m = re.search(r'VERSION\s*=\s*"([\d.]+)"', remote_text)
            remote_ver = m.group(1) if m else None
        except Exception as e:
            if not silent:
                self.after(0, lambda: messagebox.showerror("อัปเดตไม่สำเร็จ",
                    f"เชื่อมต่อลิงก์อัปเดตไม่ได้:\n{e}"))
            return
        if not remote_ver:
            if not silent:
                self.after(0, lambda: messagebox.showwarning("อัปเดต",
                    "อ่านเวอร์ชันจากไฟล์ล่าสุดไม่ได้"))
            return
        if self._ver_tuple(remote_ver) <= self._ver_tuple(VERSION):
            if not silent:
                self.after(0, lambda: messagebox.showinfo("อัปเดต",
                    f"เป็นเวอร์ชันล่าสุดแล้ว (v{VERSION})"))
            return
        # มีเวอร์ชันใหม่
        self.after(0, lambda: self._do_update(remote_text, remote_ver))

    def _do_update(self, remote_text, remote_ver):
        if not messagebox.askyesno("มีเวอร์ชันใหม่",
                f"พบเวอร์ชันใหม่ v{remote_ver} (ของคุณ v{VERSION})\nอัปเดตเลยไหม?"):
            return
        frozen = getattr(sys, "frozen", False)
        if not frozen:
            # .pyw : เขียนทับไฟล์ตัวเอง แล้วรีสตาร์ท
            try:
                path = os.path.abspath(sys.argv[0])
                with open(path, "w", encoding="utf-8") as f:
                    f.write(remote_text)
            except Exception as e:
                return messagebox.showerror("อัปเดตไม่สำเร็จ", str(e))
            messagebox.showinfo("อัปเดตแล้ว",
                f"อัปเดตเป็น v{remote_ver} แล้ว\nโปรแกรมจะเปิดใหม่")
            try:
                os.execl(sys.executable, sys.executable, path)
            except Exception:
                self.destroy()
        else:
            # .exe : ดาวน์โหลด exe ใหม่ แล้วสลับไฟล์ตอนรีสตาร์ท
            if not UPDATE_EXE_URL:
                webbrowser.open(UPDATE_PYW_URL)
                return messagebox.showinfo("ดาวน์โหลดเวอร์ชันใหม่",
                    "เปิดลิงก์ดาวน์โหลดให้แล้ว โหลดไฟล์ใหม่มาแทนที่ไฟล์เดิมได้เลย")
            try:
                cur = sys.executable
                newf = cur + ".new"
                with requests.get(UPDATE_EXE_URL, stream=True, timeout=120) as resp:
                    resp.raise_for_status()
                    with open(newf, "wb") as f:
                        for chunk in resp.iter_content(1 << 16):
                            f.write(chunk)
                bat = cur + ".update.bat"
                with open(bat, "w", encoding="utf-8") as f:
                    f.write("@echo off\r\ntimeout /t 2 /nobreak >nul\r\n"
                            f'move /y "{newf}" "{cur}" >nul\r\n'
                            f'start "" "{cur}"\r\ndel "%~f0"\r\n')
                import subprocess
                subprocess.Popen(["cmd", "/c", bat],
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                self.destroy()
            except Exception as e:
                messagebox.showerror("อัปเดตไม่สำเร็จ", str(e))

    # ---------- รายงานต่อโพสต์ ----------
    def load_post_reports(self):
        token = self.e_token.get().strip()
        acct = self.e_acct.get().strip()
        if not token or not acct.startswith("act_") or not getattr(self, "post_reports", None):
            return
        threading.Thread(target=self._post_reports_worker, args=(token, acct),
                         daemon=True).start()

    def _paged(self, path, token, params):
        """ดึงข้อมูลทุกหน้า (paging)"""
        out, url = [], None
        p = dict(params)
        while True:
            if url:
                data = requests.get(url, timeout=60).json()
                if "error" in data:
                    break
            else:
                data = api_get(path, token, p)
            out.extend(data.get("data", []))
            url = data.get("paging", {}).get("next")
            if not url or len(out) > 5000:
                break
            time.sleep(0.2)
        return out

    def _post_reports_worker(self, token, acct):
        step = "เริ่ม"
        ad_story, ad_adset, post_adsets, budget_of, agg = {}, {}, {}, {}, {}
        def blank():
            return {"spend": 0.0, "impr": 0, "clicks": 0, "lclicks": 0, "ads": 0}
        try:
            # 1) แอดทั้งหมด -> map ad_id : story_id (โพสต์) + adset ของแต่ละแอด
            step = "ดึงรายการแอด (ads)"
            ads = self._paged(f"{acct}/ads", token, {
                "fields": "id,adset_id,effective_object_story_id,"
                          "creative{effective_object_story_id}",
                "limit": 200})
            for a in ads:
                if not isinstance(a, dict):
                    continue
                sid = a.get("effective_object_story_id") or \
                      (a.get("creative") or {}).get("effective_object_story_id")
                aid = a.get("id")
                if sid and aid:
                    ad_story[aid] = sid
                    if a.get("adset_id"):
                        ad_adset[aid] = a["adset_id"]
                        post_adsets.setdefault(sid, set()).add(a["adset_id"])
            # งบประมาณต่อวันของแต่ละชุดโฆษณา (หน่วยสตางค์ -> บาท)
            step = "ดึงงบชุดโฆษณา (adsets)"
            adsets = self._paged(f"{acct}/adsets", token,
                                 {"fields": "id,daily_budget", "limit": 200})
            for s in adsets:
                if isinstance(s, dict) and s.get("id"):
                    budget_of[s["id"]] = float(s.get("daily_budget", 0) or 0) / 100
            # 2) insights ระดับแอด -> ad_id : ตัวเลข
            step = "ดึงผล (insights)"
            ins = self._paged(f"{acct}/insights", token, {
                "level": "ad", "date_preset": "maximum",
                "fields": "ad_id,spend,impressions,clicks,inline_link_clicks",
                "limit": 200})
            # 3) รวมตาม story_id (โพสต์)
            step = "รวมผล"
            for r in ins:
                if not isinstance(r, dict):
                    continue
                sid = ad_story.get(r.get("ad_id"))
                if not sid:
                    continue
                a = agg.setdefault(sid, blank())
                a["spend"] += float(r.get("spend", 0) or 0)
                a["impr"] += int(float(r.get("impressions", 0) or 0))
                a["clicks"] += int(float(r.get("clicks", 0) or 0))
                a["lclicks"] += int(float(r.get("inline_link_clicks", 0) or 0))
            for aid, sid in ad_story.items():
                agg.setdefault(sid, blank())
                agg[sid]["ads"] += 1
        except Exception as e:
            msg = f"{type(e).__name__}: {e}" if str(e) else type(e).__name__
            return self.after(0, lambda: self.logline(
                f"โหลดรายงานโพสต์ไม่สำเร็จ (ขั้น: {step}): {msg}"))

        def apply():
            for pid, lbl in self.post_reports.items():
                a = agg.get(pid)
                if not a:
                    lbl.config(text="— ยังไม่มีแอด", fg=MUTED)
                else:
                    budget = sum(budget_of.get(s, 0) for s in post_adsets.get(pid, []))
                    cpl = (a["spend"] / a["lclicks"]) if a["lclicks"] else 0
                    cpl_txt = f'฿{cpl:,.2f}/คลิกลิงก์' if a["lclicks"] else "—/คลิกลิงก์"
                    lbl.config(
                        text=f'฿{budget:,.0f} งบ/วัน · ต้นทุน {cpl_txt} · '
                             f'{a["lclicks"]:,} การคลิกลิงก์ · '
                             f'{a["impr"]:,} อิมเพรสชัน · ฿{a["spend"]:,.0f} ใช้จ่ายไป',
                        fg=OKC if a["spend"] > 0 else TEXT)
        self.after(0, apply)

    # ---------- กฎสเกลแอดอัตโนมัติ ----------
    def open_scaler(self):
        token = self.e_token.get().strip()
        acct = self.e_acct.get().strip()
        if not token or not acct.startswith("act_"):
            return messagebox.showwarning("ขาดข้อมูล", "กรอก Access Token + Ad Account ID ก่อน")

        win = tk.Toplevel(self); win.title("กฎสเกลแอดอัตโนมัติ")
        win.geometry("860x620"); win.configure(bg=BG)

        tk.Label(win, text="⚙️ กฎสเกลแอดอัตโนมัติ", bg=BG, fg=TEXT,
                 font=("Leelawadee UI", 17, "bold")).pack(anchor="w", padx=16, pady=(14, 2))
        tk.Label(win, text="ตรวจทุกชุดโฆษณา: ต้นทุนแพงเกิน → ปิดแอด / ต้นทุนดี → เพิ่มงบตาม %",
                 bg=BG, fg=MUTED, font=("Leelawadee UI", 12)).pack(anchor="w", padx=16)

        cfgf, inner = card(win); cfgf.pack(fill="x", padx=16, pady=10)
        def field(parent, label, default, w=10):
            f = tk.Frame(parent, bg=CARD); f.pack(side="left", padx=(0, 16))
            tk.Label(f, text=label, bg=CARD, fg=MUTED,
                     font=("Leelawadee UI", 11)).pack(anchor="w")
            e = tk.Entry(f, width=w, relief="flat", bg=CARD2, fg=TEXT,
                         insertbackground=TEXT, font=("Leelawadee UI", 13))
            e.insert(0, default); e.pack(ipady=6, pady=(3, 0))
            return e
        row1 = tk.Frame(inner, bg=CARD); row1.pack(fill="x")
        e_maxcpc = field(row1, "ต้นทุน/คลิกลิงก์ สูงสุด (฿)", "2.00")
        e_pct = field(row1, "ต้นทุนดี → เพิ่มงบ (%)", "20")
        e_minspend = field(row1, "ใช้จ่ายขั้นต่ำก่อนตัดสิน (฿)", "50")

        row2 = tk.Frame(inner, bg=CARD); row2.pack(fill="x", pady=(10, 0))
        tk.Label(row2, text="ช่วงเวลาที่ใช้ตัดสิน", bg=CARD, fg=MUTED,
                 font=("Leelawadee UI", 11)).pack(side="left")
        cb_period = ttk.Combobox(row2, state="readonly", width=12, values=[
            "วันนี้", "เมื่อวาน", "3 วันล่าสุด", "7 วันล่าสุด"])
        cb_period.current(3); cb_period.pack(side="left", padx=8)
        pmap = {"วันนี้": "today", "เมื่อวาน": "yesterday",
                "3 วันล่าสุด": "last_3d", "7 วันล่าสุด": "last_7d"}
        var_dry = tk.BooleanVar(value=True)
        tk.Checkbutton(row2, text="ทดลองดูก่อน (ไม่แก้จริง)", variable=var_dry,
                       bg=CARD, fg=TEXT, selectcolor=CARD2, activebackground=CARD,
                       activeforeground=TEXT, font=("Leelawadee UI", 12)).pack(side="left", padx=16)

        log = scrolledtext.ScrolledText(win, height=16, state="disabled", bg="#0b0f18",
                                        fg=TEXT, relief="flat", font=("Leelawadee UI", 11))
        log.pack(fill="both", expand=True, padx=16, pady=8)
        def logline(m):
            log.configure(state="normal"); log.insert("end", m + "\n")
            log.see("end"); log.configure(state="disabled")

        def run():
            try:
                maxcpc = float(e_maxcpc.get()); pct = float(e_pct.get())
                minspend = float(e_minspend.get())
            except ValueError:
                return messagebox.showerror("ค่าไม่ถูกต้อง", "ตรวจตัวเลขให้ถูก")
            dry = var_dry.get()
            preset = pmap.get(cb_period.get(), "last_7d")
            log.configure(state="normal"); log.delete("1.0", "end"); log.configure(state="disabled")
            logline(f"เริ่มตรวจ (ช่วง {cb_period.get()}) "
                    f"{'[ทดลอง ไม่แก้จริง]' if dry else '[แก้จริง]'}")
            threading.Thread(target=self._scaler_worker_impl,
                             args=(token, acct, maxcpc, pct, minspend, preset, dry, logline),
                             daemon=True).start()

        Pill(win, "▶  ตรวจ & ปรับ", ACCENT2, run, w=170, fg="#04131a").pack(pady=(0, 12))

    def _scaler_worker_impl(self, token, acct, maxcpc, pct, minspend, preset, dry, logline):
        try:
            adsets = self._paged(f"{acct}/adsets", token,
                                 {"fields": "id,name,daily_budget,status,effective_status",
                                  "limit": 200})
            ins = self._paged(f"{acct}/insights", token,
                              {"level": "adset", "date_preset": preset,
                               "fields": "adset_id,spend,inline_link_clicks", "limit": 200})
        except Exception as e:
            return self.after(0, lambda: logline(f"❌ ดึงข้อมูลไม่สำเร็จ: {e}"))
        stat = {r.get("adset_id"): r for r in ins}
        paused = scaled = skip = 0
        for a in adsets:
            aid = a["id"]; name = a.get("name", aid)
            if a.get("status") != "ACTIVE":
                continue
            s = stat.get(aid, {})
            spend = float(s.get("spend", 0) or 0)
            clicks = int(float(s.get("inline_link_clicks", 0) or 0))
            if spend < minspend:
                skip += 1
                self.after(0, lambda n=name, sp=spend: logline(
                    f"⏭ {n}: ใช้จ่าย ฿{sp:,.0f} ยังน้อย ข้ามไว้ก่อน"))
                continue
            cpc = (spend / clicks) if clicks else 9e9
            cpc_txt = f"฿{cpc:,.2f}" if clicks else "ไม่มีคลิก"
            try:
                if cpc > maxcpc:   # แพงเกิน -> ปิด
                    if not dry:
                        api_post(aid, token, {"status": "PAUSED"})
                    paused += 1
                    self.after(0, lambda n=name, c=cpc_txt: logline(
                        f"🔴 ปิด {n}: ต้นทุน/คลิก {c} > เป้า (แพงเกิน)"))
                else:              # ดี -> เพิ่มงบ
                    old = float(a.get("daily_budget", 0) or 0)
                    new = int(round(old * (1 + pct / 100)))
                    if not dry and old > 0:
                        api_post(aid, token, {"daily_budget": new})
                    scaled += 1
                    self.after(0, lambda n=name, c=cpc_txt, o=old, nw=new: logline(
                        f"🟢 เพิ่มงบ {n}: ต้นทุน/คลิก {c} (ดี) "
                        f"฿{o/100:,.0f} → ฿{nw/100:,.0f}/วัน"))
            except Exception as e:
                self.after(0, lambda n=name, er=e: logline(f"❌ {n}: {er}"))
            time.sleep(0.5)
        self.after(0, lambda: logline(
            f"\nเสร็จ: ปิด {paused} · เพิ่มงบ {scaled} · ข้าม {skip}"
            + ("  (ทดลอง — ยังไม่แก้จริง)" if dry else "")))

    # ---------- รายงาน ----------
    def open_report(self):
        token = self.e_token.get().strip()
        acct = self.e_acct.get().strip()
        if not token or not acct.startswith("act_"):
            return messagebox.showwarning("ขาดข้อมูล", "กรอก Access Token และ Ad Account ID ก่อน")

        win = tk.Toplevel(self)
        win.title("รายงานผลโฆษณา")
        win.geometry("1000x620")
        win.configure(bg=BG)

        top = tk.Frame(win, bg=BG); top.pack(fill="x", padx=16, pady=12)
        tk.Label(top, text="📊 รายงานผลโฆษณา", bg=BG, fg=TEXT,
                 font=("Leelawadee UI", 18, "bold")).pack(side="left")
        tk.Label(top, text="ช่วงเวลา", bg=BG, fg=MUTED,
                 font=("Leelawadee UI", 13)).pack(side="left", padx=(20, 4))
        cb = ttk.Combobox(top, state="readonly", width=14, values=[
            "วันนี้", "7 วันล่าสุด", "30 วันล่าสุด", "ทั้งหมด"])
        cb.current(1); cb.pack(side="left")
        preset_map = {"วันนี้": "today", "7 วันล่าสุด": "last_7d",
                      "30 วันล่าสุด": "last_30d", "ทั้งหมด": "maximum"}

        summary = tk.Label(win, text="กำลังโหลด...", bg=BG, fg=ACCENT2,
                           font=("Leelawadee UI", 15, "bold"))
        summary.pack(anchor="w", padx=16)

        cols = ("campaign", "spend", "impr", "reach", "clicks", "cpc", "ctr")
        heads = {"campaign": "แคมเปญ", "spend": "ใช้จ่าย (฿)", "impr": "อิมเพรสชัน",
                 "reach": "เข้าถึง", "clicks": "คลิก", "cpc": "ต้นทุน/คลิก", "ctr": "CTR %"}
        widths = {"campaign": 340, "spend": 110, "impr": 110, "reach": 110,
                  "clicks": 90, "cpc": 100, "ctr": 90}
        tree = ttk.Treeview(win, columns=cols, show="headings", height=18)
        for c in cols:
            tree.heading(c, text=heads[c])
            tree.column(c, width=widths[c], anchor="w" if c == "campaign" else "e")
        tree.pack(fill="both", expand=True, padx=16, pady=8)

        def load():
            for r in tree.get_children():
                tree.delete(r)
            summary.config(text="กำลังโหลด...")
            threading.Thread(target=worker, args=(preset_map[cb.get()],),
                             daemon=True).start()

        def worker(preset):
            try:
                data = api_get(f"{acct}/insights", token, {
                    "level": "campaign",
                    "fields": "campaign_name,spend,impressions,reach,clicks,cpc,ctr",
                    "date_preset": preset, "limit": 500})
                rows = data.get("data", [])
            except Exception as e:
                return self.after(0, lambda: summary.config(
                    text=f"โหลดไม่สำเร็จ: {e}", fg=DANGER))
            tot_spend = sum(float(r.get("spend", 0) or 0) for r in rows)
            tot_impr = sum(int(float(r.get("impressions", 0) or 0)) for r in rows)
            tot_clicks = sum(int(float(r.get("clicks", 0) or 0)) for r in rows)

            def fill():
                for r in rows:
                    tree.insert("", "end", values=(
                        r.get("campaign_name", "-"),
                        f'{float(r.get("spend",0) or 0):,.2f}',
                        f'{int(float(r.get("impressions",0) or 0)):,}',
                        f'{int(float(r.get("reach",0) or 0)):,}',
                        f'{int(float(r.get("clicks",0) or 0)):,}',
                        f'{float(r.get("cpc",0) or 0):,.2f}',
                        f'{float(r.get("ctr",0) or 0):,.2f}'))
                summary.config(
                    text=f"รวม {len(rows)} แคมเปญ  |  ใช้จ่าย ฿{tot_spend:,.2f}  "
                         f"|  อิมเพรสชัน {tot_impr:,}  |  คลิก {tot_clicks:,}",
                    fg=ACCENT2)
            self.after(0, fill)

        cb.bind("<<ComboboxSelected>>", lambda e: load())
        Pill(top, "⟳ รีเฟรช", ACCENT, load, w=100).pack(side="left", padx=10)
        load()

    def _cfg(self):
        try:
            budget = int(float(self.e_budget.get()))
            cfg = {
                "token": self.e_token.get().strip(),
                "acct": self.e_acct.get().strip(),
                "page": self.e_page.get().strip(),
                "objective": self.cb_obj.get().split(" ")[0],
                "budget_baht": budget, "budget_minor": budget * 100,
                "age_min": int(self.e_age_min.get()),
                "age_max": int(self.e_age_max.get()),
                "status": self.cb_status.get().split(" ")[0],
                "split": self.var_split.get(),
                "ident": self.e_ident.get().strip(),
                "gender": self.cb_gender.current(),      # 0=ทุกเพศ 1=ชาย 2=หญิง
                "country": (self.e_country.get().strip() or "TH").upper(),
                "plat_fb": self.var_fb.get(),
                "plat_ig": self.var_ig.get(),
                "adv": self.var_adv.get(),
                "optim": self.cb_optim.get().split(" ")[0],  # "อัตโนมัติ" หรือ CODE
                "budget_level": "campaign" if self.cb_budlevel.current() == 1 else "adset",
                "budget_share": self.var_budshare.get(),
            }
        except ValueError:
            messagebox.showerror("ค่าไม่ถูกต้อง", "ตรวจงบ/อายุ ให้เป็นตัวเลข")
            return None
        if not cfg["plat_fb"] and not cfg["plat_ig"]:
            messagebox.showerror("ขาดแพลตฟอร์ม", "เลือกอย่างน้อย 1 แพลตฟอร์ม (Facebook/Instagram)")
            return None
        if not cfg["token"] or not cfg["acct"].startswith("act_") or not cfg["page"]:
            messagebox.showerror("ขาดข้อมูล", "ตรวจ Token / Ad Account (act_...) / Page ID")
            return None
        self.save_settings()   # จำค่าอัตโนมัติเมื่อยิงแอด
        return cfg

    def _create_worker(self, posts, cfg):
        token, acct = cfg["token"], cfg["acct"]
        is_msg = cfg["objective"] == "OUTCOME_ENGAGEMENT"
        split = cfg["split"]
        stamp = time.strftime("%Y-%m-%d %H:%M")
        plats = []
        if cfg.get("plat_fb", True): plats.append("facebook")
        if cfg.get("plat_ig", False): plats.append("instagram")
        if not plats: plats = ["facebook"]
        targeting = {"geo_locations": {"countries": [cfg.get("country", "TH")]},
                     "age_min": cfg["age_min"], "age_max": cfg["age_max"],
                     "publisher_platforms": plats,   # ไม่ล็อกตำแหน่ง = ใช้ครบทุกที่
                     "targeting_automation": {"advantage_audience": 1 if cfg.get("adv") else 0}}
        if cfg.get("gender"):   # 1=ชาย 2=หญิง (0=ทุกเพศ ไม่ต้องใส่)
            targeting["genders"] = [cfg["gender"]]

        # ชื่อเพจ ใช้เป็นผู้ลงโฆษณา/ผู้รับผลประโยชน์ (DSA) ที่ API บังคับ
        try:
            page_name = api_get(cfg["page"], token, {"fields": "name"}).get("name", "")
        except Exception:
            page_name = ""

        cbo = cfg.get("budget_level") == "campaign"   # งบระดับแคมเปญ (CBO)

        # แชร์งบชุดโฆษณา ใช้ได้เฉพาะงบระดับชุดโฆษณา (ไม่ใช่ CBO)
        share_budget = "true" if (cfg.get("budget_share") and not cbo) else "false"

        def campaign_params(name):
            p = {"name": name, "objective": cfg["objective"], "status": cfg["status"],
                 "special_ad_categories": "[]",
                 "is_adset_budget_sharing_enabled": share_budget}
            if cbo:   # ใส่งบที่ระดับแคมเปญ
                p["daily_budget"] = cfg["budget_minor"]
                p["bid_strategy"] = "LOWEST_COST_WITHOUT_CAP"
            return p

        shared = None
        if not split:
            try:
                shared = api_post(f"{acct}/campaigns", token,
                                  campaign_params(f"AutoAds {stamp}"))["id"]
                self.logline(f"สร้างแคมเปญรวม {shared}")
            except Exception as e:
                return self.logline(f"❌ สร้างแคมเปญไม่สำเร็จ: {e}")

        ok = 0
        for i, p in enumerate(posts, 1):
            osid = p["id"]
            try:
                camp_id = shared
                if split:
                    camp_id = api_post(f"{acct}/campaigns", token,
                                       campaign_params(f"AutoAds {stamp} #{i}"))["id"]
                # เป้าหมายการ optimize: ใช้ที่ผู้ใช้เลือก หรืออัตโนมัติตามวัตถุประสงค์
                optim = cfg.get("optim", "อัตโนมัติ")
                if optim in ("อัตโนมัติ", "", None):
                    optim = "CONVERSATIONS" if is_msg else "LINK_CLICKS"
                ap = {"name": f"AdSet post-{i}", "campaign_id": camp_id,
                      "billing_event": "IMPRESSIONS",
                      "optimization_goal": optim,
                      "targeting": json.dumps(targeting), "status": cfg["status"]}
                if not cbo:   # งบระดับชุดโฆษณา -> ใส่งบ+กลยุทธ์ที่ ad set
                    ap["daily_budget"] = cfg["budget_minor"]
                    ap["bid_strategy"] = "LOWEST_COST_WITHOUT_CAP"
                if page_name:   # ผู้ลงโฆษณา/ผู้รับผลประโยชน์ (DSA - สำหรับ EU)
                    ap["dsa_beneficiary"] = page_name
                    ap["dsa_payor"] = page_name
                if cfg["ident"]:   # กฎโฆษณาไทย: ต้องใช้ identity ที่ยืนยันแล้ว
                    ap["regional_regulated_categories"] = json.dumps(["THAILAND_UNIVERSAL"])
                    ap["regional_regulation_identities"] = json.dumps({
                        "universal_beneficiary": cfg["ident"],
                        "universal_payer": cfg["ident"]})
                if is_msg:
                    ap["destination_type"] = "MESSENGER"
                    ap["promoted_object"] = json.dumps({"page_id": cfg["page"]})
                adset = api_post(f"{acct}/adsets", token, ap)
                if "id" not in adset:
                    raise RuntimeError("ADSET ไม่มี id: " + json.dumps(adset, ensure_ascii=False))
                cr = api_post(f"{acct}/adcreatives", token,
                              {"name": f"Creative post-{i}", "object_story_id": osid})
                if "id" not in cr:
                    raise RuntimeError("CREATIVE ไม่มี id: " + json.dumps(cr, ensure_ascii=False))
                ad = api_post(f"{acct}/ads", token,
                              {"name": f"Ad post-{i}", "adset_id": adset["id"],
                               "creative": json.dumps({"creative_id": cr["id"]}),
                               "status": cfg["status"]})
                if "id" not in ad:
                    raise RuntimeError("AD ไม่มี id: " + json.dumps(ad, ensure_ascii=False))
                ok += 1
                self.logline(f"✅ [{i}/{len(posts)}] ad {ad['id']}")
            except Exception as e:
                self.logline(f"❌ [{i}/{len(posts)}] {osid}: {e}")
            self.after(0, lambda v=i: self.prog.configure(value=v))
            time.sleep(1)

        self.logline(f"🎉 เสร็จ: สำเร็จ {ok}/{len(posts)}")
        if cfg["status"] == "PAUSED":
            self.logline("⚠️ แอดเป็น PAUSED — เข้า Ads Manager ตรวจแล้วค่อยเปิด")
        self.after(0, lambda: messagebox.showinfo("เสร็จแล้ว",
                   f"สร้างสำเร็จ {ok}/{len(posts)} โพสต์"))
        self.after(1500, self.refresh_dashboard)   # อัปเดตแดชบอร์ด
        self.after(2000, self.load_post_reports)    # อัปเดตรายงานต่อโพสต์


if __name__ == "__main__":
    app = App()
    try:
        style = ttk.Style(app)
        style.theme_use("clam")
        CBFIELD = "#2d3a57"   # พื้นช่องดรอปดาวน์ (สว่างขึ้นให้อ่านง่าย)
        style.configure("TCombobox", fieldbackground=CBFIELD, background=CBFIELD,
                        foreground="#ffffff", arrowcolor="#ffffff", relief="flat",
                        padding=6, font=("Leelawadee UI", 14, "bold"))
        # สำคัญ: readonly state ต้องตั้งสีแยก ไม่งั้นตัวหนังสือจางอ่านไม่ออก
        style.map("TCombobox",
                  fieldbackground=[("readonly", CBFIELD), ("focus", CBFIELD)],
                  foreground=[("readonly", "#ffffff"), ("focus", "#ffffff"),
                              ("disabled", MUTED)],
                  selectbackground=[("readonly", CBFIELD), ("focus", CBFIELD)],
                  selectforeground=[("readonly", "#ffffff"), ("focus", "#ffffff")],
                  arrowcolor=[("readonly", "#ffffff")])
        # รายการดรอปดาวน์ (listbox ที่เด้งลงมา)
        app.option_add("*TCombobox*Listbox.font", ("Leelawadee UI", 14))
        app.option_add("*TCombobox*Listbox.background", CBFIELD)
        app.option_add("*TCombobox*Listbox.foreground", "#ffffff")
        app.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
        app.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")
        style.configure("TProgressbar", background=ACCENT2, troughcolor=CARD2,
                        borderwidth=0)
        # ตารางรายงาน (ธีมมืด ฟอนต์ใหญ่)
        style.configure("Treeview", background=CARD, fieldbackground=CARD,
                        foreground=TEXT, rowheight=30, font=("Leelawadee UI", 13),
                        borderwidth=0)
        style.configure("Treeview.Heading", background=CARD2, foreground=TEXT,
                        font=("Leelawadee UI", 13, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", ACCENT)])
    except Exception:
        pass
    app.mainloop()
