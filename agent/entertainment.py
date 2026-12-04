"""Durable daily counters for the shared entertainment quota and app groups."""
import csv
from datetime import datetime, timedelta, time
from pathlib import Path

from agent.enforcer import timezone_for

BROWSER_EXECUTABLES = frozenset({
    'chrome.exe', 'msedge.exe', 'firefox.exe', 'opera.exe', 'brave.exe',
    'coccoc.exe', 'browser.exe', 'vivaldi.exe', 'iexplore.exe',
})
DEFAULT_WEB_ENTERTAINMENT = frozenset({
    'youtube.com', 'youtu.be', 'youtubekids.com', 'music.youtube.com',
    'youtubei.googleapis.com', 'googlevideo.com', 'ytimg.com',
    'netflix.com', 'nflxvideo.net', 'disneyplus.com', 'spotify.com',
    'soundcloud.com', 'deezer.com', 'pandora.com', 'zingmp3.vn',
    'nhaccuatui.com', 'vtv.vn', 'vtvgo.vn', 'fptplay.vn', 'vieon.vn',
    'pops.vn', 'pops.tv', 'bilibili.com', 'dailymotion.com', 'vimeo.com',
    'twitch.tv', 'ttvnw.net', 'iqiyi.com', 'wetv.vip',
})
DEFAULT_WEB_GAMES = frozenset({
    'roblox.com', 'rbxcdn.com', 'minecraft.net', 'chess.com', 'lichess.org',
    'poki.com', 'crazygames.com', 'coolmathgames.com', 'kongregate.com',
    'miniclip.com', 'armorgames.com', 'itch.io', 'store.steampowered.com',
    'steampowered.com', 'epicgames.com', 'gog.com', 'ea.com', 'riotgames.com',
    'leagueoflegends.com', 'garena.vn', 'zingplay.com', 'playhop.com', 'friv.com',
})
DEFAULT_WEB_EDUCATION = frozenset({
    'khanacademy.org', 'coursera.org', 'edx.org', 'duolingo.com', 'wikipedia.org',
    'wiktionary.org', 'britannica.com', 'nationalgeographic.com', 'nasa.gov',
    'scratch.mit.edu', 'code.org', 'typing.com', 'quizlet.com', 'classroom.google.com',
    'olm.vn', 'vio.edu.vn', 'hocmai.vn', 'tuyensinh247.com', 'tienganh123.com',
    'mit.edu', 'stanford.edu', 'harvard.edu', 'udemy.com', 'codecademy.com',
})


def _load_web_categories():
    entertainment = set(DEFAULT_WEB_ENTERTAINMENT)
    games = set(DEFAULT_WEB_GAMES)
    education = set(DEFAULT_WEB_EDUCATION)
    csv_path = Path(__file__).resolve().parents[1] / 'docs' / 'data' / 'domain_categories.csv'
    if csv_path.is_file():
        try:
            with csv_path.open(encoding='utf-8-sig') as handle:
                for row in csv.DictReader(handle):
                    domain = (row.get('domain') or '').strip().lower()
                    cat = (row.get('category') or '').strip().lower()
                    if not domain:
                        continue
                    if cat == 'entertainment':
                        entertainment.add(domain)
                    elif cat == 'games':
                        games.add(domain)
                    elif cat == 'education':
                        education.add(domain)
        except OSError:
            pass
    return frozenset(entertainment), frozenset(games), frozenset(education)


WEB_ENTERTAINMENT_DOMAINS, WEB_GAME_DOMAINS, WEB_EDUCATION_DOMAINS = _load_web_categories()


def _matches_any(host, candidates):
    host = str(host or '').rstrip('.').lower()
    if not host:
        return False
    parts = host.split('.')
    for i in range(len(parts)):
        if '.'.join(parts[i:]) in candidates:
            return True
    return False


def classify_web_domain(host):
    if _matches_any(host, WEB_ENTERTAINMENT_DOMAINS):
        return 'video'
    if _matches_any(host, WEB_GAME_DOMAINS):
        return 'games'
    if _matches_any(host, WEB_EDUCATION_DOMAINS):
        return 'education'
    return None


class EntertainmentCounter:
    def __init__(self, store):
        self.store = store

    def used(self, day):
        return float(self.store.get('entertainment_usage', {}).get(day, 0))

    def group_used(self, day):
        return self.store.get('app_group_usage', {}).get(day, {})

    def exhausted(self, day, quota_sec, group=None):
        peer = self.store.get('entertainment_peer_usage', {})
        if peer.get('day') != day:
            peer = {}
        if group is None:
            return self.used(day) + peer.get('seconds', 0) >= quota_sec
        return self.group_used(day).get(group, 0) + peer.get('groups', {}).get(group, 0) >= quota_sec

    def sync_peer_usage(self, day, seconds, groups=None):
        with self.store.transaction() as db:
            if self.store.get('deletion_generation') is not None:
                return
            old = self.store.get('entertainment_peer_usage', {})
            if day >= old.get('day', ''):
                prior = old if old.get('day') == day else {}
                prior_groups = prior.get('groups', {})
                groups = groups or {}
                group_totals = {key: max(prior_groups.get(key, 0), groups.get(key, 0))
                                for key in prior_groups.keys() | groups.keys()}
                self.store.write(db, 'entertainment_peer_usage',
                                 {'day': day, 'seconds': max(seconds, prior.get('seconds', 0)), 'groups': group_totals})

    def record(self, name, seconds, timestamp, apps, timezone):
        # Match only a parent's explicit executable names. Suspends/stalls are
        # not active time; AppMonitor applies the same five-second ceiling.
        if name.casefold() in {app.casefold() for app in apps}:
            self.record_interval(seconds, timestamp, timezone, entertainment=True)

    def record_interval(self, seconds, timestamp, timezone, *, entertainment=False, group=None):
        if not 0 < seconds <= 5 or (not entertainment and group is None):
            return
        zone = timezone_for(timezone)
        end, cursor = timestamp, timestamp - seconds
        with self.store.transaction() as db:
            if self.store.get('deletion_generation') is not None:
                return
            values = self.store.get('entertainment_usage', {}) if entertainment else {}
            groups = self.store.get('app_group_usage', {}) if group is not None else {}
            while cursor < end:
                local = datetime.fromtimestamp(cursor, zone)
                midnight = datetime.combine(local.date() + timedelta(days=1), time(), zone).timestamp()
                charge = min(end, midnight) - cursor
                day = local.date().isoformat()
                if entertainment:
                    values[day] = min(86400, values.get(day, 0) + charge)
                if group is not None:
                    daily = groups.setdefault(day, {})
                    daily[group] = min(86400, daily.get(group, 0) + charge)
                cursor += charge
            cutoff = (datetime.fromtimestamp(end, zone).date() - timedelta(days=90)).isoformat()
            if entertainment:
                self.store.write(db, 'entertainment_usage', {d: v for d, v in values.items() if d >= cutoff})
            if group is not None:
                self.store.write(db, 'app_group_usage', {d: v for d, v in groups.items() if d >= cutoff})
