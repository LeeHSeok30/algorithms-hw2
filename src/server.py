"""두 충돌 처리 방식을 눈으로 비교하는 URL 단축기 웹 서버."""

import argparse
import html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

from hash_table import HashTable, LinearProbingHashTable, horner_hash, horner_steps
from shortener import Shortener

INITIAL_CAPACITY = 11


def new_stores():
    return (
        Shortener(HashTable, capacity=INITIAL_CAPACITY, max_load=1.0),
        Shortener(LinearProbingHashTable, capacity=INITIAL_CAPACITY, max_load=0.9),
    )


chain_store, linear_store = new_stores()
store = chain_store

PAGE = """<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>URL 단축기 · 충돌 비교</title>
<style>
:root {{ color-scheme: light; --ink:#17202a; --blue:#1769e0; --line:#dce3ec; --soft:#f5f8fc; }}
* {{ box-sizing:border-box; }}
body {{ font-family:Arial, "Noto Sans KR", sans-serif; color:var(--ink); max-width:720px; margin:48px auto; padding:0 20px; line-height:1.55; }}
h1 {{ margin-bottom:8px; }} .lead {{ color:#52606d; margin-top:0; }}
.card {{ border:1px solid var(--line); border-radius:14px; padding:20px; margin:18px 0; background:white; box-shadow:0 8px 28px #1831530d; }}
input[type=url] {{ width:100%; padding:12px; font-size:1rem; border:1px solid #aeb8c5; border-radius:8px; }}
button {{ margin-top:10px; padding:10px 16px; border:0; border-radius:8px; background:var(--blue); color:white; font-weight:700; cursor:pointer; }}
.secondary {{ background:#26364a; }} .short {{ font-size:1.3rem; word-break:break-all; }} .error {{ color:#b3261e; }}
a {{ color:#075fc8; }}
</style></head><body>
<h1>URL 단축기</h1>
<p class="lead">같은 URL을 개별 체이닝과 선형 탐지에 동시에 저장해 충돌 과정을 비교합니다.</p>
{body}
<div class="card"><form method="post" action="/shorten">
 <label for="url"><strong>긴 URL</strong></label>
 <input id="url" type="url" name="url" placeholder="https://..." required>
 <button>두 테이블에 저장하고 줄이기</button>
</form></div>
<div class="card"><strong>해시 충돌 증명</strong>
<p>같은 시작 칸을 갖는 URL 3개를 자동으로 찾아 넣습니다.</p>
<form method="post" action="/demo"><button class="secondary">충돌 시연 데이터 넣기</button></form>
</div>
<p>저장된 링크 {count}개 · <a href="/table"><strong>두 해시 테이블 비교 보기</strong></a></p>
</body></html>"""

TABLE_PAGE = """<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>해시 충돌 비교</title>
<style>
:root {{ --ink:#17202a; --red:#c53232; --orange:#e27919; --green:#18794e; --line:#d9e1ea; --soft:#f4f7fb; }}
* {{ box-sizing:border-box; }} body {{ font-family:Arial, "Noto Sans KR", sans-serif; margin:28px; color:var(--ink); line-height:1.45; }}
.summary {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(250px,1fr)); gap:14px; margin:20px 0; }}
.metric {{ padding:16px; border-radius:12px; border:1px solid var(--line); background:var(--soft); }}
.yes {{ border-color:#f2a5a5; background:#fff4f4; }} .yes strong {{ color:var(--red); }}
.section {{ margin:36px 0; }} table {{ border-collapse:collapse; width:100%; table-layout:fixed; }}
th,td {{ border:1px solid var(--line); padding:8px; vertical-align:top; text-align:left; }}
th {{ background:#edf3fa; }} .index {{ width:62px; text-align:center; }} .meta {{ width:120px; }}
.empty {{ color:#87929f; }} .chain {{ display:flex; flex-wrap:wrap; align-items:center; gap:7px; }}
.node {{ border:2px solid #7a8797; border-radius:9px; padding:8px; font-family:ui-monospace,monospace; background:white; overflow-wrap:anywhere; }}
.collision {{ border-color:var(--red); background:#fff4f4; }} .moved {{ border-color:var(--orange); background:#fff8ee; }}
.arrow {{ font-weight:800; color:#65758b; }} details {{ margin-top:6px; }} details code {{ display:block; white-space:normal; font-size:.82rem; }}
.badge {{ display:inline-block; border-radius:99px; padding:2px 8px; font-size:.78rem; font-weight:700; background:#e7eef8; }}
.badge.red {{ background:#ffe0e0; color:#9f1c1c; }} .badge.orange {{ background:#ffead3; color:#995000; }}
a {{ color:#075fc8; }}
</style></head><body>
<h1>같은 키, 다른 충돌 처리</h1>
<p>두 표는 같은 URL과 같은 호너 해시 <code>h=(31h+ord(c)) mod M</code>을 사용합니다.</p>
{summary}
{chain}
{linear}
<p><a href="/">URL 입력 화면으로 돌아가기</a></p>
</body></html>"""


