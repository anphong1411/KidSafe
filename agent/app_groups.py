"""Match signed group rules and enforce them using the trusted local calendar."""

GROUP_NAMES = {
    'study': 'Học tập', 'games': 'Trò chơi', 'video': 'Xem video & Giải trí',
    'social': 'Mạng xã hội & Trình duyệt', 'blocked': 'Ứng dụng chặn tuyệt đối',
}


class AppGroups:
    def __init__(self, policy):
        self.groups = policy.get('app_groups', {})
        self.names = {app['name'].casefold(): key for key, group in self.groups.items() for app in group['apps']}
        self.hashes = {app['sha256'].lower(): key for key, group in self.groups.items() for app in group['apps']}
        self.legacy = set(policy.get('entertainment_apps', []))
        self.quota = min(policy.get('entertainment_quota_sec', 3600),
                         policy['weekday_quota_sec'], policy['weekend_quota_sec'])

    def matches(self, name, digest):
        name = name.casefold()
        named = self.names.get(name)
        if named is None and name in self.legacy:
            named = 'games'
        hashed = self.hashes.get(digest)
        return tuple(dict.fromkeys(key for key in (hashed, named) if key is not None))

    def mode(self, key):
        return self.groups.get(key, {}).get('mode', 'entertainment' if key == 'games' else 'daily')

    def block_notice(self, name, digest, now, counter, *, entertainment_quota=None, entertainment_device_cap=None, group_device_caps=None, games_reduction=0):
        matches = self.matches(name, digest)
        if 'blocked' in matches:
            matches = ('blocked',)
        day = now.date().isoformat()
        minute = now.hour * 60 + now.minute
        ent_quota = self.quota if entertainment_quota is None else entertainment_quota
        group_caps = group_device_caps or {}
        for key in matches:
            group = self.groups.get(key, {})
            label = GROUP_NAMES[key]
            window = group.get('window')
            reduction = games_reduction if key == 'games' else 0
            ent_cap = max(0, entertainment_device_cap - reduction) if entertainment_device_cap is not None else None
            grp_cap = max(0, group_caps[key] - reduction) if key in group_caps else None
            if key == 'blocked' or not group.get('enabled', True):
                reason = f'Ứng dụng này thuộc nhóm «{label}» hiện đang được ba mẹ khóa.'
            elif window and (now.weekday() not in window['days'] or not window['start_minute'] <= minute < window['end_minute']):
                reason = f'Ứng dụng này thuộc nhóm «{label}», hiện đang ngoài khung giờ cho phép.'
            elif self.mode(key) == 'entertainment' and counter.exhausted(day, max(0, ent_quota - reduction), device_cap=ent_cap):
                reason = (f'Em đã dùng hết giờ cho phép của nhóm «{label}» hôm nay.' if reduction
                          else f'Em đã dùng hết giờ giải trí hôm nay nên nhóm «{label}» tạm khóa.')
            elif self.mode(key) == 'custom' and counter.exhausted(day, max(0, group['quota_sec'] - reduction), key, device_cap=grp_cap):
                reason = f'Em đã dùng hết thời gian cho phép của nhóm «{label}» hôm nay.'
            else:
                continue
            message = group.get('message', '').strip()
            return label, f'{reason}\n\nLời nhắn của ba mẹ: {message}' if message else reason
        return None
