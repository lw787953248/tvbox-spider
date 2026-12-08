# -*- coding: utf-8 -*-
"""
荣荣影视 TVBox 插件（通用影视聚合）
============================================================
基于苹果 CMS V10 标准 API（api.php/provide/vod），内置从荣荣影视
站点提取的 45 个普通影视采集源（已剔除站点内标注成人内容的源）。
仅提供播放工具，不内置任何影视资源；内容来自第三方采集站，
稳定性与合规性请自行判断，支持正版。

放置：作为 py 源放进 TVBox / 影视仓 的 spider 目录，
      配置 sites[].api 指向本文件，"type": "py"。
依赖：纯标准库（urllib / json / re / concurrent.futures），无需 pip。
============================================================
"""

import json
import re
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    from base.spider import Spider as _BaseSpider
except Exception:
    class _BaseSpider(object):
        pass

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")

# 内置采集源（名称, api 根地址）；只含普通影视源
SOURCES = [
    ('🎬荣荣影视专供1', 'https://cj.10010888.xyz/api.php/provide/vod'),
    ('🎬荣荣影视专供2', 'https://bf.xoxowin86cisyap.com/api.php/provide/vod/'),
    ('🎬荣荣影视专供3', 'https://360zy.com/api.php/provide/vod'),
    ('🎬荣荣影视专供4', 'https://api.okzyw.net/api.php/provide/vod'),
    ('🎬荣荣影视专供5', 'https://api.wujinapi.cc/api.php/provide/vod'),
    ('🎬荣荣影视专供6', 'https://api.guangsuapi.com/api.php/provide/vod'),
    ('🎬荣荣影视专供7', 'https://api.juliang.live/api/provide/vod'),
    ('🎬荣荣影视专供8', 'https://wolongzyw.com/api.php/provide/vod'),
    ('🎬荣荣影视专供9', 'https://api.maoyanapi.top/api.php/provide/vod'),
    ('🎬荣荣影视专供10', 'https://xsd.sdzyapi.com/api.php/provide/vod'),
    ('🎬荣荣影视专供11', 'https://cj.rycjapi.com/api.php/provide/vod'),
    ('🎬荣荣影视专供12', 'https://api.xinlangapi.com/xinlangapi.php/provide/vod'),
    ('🎬荣荣影视专供13', 'https://api.wujinapi.net/api.php/provide/vod'),
    ('🎬荣荣影视专供14', 'https://api.wsyzy.net/api.php/provide/vod'),
    ('🎬荣荣影视专供15', 'https://wwzy.tv/api.php/provide/vod'),
    ('🎬荣荣影视专供16', 'https://bfzyapi.com/api.php/provide/vod'),
    ('🎬荣荣影视专供17', 'https://jszyapi.com/api.php/provide/vod'),
    ('🎬荣荣影视专供18', 'https://api.niuniuzy.me/api.php/provide/vod'),
    ('🎬荣荣影视专供19', 'https://maoyanzy.com/api.php/provide/vod'),
    ('🎬荣荣影视专供20', 'http://caiji.dyttzyapi.com/api.php/provide/vod'),
    ('🎬荣荣影视专供21', 'https://suoniapi.com/api.php/provide/vod'),
    ('🎬荣荣影视专供22', 'https://www.hongniuzy2.com/api.php/provide/vod'),
    ('🎬荣荣影视专供23', 'https://www.hongniuzy3.com/api.php/provide/vod'),
    ('🎬荣荣影视专供24', 'https://caiji.maotaizy.cc/api.php/provide/vod'),
    ('🎬荣荣影视专供25', 'https://www.huyaapi.com/api.php/provide/vod'),
    ('🎬荣荣影视专供26', 'https://dbzy.tv/api.php/provide/vod'),
    ('🎬荣荣影视专供27', 'https://hhzyapi.com/api.php/provide/vod'),
    ('🎬荣荣影视专供28', 'https://subocaiji.com/api.php/provide/vod'),
    ('🎬荣荣影视专供29', 'https://cj.lziapi.com/api.php/provide/vod'),
    ('🎬荣荣影视专供30', 'https://jinyingzy.com/api.php/provide/vod'),
    ('🎬荣荣影视专供31', 'https://jyzyapi.com/provide/vod'),
    ('🎬荣荣影视专供32', 'https://sdzyapi.com/api.php/provide/vod'),
    ('🎬荣荣影视专供33', 'http://ffzy5.tv/api.php/provide/vod'),
    ('🎬荣荣影视专供34', 'https://api.ffzyapi.com/api.php/provide/vod'),
    ('🎬荣荣影视专供35', 'https://cj.ffzyapi.com/api.php/provide/vod'),
    ('🎬荣荣影视专供36', 'https://p2100.net/api.php/provide/vod'),
    ('🎬荣荣影视专供37', 'https://caiji.moduapi.cc/api.php/provide/vod'),
    ('🎬荣荣影视专供38', 'https://www.mdzyapi.com/api.php/provide/vod'),
    ('🎬荣荣影视专供39', 'https://cj.yayazy.net/api.php/provide/vod'),
    ('🎬荣荣影视专供40', 'https://iqiyizyapi.com/api.php/provide/vod'),
    ('🎬荣荣影视专供41', 'https://api.ukuapi88.com/api.php/provide/vod'),
    ('🎬荣荣影视专供42', 'https://caiji.kuaichezy.org/api.php/provide/vod'),
    ('🎬荣荣影视专供43', 'https://moovie.c2v2.com/api/vod'),
    ('🎬荣荣影视专供44', 'https://tyyszyapi.com/api.php/provide/vod'),
    ('🎬荣荣影视专供45', 'https://tyyszy.com/api.php/provide/vod'),
]