def trace(key, m):
    return " → ".join(
        f"({before}×31 + ord({char!r})={ord(char)}) mod {m} = {after}"
        for before, char, after in horner_steps(key, m)
    )


def shorten_both(url):
    chain_code = chain_store.shorten(url)
    linear_code = linear_store.shorten(url)
    if chain_code != linear_code:
        raise RuntimeError("두 단축기의 코드가 달라졌습니다")
    return chain_code


def collision_demo_urls(m, count=3):
    buckets = [[] for _ in range(m)]
    candidate = 0
    while True:
        url = f"https://collision.example/item-{candidate}"
        bucket = horner_hash(url, m)
        buckets[bucket].append(url)
        if len(buckets[bucket]) == count:
            return buckets[bucket]
        candidate += 1


def chain_node(key, code, base, m, collided):
    css = "node collision" if collided else "node"
    badge = '<span class="badge red">같은 칸 충돌</span><br>' if collided else ""
    return (
        f'<div class="{css}">{badge}<strong>{html.escape(code)}</strong><br>'
        f'{html.escape(key)}<details><summary>호너 계산 · 시작 칸 {horner_hash(key, m)}</summary>'
        f'<code>{html.escape(trace(key, m))}</code></details>'
        f'<a href="{html.escape(base)}/{html.escape(code)}">짧은 링크 열기</a></div>'
    )


def chains_html(table, base):
    rows = []
    collision_count = 0
    for i, items in enumerate(table.chains()):
        if not items:
            rows.append(f'<tr><td class="index">{i}</td><td class="meta">0</td><td class="empty">비어 있음</td></tr>')
            continue
        collided = len(items) > 1
        collision_count += max(0, len(items) - 1)
        nodes = '<span class="arrow"> → </span>'.join(
            chain_node(key, code, base, table.capacity, collided) for key, code in items
        )
        rows.append(
            f'<tr><td class="index">{i}</td><td class="meta">{len(items)}개 노드</td>'
            f'<td><div class="chain">{nodes}<span class="arrow">→ NULL</span></div></td></tr>'
        )
    body = (
        '<div class="section"><h2>1. 개별 체이닝</h2>'
        '<p>같은 칸의 키를 연결 리스트로 잇습니다. 빨간 노드가 실제 충돌입니다.</p>'
        '<table><tr><th class="index">칸</th><th class="meta">체인 길이</th><th>저장 내용과 계산 근거</th></tr>'
        + "".join(rows) + "</table></div>"
    )
    return body, collision_count


