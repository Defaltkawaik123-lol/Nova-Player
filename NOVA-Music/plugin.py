import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

HTML = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
* {
    box-sizing: border-box;
    font-family: "Segoe UI", sans-serif;
    user-select: none;
}
body {
    margin: 0;
    background: #101018;
    color: #f4f3fa;
    overflow: auto;
}
::-webkit-scrollbar {
    width: 3px;
}
::-webkit-scrollbar-thumb {
    background: #393747;
    border-radius: 6px;
}
#ambient {
    position: fixed;
    inset: -40px;
    background-size: cover;
    background-position: center;
    filter: blur(38px);
    opacity: .2;
    transition: background-image .6s;
    pointer-events: none;
}
main {
    position: relative;
    padding: 12px;
}
.search {
    display: flex;
    gap: 7px;
}
input {
    flex: 1;
    min-width: 0;
    height: 34px;
    background: #ffffff0b;
    color: #eeeeF6;
    border: 1px solid #ffffff14;
    border-radius: 11px;
    outline: none;
    padding: 0 12px;
    font-size: 12px;
    user-select: text;
}
input:focus {
    border-color: #9181bd;
}
input::placeholder {
    color: #898896;
}
button {
    display: grid;
    place-items: center;
    border: 0;
    background: transparent;
    color: #e5e4ee;
    cursor: pointer;
    border-radius: 12px;
    transition: .18s;
    outline: none;
}
button:hover {
    background: #ffffff12;
    transform: scale(1.05);
}
button:active {
    transform: scale(.93);
}
button:disabled {
    opacity: .3;
    cursor: default;
}
#open {
    width: 36px;
    background: #ffffff12;
}
.track {
    display: flex;
    align-items: center;
    gap: 13px;
    margin-top: 15px;
}
#cover {
    width: 74px;
    height: 74px;
    flex-shrink: 0;
    border-radius: 17px;
    background: linear-gradient(145deg,#363248,#201f2d);
    background-size: cover;
    background-position: center;
    display: grid;
    place-items: center;
    box-shadow: 0 7px 20px #0004;
    transition: .4s;
}
#cover.playing {
    transform: scale(1.035);
}
.info {
    min-width: 0;
    flex: 1;
}
#title {
    font-size: 15px;
    font-weight: 600;
    overflow: hidden;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
}
#artist {
    font-size: 12px;
    color: #aaa9b8;
    margin-top: 5px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
#status {
    font-size: 10px;
    color: #9995ac;
    margin-top: 5px;
}
#progress {
    height: 16px;
    cursor: pointer;
    display: flex;
    align-items: center;
    margin-top: 11px;
    touch-action: none;
}
.line {
    width: 100%;
    height: 4px;
    background: #ffffff20;
    border-radius: 20px;
    transition: height .2s;
}
#progress:hover .line {
    height: 6px;
}
#fill {
    width: 0%;
    background: #ddd6fa;
    height: 100%;
    border-radius: 20px;
}
.times {
    display: flex;
    justify-content: space-between;
    color: #a09eae;
    font-size: 10px;
    font-variant-numeric: tabular-nums;
}
.controls {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 24px;
    margin: 3px 0 12px;
}
.controls button {
    width: 38px;
    height: 38px;
}
#play {
    width: 47px;
    height: 47px;
    background: #eeeaf9;
    color: #181620;
    border-radius: 50%;
}
#play:hover {
    background: white;
}
svg {
    width: 21px;
    height: 21px;
    fill: currentColor;
}
#eq {
    display: flex;
    align-items: center;
    gap: 3px;
    height: 20px;
    opacity: .45;
}
#eq i {
    display: block;
    width: 3px;
    height: 5px;
    border-radius: 5px;
    background: #c6b7f3;
}
#eq.active {
    opacity: 1;
}
#eq.active i {
    animation: wave .65s infinite alternate ease-in-out;
}
#eq i:nth-child(2) {
    animation-delay: -.4s;
}
#eq i:nth-child(3) {
    animation-delay: -.2s;
}
#eq i:nth-child(4) {
    animation-delay: -.55s;
}
@keyframes wave {
    from { height: 4px; }
    to { height: 19px; }
}
@keyframes appear {
    from { opacity: .2; transform: translateY(5px); }
    to { opacity: 1; transform: translateY(0); }
}
iframe {
    width: 100%;
    height: 110px;
    border: 0;
    border-radius: 12px;
    background: #161620;
}
#official {
    display: none;
}
.source {
    font-size: 10px;
    color: #9492a3;
    margin-bottom: 7px;
}
</style>
</head>
<body>
<div id="ambient"></div>
<main>
    <div class="search">
        <input id="url" placeholder="Ссылка на трек или плейлист">
        <button id="open" onclick="loadTrack()">
            <svg viewBox="0 0 24 24">
                <path d="M5 11h10l-4-4 1.5-1.5L19 12l-6.5 6.5L11 17l4-4H5z"/>
            </svg>
        </button>
    </div>

    <div class="track">
        <div id="cover">
            <svg id="note" viewBox="0 0 24 24">
                <path d="M10 4v11a4 4 0 1 0 2 3V8l7-2v7a4 4 0 1 0 2 3V2z"/>
            </svg>
        </div>
        <div class="info" id="info">
            <div id="title">NOVA Music</div>
            <div id="artist">SoundCloud</div>
            <div id="status">Вставь ссылку на музыку</div>
        </div>
        <div id="eq">
            <i></i><i></i><i></i><i></i>
        </div>
    </div>

    <div id="progress">
        <div class="line">
            <div id="fill"></div>
        </div>
    </div>

    <div class="times">
        <span id="current">0:00</span>
        <span id="duration">0:00</span>
    </div>

    <div class="controls">
        <button id="prev" disabled onclick="widget.prev()">
            <svg viewBox="0 0 24 24">
                <path d="M5 5h2v14H5zm3 7 11-7v14z"/>
            </svg>
        </button>

        <button id="play" disabled onclick="widget.toggle()">
            <svg viewBox="0 0 24 24">
                <path id="playIcon" d="M7 4v16l13-8z"/>
            </svg>
        </button>

        <button id="next" disabled onclick="widget.next()">
            <svg viewBox="0 0 24 24">
                <path d="M17 5h2v14h-2zM5 5v14l11-7z"/>
            </svg>
        </button>
    </div>

    <div id="official">
        <div class="source">SoundCloud</div>
        <div id="player"></div>
    </div>
