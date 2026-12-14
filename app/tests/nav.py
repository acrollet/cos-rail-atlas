"""Shared page navigation for the browser tests (GOAL-5 A3).

open_at(page, url) loads url as a new document. A page.goto() that changes only the hash is a same-document navigation,
so the tests used to follow it with page.reload(). In WebKit that reload aborted the loads the hash change (or the
first load of a new page) had just started (data files, lazy chunks): WebKit reported them as page errors ("... due to
access control checks") and the reloaded page could fail to import a code-split chunk, so the timeline, the Ride card
or the Day panel never appeared and a wait timed out. Going through about:blank ends the old document first, and the
new one loads once, from scratch."""


# leave a page only once its own loads are done: the document has loaded and the map (when there is one) has every
# source, image and overlay it asked for (map.loaded()); a load cut off by leaving is reported as a failed request
IDLE = "() => document.readyState === 'complete' && (!window.__atlasMap || window.__atlasMap.loaded())"


def open_at(page, url):
    if page.url != 'about:blank':
        try:
            page.wait_for_function(IDLE, timeout=10000)
        except Exception:
            pass   # a page that never settles is left anyway; the next check reports what went wrong
        page.goto('about:blank')
    page.goto(url)