# 去重 API，保序
_seen = set()
SOURCES = [(n, a) for n, a in SOURCES if not (a in _seen or _seen.add(a))]

# 默认分类（苹果 CMS type_id 因站而异，用常见值 + 首页动态获取兜底）
DEFAULT_CLASSES = [
    ("1", "电影"), ("2", "电视剧"), ("3", "动漫"), ("4", "综艺"),
    ("6", "短剧"), ("9", "纪录片"), ("10", "音乐"),
]


def _http(url, timeout=12):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")


def _json(url, timeout=12):
    try:
        return json.loads(_http(url, timeout))
    except Exception:
        return {}


def _norm_api(api):
    a = api.strip().rstrip("/")
    return a


def _parse_play(text):
    """解析 vod_play_from / vod_play_url，返回 {线路名: [(集名, url), ...]}"""
    if not text:
        return {}
    froms = [x for x in re.split(r"\$\$\$", str(text)) if x]
    return froms


def _parse_play_url(text):
    """解析 play_url: '第1集$url#第2集$url#...' -> [(集名,url),...]"""
    out = []
    if not text:
        return out
    for seg in str(text).split("#"):
        seg = seg.strip()
        if not seg:
            continue
        if "$" in seg:
            name, _, url = seg.partition("$")
        else:
            name, url = seg, seg
        if url.startswith("http"):
            out.append((name.strip() or "播放", url.strip()))
    return out