</main>

<script src="https://w.soundcloud.com/player/api.js"></script>
<script>
const $ = id => document.getElementById(id);
let widget = null;
let duration = 0;
let dragging = false;
let generation = 0;
let trackId = null;

window.novaSavedUrl = "";

function format(ms) {
    let seconds = Math.floor(Math.max(0, ms || 0) / 1000);
    return Math.floor(seconds / 60) + ":" +
        String(seconds % 60).padStart(2, "0");
}

function validUrl(text) {
    try {
        let u = new URL(text);
        return u.protocol === "https:" &&
            !u.username && !u.password &&
            !u.port &&
            ["soundcloud.com", "www.soundcloud.com",
             "on.soundcloud.com", "m.soundcloud.com"].includes(u.hostname);
    } catch {
        return false;
    }
}

function playing(value) {
    $("playIcon").setAttribute(
        "d",
        value ? "M6 4h4v16H6zm8 0h4v16h-4z" : "M7 4v16l13-8z"
    );

    $("cover").classList.toggle("playing", value);
    $("eq").classList.toggle("active", value);
}

function progress(position) {
    if (dragging) return;
    let percent = duration ? position / duration * 100 : 0;
    $("fill").style.width = Math.min(100, Math.max(0, percent)) + "%";
    $("current").textContent = format(position);
}

function metadata(w, g) {
    w.getCurrentSound(sound => {
        if (!sound || g !== generation) return;

        $("title").textContent = sound.title || "Без названия";
        $("artist").textContent = sound.user?.username || "SoundCloud";

        if (trackId !== sound.id) {
            trackId = sound.id;
            $("info").style.animation = "none";
            void $("info").offsetWidth;
            $("info").style.animation = "appear .35s ease";
            progress(0);
        }

        let artwork = sound.artwork_url || sound.user?.avatar_url;

        $("cover").style.backgroundImage = "";
        $("ambient").style.backgroundImage = "";
        $("note").style.display = "";

        if (artwork) {
            try {
                const url = new URL(artwork);

                if (url.protocol === "https:" &&
                    url.hostname.endsWith(".sndcdn.com")) {

                    const image = new Image();
                    const id = sound.id;

                    image.onload = () => {
                        if (g !== generation || trackId !== id) return;
                        const value = "url(" + JSON.stringify(image.src) + ")";
                        $("cover").style.backgroundImage = value;
                        $("ambient").style.backgroundImage = value;
                        $("note").style.display = "none";
                    };

                    image.onerror = () => {
                        image.onerror = null;
                        image.src = artwork;
                    };

                    image.src = artwork.replace("-large.", "-t300x300.");
                }
            } catch {}
        }

        w.getDuration(ms => {
            if (g !== generation) return;
            duration = ms || 0;
            $("duration").textContent = format(duration);
        });
    });
}