def linear_html(table):
    rows = []
    moved_count = 0
    for i, item in enumerate(table.slots()):
        if item is None:
            rows.append(f'<tr><td class="index">{i}</td><td colspan="3" class="empty">비어 있음</td></tr>')
            continue
        key, code = item
        home = horner_hash(key, table.capacity)
        path = table.probe_indices(key)
        moved = i != home
        moved_count += int(moved)
        css = "node moved" if moved else "node"
        badge = '<span class="badge orange">충돌 후 이동</span><br>' if moved else ""
        rows.append(
            f'<tr><td class="index">{i}</td><td class="meta">시작 {home}</td>'
            f'<td class="meta">{" → ".join(map(str, path))}</td><td><div class="{css}">{badge}'
            f'<strong>{html.escape(code)}</strong><br>{html.escape(key)}'
            f'<details><summary>호너 계산</summary><code>{html.escape(trace(key, table.capacity))}</code></details>'
            f'</div></td></tr>'
        )
    body = (
        '<div class="section"><h2>2. 선형 탐지</h2>'
        '<p>시작 칸이 차 있으면 다음 칸을 봅니다. 주황 노드는 충돌 때문에 이동했습니다.</p>'
        '<table><tr><th class="index">저장 칸</th><th class="meta">해시 시작 칸</th>'
        '<th class="meta">탐지 경로</th><th>저장 내용과 계산 근거</th></tr>'
        + "".join(rows) + "</table></div>"
    )
    return body, moved_count


def table_html(base):
    chain, chain_collisions = chains_html(chain_store.url_table, base)
    linear, moved = linear_html(linear_store.url_table)
    has_collision = chain_collisions > 0 or moved > 0
    state_class = "metric yes" if has_collision else "metric"
    state = "충돌이 발생했습니다" if has_collision else "아직 충돌이 없습니다"
    summary = (
        f'<div class="summary"><div class="{state_class}"><strong>{state}</strong><br>'
        '두 표의 색 표시와 계산 근거로 확인할 수 있습니다.</div>'
        f'<div class="metric"><strong>개별 체이닝 충돌 {chain_collisions}건</strong><br>'
        f'{len(chain_store.url_table)}개 키 / {chain_store.url_table.capacity}칸</div>'
        f'<div class="metric"><strong>선형 탐지 이동 {moved}건</strong><br>'
        f'{len(linear_store.url_table)}개 키 / {linear_store.url_table.capacity}칸</div></div>'
    )
    return TABLE_PAGE.format(summary=summary, chain=chain, linear=linear)


class Handler(BaseHTTPRequestHandler):
    def base_url(self):
        host = self.headers.get("X-Forwarded-Host") or self.headers.get("Host", "localhost")
        proto = self.headers.get("X-Forwarded-Proto", "http")
        return f"{proto}://{host}"

    def send_html(self, status, source):
        data = source.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_page(self, status, body):
        self.send_html(status, PAGE.format(body=body, count=len(chain_store)))

    def do_GET(self):
        if self.path == "/":
            self.send_page(200, "")
            return
        if self.path == "/table":
            self.send_html(200, table_html(self.base_url()))
            return
        code = self.path.lstrip("/")
        url = chain_store.expand(code)
        if url is None:
            self.send_page(404, f'<div class="card error">없는 코드입니다: {html.escape(code)}</div>')
            return
        self.send_response(302)
        self.send_header("Location", url)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_POST(self):
        if self.path == "/demo":
            for url in collision_demo_urls(chain_store.url_table.capacity):
                shorten_both(url)
            self.send_response(303)
            self.send_header("Location", "/table")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if self.path != "/shorten":
            self.send_page(404, '<div class="card error">없는 주소입니다</div>')
            return
        length = int(self.headers.get("Content-Length", 0))
        form = parse_qs(self.rfile.read(length).decode("utf-8"))
        url = form.get("url", [""])[0]
        try:
            code = shorten_both(url)
        except (ValueError, OverflowError) as error:
            self.send_page(400, f'<div class="card error">{html.escape(str(error))}</div>')
            return
        short = f"{self.base_url()}/{code}"
        self.send_page(
            200,
            f'<div class="card"><p class="short"><a href="{html.escape(short)}">{html.escape(short)}</a></p>'
            f'<p>{html.escape(url.strip())}</p><p><a href="/table">충돌 처리 과정 확인</a></p></div>',
        )

    def log_message(self, format_string, *args):
        return


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    port = parser.parse_args().port
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"http://localhost:{port} 에서 듣는 중. 끄려면 Ctrl+C")
    server.serve_forever()


if __name__ == "__main__":
    main()