class Spider(_BaseSpider):
    def init(self, extend=""):
        self.NAME = "荣荣影视"
        self.sources = list(SOURCES)
        self.search_limit = 12   # 搜索并发源数量（越大越慢但越全）
        self.timeout = 12
        try:
            if isinstance(extend, dict):
                cfg = extend
            elif isinstance(extend, str) and extend.strip().startswith("{"):
                cfg = json.loads(extend)
            else:
                cfg = {}
            if cfg.get("search_limit"):
                self.search_limit = int(cfg["search_limit"])
            if cfg.get("timeout"):
                self.timeout = int(cfg["timeout"])
        except Exception:
            pass
        return None

    def getName(self):
        return "荣荣影视"

    def version(self):
        return "rrys-1.0"

    def isVideoFormat(self, url):
        return bool(re.search(r"\.(mp4|mkv|avi|flv|m3u8|ts|mov)(?:[?#]|$)", str(url), re.I))

    def manualVideoCheck(self):
        return False

    # ---------- 首页 ----------
    def homeContent(self, filter=False):
        classes = list(DEFAULT_CLASSES)
        # 尝试从第一个可用源拿真实分类
        for _, api in self.sources[:3]:
            try:
                d = _json(_norm_api(api) + "?ac=videolist", self.timeout)
                cl = d.get("class") or []
                if cl:
                    classes = [(str(c.get("type_id")), str(c.get("type_name"))) for c in cl]
                    break
            except Exception:
                continue
        return {"class": [{"type_id": t, "type_name": n} for t, n in classes], "filters": {}}

    def homeVideoContent(self):
        return {"list": self._category_list("1", "1")}

    def _category_list(self, tid, pg):
        items = []
        # 用前几个源并发拉，聚合
        def fetch(api):
            try:
                d = _json(_norm_api(api) + "?ac=videolist&t=" + str(tid) + "&pg=" + str(pg), self.timeout)
                return d.get("list") or []
            except Exception:
                return []
        with ThreadPoolExecutor(max_workers=4) as ex:
            futs = [ex.submit(fetch, a) for _, a in self.sources[:5]]
            for f in as_completed(futs):
                for v in f.result() or []:
                    items.append({
                        "vod_id": str(v.get("vod_id", "")),
                        "vod_name": str(v.get("vod_name", "")),
                        "vod_pic": str(v.get("vod_pic") or ""),
                        "vod_remarks": str(v.get("vod_remarks") or ""),
                    })
        # 去重
        seen, uniq = set(), []
        for it in items:
            k = (it["vod_name"], it["vod_id"])
            if k not in seen:
                seen.add(k)
                uniq.append(it)
        return uniq

    def categoryContent(self, tid, pg="1", filter=True, extend=None):
        return {"list": self._category_list(tid, pg), "page": pg, "pagecount": 999, "limit": 60, "total": 9999}

    # ---------- 搜索 ----------
    def searchContent(self, key, quick=False, pg="1"):
        results = []
        srcs = self.sources[:self.search_limit]

        def fetch(name, api):
            try:
                u = _norm_api(api) + "?ac=videosearch&wd=" + urllib.parse.quote(str(key))
                d = _json(u, self.timeout)
                out = []
                for v in (d.get("list") or []):
                    src_idx = self.sources.index((name, api))
                    vid = "%d|%s" % (src_idx, v.get("vod_id", ""))
                    out.append({
                        "vod_id": vid,
                        "vod_name": str(v.get("vod_name", "")),
                        "vod_pic": str(v.get("vod_pic") or ""),
                        "vod_remarks": str(v.get("vod_remarks") or ""),
                        "type_name": str(v.get("type_name") or ""),
                    })
                return out
            except Exception:
                return []

        with ThreadPoolExecutor(max_workers=6) as ex:
            futs = [ex.submit(fetch, n, a) for n, a in srcs]
            for f in as_completed(futs):
                results.extend(f.result() or [])
        seen, uniq = set(), []
        for it in results:
            k = it["vod_name"]
            if k not in seen:
                seen.add(k)
                uniq.append(it)
        return {"list": uniq}

    # ---------- 详情 ----------
    def detailContent(self, ids):
        if not ids:
            return {"list": []}
        raw = str(ids[0]) if isinstance(ids, (list, tuple)) else str(ids)
        try:
            idx_s, vid = raw.split("|", 1)
            idx = int(idx_s)
        except Exception:
            return {"list": []}
        if idx < 0 or idx >= len(self.sources):
            return {"list": []}
        api = _norm_api(self.sources[idx][1])
        try:
            d = _json(api + "?ac=detail&ids=" + urllib.parse.quote(vid), self.timeout)
            lst = d.get("list") or []
            if not lst:
                return {"list": []}
            v = lst[0]
            froms = [x for x in re.split(r"\$\$\$", str(v.get("vod_play_from") or "")) if x]
            urls = [x for x in re.split(r"\$\$\$", str(v.get("vod_play_url") or "")) if x]
            play_from = "$$$".join(froms)
            play_url = "$$$".join(urls)
            vod = {
                "vod_id": raw,
                "vod_name": str(v.get("vod_name", "")),
                "vod_pic": str(v.get("vod_pic") or ""),
                "type_name": str(v.get("type_name") or ""),
                "vod_year": str(v.get("vod_year") or ""),
                "vod_area": str(v.get("vod_area") or ""),
                "vod_remarks": str(v.get("vod_remarks") or ""),
                "vod_actor": str(v.get("vod_actor") or ""),
                "vod_director": str(v.get("vod_director") or ""),
                "vod_content": str(v.get("vod_content") or ""),
                "vod_play_from": play_from,
                "vod_play_url": play_url,
            }
            return {"list": [vod]}
        except Exception:
            return {"list": []}

    # ---------- 播放 ----------
    def playerContent(self, flag, id, vipFlags):
        url = str(id or "").strip()
        if url.startswith("http"):
            return {"parse": 0, "playUrl": url, "url": url, "header": {"User-Agent": UA}}
        return {"parse": 0, "playUrl": "", "url": "", "header": {}}
