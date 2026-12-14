"""Shared page navigation for the browser tests (GOAL-5 A3).

open_at(page, url) loads url as a new document. A page.goto() that changes only the hash is a same-document navigation,
so the tests used to follow it with page.reload(). In WebKit that reload aborted the loads the hash change (or the
first load of a new page) had just started (data files, lazy chunks): WebKit reported them as page errors ("... due to
access control checks") and the reloaded page could fail to import a code-split chunk, so the timeline, the Ride card
or the Day panel never appeared and a wait timed out. Going through about:blank ends the old document first, and the
new one loads once, from scratch."""


def open_at(page, url):
    if page.url != 'about:blank':
        page.goto('about:blank')
    page.goto(url)
