"""Self-check, no network needed: python test_gitwood.py"""
import argparse
import json
import os
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

import gitwood as g


class FakeNow(datetime):
    current = datetime(2027, 1, 1, 12, tzinfo=timezone.utc)

    @classmethod
    def now(cls, tz=None):
        return cls.current.astimezone(tz)


def fake_graphql(payload, headers):
    """A user who has contributed 4 times a day since 1 October 2026."""
    variables = payload['variables']
    if payload['query'] == g.STARS_QUERY:
        return {'data': {'user': {'repositories': {'nodes': [{'stargazerCount': 2, 'forkCount': 1}]}}}}
    if 'from' not in variables:
        return {'data': {'user': {'createdAt': '2024-05-01T00:00:00Z'}}}
    days, d = [], datetime(2026, 10, 1).date()
    while d <= FakeNow.current.date():
        if str(d.year) == variables['from'][:4]:
            days.append({'date': str(d), 'contributionCount': 4})
        d += timedelta(days=1)
    calendar = {'totalContributions': 4 * len(days), 'weeks': [{'contributionDays': days}]}
    return {'data': {'user': {'contributionsCollection': {'contributionCalendar': calendar}}}}


def test_streak_survives_new_year():
    cache = {}
    for now, streak in ((datetime(2027, 1, 1, 12), 93), (datetime(2027, 1, 1, 18), 93), (datetime(2027, 1, 3, 12), 95)):
        FakeNow.current = now.replace(tzinfo=timezone.utc)
        data = g.fetch_graphql('x', 't', {'yearly_cache': cache})
        assert g.check_streak(data['days']) == streak, (now, g.check_streak(data['days']))
        assert data['total_contributions'] == 4 * streak


def test_canvas_stays_on_pixel_grid():
    for total in (0, 501, 2001):
        canvas = g.compute_canvas_size(total)
        assert canvas['h'] % g.PIXEL_SIZE == canvas['trunk_base_y'] % g.PIXEL_SIZE == 0
    small, large = g.compute_canvas_size(2000), g.compute_canvas_size(2001)
    dy = large['trunk_base_y'] - small['trunk_base_y']
    moved = {(x, y + dy) for x, y in g.collect_leaf_anchors(g.build_branches(2000, small, 1))}
    assert moved == set(g.collect_leaf_anchors(g.build_branches(2000, large, 1)))


def test_full_run_and_every_sky():
    """Two update runs from an old state file, then every season and time of day renders as valid XML."""
    FakeNow.current = datetime(2027, 1, 3, 12, tzinfo=timezone.utc)
    g.fetch_rest_events = lambda *a, **k: [{'type': 'PushEvent', 'created_at': '2027-01-03T08:00:00Z', 'payload': {}}, {'type': 'PushEvent'}]
    g.fetch_languages = lambda *a, **k: {'Python': 3}
    with tempfile.TemporaryDirectory() as tmp:
        args = argparse.Namespace(state=os.path.join(tmp, 's.json'), output=os.path.join(tmp, 's.svg'))
        old = g.empty_state('x')
        old['tree']['branches'] = [{'x': 0}]
        old['tree']['plants'] = [g.make_plant(100 + i, 'fern', 'ground_plant', {'grass_y': 0}) for i in range(24)]
        old['canvas'] = {'w': 400, 'h': 370, 'trunk_base_y': 342}
        g.save_state(old, args.state)
        for _ in range(2):
            g.run('x', 't', args)
            with open(args.state, encoding='utf-8') as f:
                state = json.load(f)
            assert 'branches' not in state['tree'] and state['activity']['streak'] == 95
        with open(args.state, encoding='utf-8') as f:
            foreign = dict(json.load(f), username='someone-else', yearly_cache={'2024': 9999})
        g.save_state(foreign, args.state)
        g.run('x', 't', args)
        with open(args.state, encoding='utf-8') as f:
            assert json.load(f)['total_contributions'] == 4 * 95
        xs = sorted(p['x'] for p in state['tree']['plants'])
        assert all(b - a >= g.PLANT_SPACING for a, b in zip(xs, xs[1:]))
        for season in g.SEASON_PLANTS:
            for tod in g.TIME_PALETTES:
                g.get_season, g.get_time_of_day = (lambda tz=None, s=season: s), (lambda tz=None, t=tod: t)
                for total in (0, 60, 5000):
                    g.run_demo(argparse.Namespace(username=str(total), state=args.state, output=args.output))
                    ET.parse(args.output)


if __name__ == '__main__':
    g.datetime = FakeNow
    g._graphql_post = fake_graphql
    for check in (test_streak_survives_new_year, test_canvas_stays_on_pixel_grid, test_full_run_and_every_sky):
        check()
        print('ok', check.__name__)