function loadTrack() {
    let url = $("url").value.trim();

    if (!validUrl(url)) {
        $("status").textContent = "Нужна HTTPS-ссылка SoundCloud";
        return;
    }

    if (!window.SC) {
        $("status").textContent = "SoundCloud недоступен";
        return;
    }

    let g = ++generation;

    $("status").textContent = "Подключение…";
    $("official").style.display = "block";

    playing(false);
    duration = 0;
    trackId = null;
    progress(0);

    $("play").disabled = true;
    $("prev").disabled = true;
    $("next").disabled = true;

    if (widget) {
        try { widget.pause(); } catch {}
    }

    const frame = document.createElement("iframe");

    frame.allow = "autoplay";
    frame.src = "https://w.soundcloud.com/player/?" +
        new URLSearchParams({
            url: url,
            auto_play: "false",
            show_comments: "false",
            show_reposts: "false",
            show_teaser: "false",
            visual: "false",
            color: "#9274ff"
        });

    $("player").replaceChildren(frame);

    const w = SC.Widget(frame);
    widget = w;

    w.bind(SC.Widget.Events.READY, () => {
        if (g !== generation) return;

        $("status").textContent = "Готово к воспроизведению";
        $("play").disabled = false;

        window.novaSavedUrl = url;

        metadata(w, g);

        w.getSounds(sounds => {
            if (g !== generation) return;
            let multiple = sounds && sounds.length > 1;
            $("prev").disabled = !multiple;
            $("next").disabled = !multiple;
        });
    });

    w.bind(SC.Widget.Events.PLAY, () => {
        if (g !== generation) return;
        playing(true);
        $("status").textContent = "Воспроизводится";
        metadata(w, g);
    });

    w.bind(SC.Widget.Events.PAUSE, () => {
        if (g !== generation) return;
        playing(false);
        $("status").textContent = "На паузе";
    });

    w.bind(SC.Widget.Events.FINISH, () => {
        if (g !== generation) return;
        playing(false);
        $("status").textContent = "Завершено";
    });

    w.bind(SC.Widget.Events.PLAY_PROGRESS, event => {
        if (g === generation) progress(event.currentPosition);
    });

    w.bind(SC.Widget.Events.ERROR, () => {
        if (g !== generation) return;
        playing(false);
        $("status").textContent = "Трек недоступен";
    });
}

function seekPosition(event) {
    let rect = $("progress").getBoundingClientRect();
    let fraction = (event.clientX - rect.left) / rect.width;
    fraction = Math.max(0, Math.min(1, fraction));

    $("fill").style.width = fraction * 100 + "%";
    $("current").textContent = format(fraction * duration);

    return fraction * duration;
}

$("progress").onpointerdown = event => {
    if (!widget || !duration) return;
    dragging = true;
    $("progress").setPointerCapture(event.pointerId);
    seekPosition(event);
};

$("progress").onpointermove = event => {
    if (dragging) seekPosition(event);
};

$("progress").onpointerup = event => {
    if (!dragging) return;
    let position = seekPosition(event);
    dragging = false;
    widget.seekTo(Math.round(position));
};

$("progress").onpointercancel = () => {
    dragging = false;
};

$("url").onkeydown = event => {
    if (event.key === "Enter") loadTrack();
};

let saved = __SAVED_URL__;

if (saved && validUrl(saved)) {
    $("url").value = saved;
    loadTrack();
}
</script>
</body>
</html>
"""

def setup(api):
    from PySide6.QtCore import QUrl, Qt
    from PySide6.QtGui import QColor
    from PySide6.QtWidgets import QApplication
    from PySide6.QtWebEngineWidgets import QWebEngineView
    from PySide6.QtWebEngineCore import QWebEngineSettings

    page = api.add_tab("Музыка", "♫")
    page.layout().setContentsMargins(0, 0, 0, 0)
    page.layout().setSpacing(0)

    saved = api.load("last_url", "")

    if not isinstance(saved, str):
        saved = ""

    encoded = json.dumps(saved, ensure_ascii=True)
    encoded = encoded.replace("<", "\\u003c")

    content = HTML.replace("__SAVED_URL__", encoded).encode("utf-8")

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/":
                self.send_error(404)
                return

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Frame-Options", "DENY")
            self.end_headers()

            try:
                self.wfile.write(content)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True

    thread = threading.Thread(
        target=server.serve_forever,
        daemon=True
    )
    thread.start()

    view = QWebEngineView(page)
    view.page().setBackgroundColor(QColor("#101018"))
    view.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)

    settings = view.settings()

    settings.setAttribute(
        QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture,
        True
    )

    settings.setAttribute(
        QWebEngineSettings.WebAttribute.JavascriptCanOpenWindows,
        False
    )

    api.add_widget(page, view)

    port = server.server_address[1]

    view.load(QUrl(f"http://127.0.0.1:{port}/"))

    state = {"url": saved, "closed": False}

    def persist(value):
        if state["closed"]:
            return

        if not isinstance(value, str) or not value or len(value) > 4096:
            return

        if value == state["url"]:
            return

        try:
            parsed = urlparse(value)
            if parsed.scheme != "https":
                return

            if parsed.hostname not in {
                "soundcloud.com",
                "www.soundcloud.com",
                "on.soundcloud.com",
                "m.soundcloud.com"
            }:
                return

            if parsed.username or parsed.password or parsed.port:
                return

            api.save("last_url", value)
            state["url"] = value
        except Exception:
            return

    def sync():
        if not state["closed"]:
            view.page().runJavaScript(
                "window.novaSavedUrl || ''",
                persist
            )

    timer = api.every(2500, sync)

    def shutdown():
        if state["closed"]:
            return

        state["closed"] = True
        timer.stop()
        server.shutdown()
        server.server_close()

    QApplication.instance().aboutToQuit.connect(shutdown)

    page.nova_music_server = server
    page.nova_music_view = view
    page.nova_music_timer = timer
