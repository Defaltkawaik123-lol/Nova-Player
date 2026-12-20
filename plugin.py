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

body {
    background: #101018;
}
main {
    animation: playerAppear .42s ease;
}
@keyframes playerAppear {
    from {
        opacity: 0;
        transform: translateY(9px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}
#ambient {
    transition: opacity .45s ease;
    opacity: .24;
}
#cover {
    position: relative;
    cursor: grab;
    touch-action: pan-y;
    transition:
        transform .34s cubic-bezier(.2,.8,.2,1),
        opacity .25s ease,
        box-shadow .35s ease;
}
#cover:active {
    cursor: grabbing;
}
#cover.playing {
    transform: scale(1.035);
    box-shadow: 0 10px 28px #0007;
}
#cover.changing {
    opacity: .25;
    transform: scale(.89);
}
#info {
    transition:
        opacity .24s ease,
        transform .24s ease;
}
#info.changing {
    opacity: .2;
    transform: translateX(9px);
}
button {
    transition:
        background .2s ease,
        color .2s ease,
        transform .2s cubic-bezier(.2,.9,.3,1.4),
        opacity .2s ease;
}
button:hover {
    transform: scale(1.07);
}
button:active {
    transform: scale(.88);
}
#play {
    transition:
        transform .22s cubic-bezier(.2,.8,.3,1.5),
        background .25s ease,
        box-shadow .3s ease;
}
#play.active {
    box-shadow: 0 0 23px #c5b6ff24;
}
#playIcon {
    transform-origin: center;
}
#play svg {
    transition: transform .25s ease;
}
#play:active svg {
    transform: scale(.78);
}
#fill {
    position: relative;
    transition: width .18s linear;
    background: linear-gradient(
        90deg,
        #9E8AD7,
        #E2D9FF
    );
}
#fill::after {
    content: "";
    position: absolute;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    right: -5px;
    top: 50%;
    background: #F3EFFF;
    transform: translateY(-50%) scale(0);
    transition: transform .2s ease;
}
#progress:hover #fill::after {
    transform: translateY(-50%) scale(1);
}
.controls {
    gap: 15px;
}
.controls .side {
    width: 30px;
    color: #8D8A9E;
}
.controls .side svg {
    width: 17px;
    height: 17px;
    fill: none;
    stroke: currentColor;
    stroke-width: 1.8;
    stroke-linecap: round;
    stroke-linejoin: round;
}
.controls .side.selected {
    color: #C6AEFF;
    background: #B99AFF13;
}
#add {
    width: 34px;
    font-size: 22px;
    color: #CDC6E4;
    background: #ffffff0c;
}
.queueHeader {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 1px;
    margin-bottom: 6px;
}
#queueToggle {
    display: flex;
    gap: 6px;
    padding: 7px 8px;
    color: #B4AFC7;
    font-size: 11px;
}
#queueToggle svg {
    width: 15px;
    height: 15px;
}
#counter {
    color: #9591A7;
    font-size: 11px;
    font-variant-numeric: tabular-nums;
}
#queuePanel {
    display: grid;
    grid-template-rows: 0fr;
    opacity: 0;
    transition:
        grid-template-rows .33s cubic-bezier(.2,.8,.2,1),
        opacity .25s ease;
}
#queuePanel.visible {
    grid-template-rows: 1fr;
    opacity: 1;
}
.queueInner {
    overflow: hidden;
    min-height: 0;
}
#queueList {
    display: flex;
    flex-direction: column;
    gap: 5px;
    max-height: 180px;
    overflow-y: auto;
    padding-bottom: 5px;
}
.queueItem {
    display: flex;
    align-items: center;
    gap: 9px;
    padding: 8px 9px;
    border: 1px solid transparent;
    border-radius: 12px;
    background: #ffffff06;
    transition: .2s;
    animation: queueAppear .25s ease both;
}
.queueItem:hover {
    background: #ffffff0e;
}
.queueItem.current {
    background: #AC91FF14;
    border-color: #B19AF62A;
}
@keyframes queueAppear {
    from {
        opacity: 0;
        transform: translateY(5px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}
.queueNumber {
    width: 15px;
    color: #9390A5;
    font-size: 11px;
    flex-shrink: 0;
}
.queueName {
    min-width: 0;
    flex: 1;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
    font-size: 12px;
    color: #DAD6E8;
    cursor: pointer;
}
.queueRemove {
    width: 23px;
    height: 23px;
    font-size: 16px;
    color: #928CA6;
}
.queueRemove:hover {
    background: #F9879E15;
    color: #F7AABD;
}
#queueHint {
    font-size: 11px;
    color: #89859B;
    padding: 10px;
    text-align: center;
}
#official {
    margin-top: 6px;
}
#status.loading::after {
    content: "";
    display: inline-block;
    vertical-align: middle;
    margin-left: 6px;
    width: 8px;
    height: 8px;
    border: 1px solid #BCA7F54D;
    border-top-color: #D7C5FF;
    border-radius: 50%;
    animation: spin .7s infinite linear;
}
@keyframes spin {
    to {
        transform: rotate(360deg);
    }
}

</style>
</head>
<body>
<div id="ambient"></div>
<main>
    <div class="search">
        <input id="url" placeholder="Трек или плейлист SoundCloud">
        <button id="add" title="Добавить в очередь" onclick="addToQueue(false)">+</button>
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
    <button
        class="side"
        id="shuffle"
        title="Перемешать очередь"
        onclick="toggleShuffle()"
    >
        <svg viewBox="0 0 24 24">
            <path d="M3 6h3c5 0 6 12 11 12h4"/>
            <path d="M17 14l4 4-4 4"/>
            <path d="M3 18h3c2 0 3-1 4-3"/>
            <path d="M14 9c1-2 2-3 4-3h3"/>
            <path d="M17 2l4 4-4 4"/>
        </svg>
    </button>

    <button
        id="prev"
        title="Предыдущий трек"
        disabled
        onclick="moveTrack(-1)"
    >
        <svg viewBox="0 0 24 24">
            <path d="M5 5h2v14H5zm3 7 11-7v14z"/>
        </svg>
    </button>

    <button
        id="play"
        title="Воспроизведение"
        disabled
        onclick="togglePlayback()"
    >
        <svg viewBox="0 0 24 24">
            <path id="playIcon" d="M7 4v16l13-8z"/>
        </svg>
    </button>

    <button
        id="next"
        title="Следующий трек"
        disabled
        onclick="moveTrack(1)"
    >
        <svg viewBox="0 0 24 24">
            <path d="M17 5h2v14h-2zM5 5v14l11-7z"/>
        </svg>
    </button>

    <button
        class="side"
        id="repeat"
        title="Повтор трека"
        onclick="toggleRepeat()"
    >
        <svg viewBox="0 0 24 24">
            <path d="M4 11V9a4 4 0 0 1 4-4h12"/>
            <path d="M16 1l4 4-4 4"/>
            <path d="M20 13v2a4 4 0 0 1-4 4H4"/>
            <path d="M8 15l-4 4 4 4"/>
        </svg>
    </button>
</div>

<div class="queueHeader">
    <button
        id="queueToggle"
        onclick="toggleQueue()"
    >
        <svg viewBox="0 0 24 24">
            <path d="M3 5h18v2H3zm0 6h18v2H3zm0 6h12v2H3z"/>
        </svg>
        <span id="queueTitle">Очередь</span>
    </button>

    <span id="counter">0 / 0</span>
</div>

<div id="queuePanel">
    <div class="queueInner">
        <div id="queueList"></div>
    </div>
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
let generation = 0;
let dragging = false;
let ready = false;
let playingNow = false;
let queue = [];
let queueIndex = 0;
let soundIndex = 0;
let sounds = [];
let shuffleMode = false;
let repeatMode = false;
let history = [];
let currentSoundId = null;
let startX = null;
let requestNumber = 0;
let loadTimeout = null;
let switching = false;
let finishTimer = null;
let playTimer = null;
let artworkSerial = 0;

window.novaSavedUrl = "";
window.novaQueueState = "";

function validUrl(value) {
    try {
        const u = new URL(value);

        return (
            u.protocol === "https:" &&
            !u.username &&
            !u.password &&
            !u.port &&
            value.length <= 4096 &&
            [
                "soundcloud.com",
                "www.soundcloud.com",
                "m.soundcloud.com",
                "on.soundcloud.com"
            ].includes(u.hostname)
        );
    } catch {
        return false;
    }
}

function saveState() {
    window.novaQueueState = JSON.stringify({
        queue: queue,
        index: queueIndex,
        shuffle: shuffleMode,
        repeat: repeatMode
    });
}

function format(ms) {
    const seconds = Math.floor(
        Math.max(0, ms || 0) / 1000
    );

    return Math.floor(seconds / 60) + ":" +
        String(seconds % 60).padStart(2, "0");
}

function status(text, loading=false) {
    $("status").textContent = text;
    $("status").classList.toggle("loading", loading);
}

function playing(value) {
    playingNow = value;

    $("playIcon").setAttribute(
        "d",
        value
            ? "M6 4h4v16H6zm8 0h4v16h-4z"
            : "M7 4v16l13-8z"
    );

    $("cover").classList.toggle("playing", value);
    $("play").classList.toggle("active", value);
    $("eq").classList.toggle("active", value);
}

function progress(position) {
    if (dragging) return;

    const percent = duration
        ? position / duration * 100
        : 0;

    $("fill").style.width = (
        Math.max(0, Math.min(100, percent))
    ) + "%";

    $("current").textContent = format(position);
}

function updateControls() {
    const multiple = (
        sounds.length > 1 ||
        queue.length > 1
    );

    $("play").disabled = !ready;
    $("prev").disabled = !ready || !multiple;
    $("next").disabled = !ready || !multiple;

    $("shuffle").classList.toggle(
        "selected", shuffleMode
    );

    $("repeat").classList.toggle(
        "selected", repeatMode
    );

    if (sounds.length > 1) {
        $("counter").textContent =
            (soundIndex + 1) + " / " + sounds.length;
    } else {
        $("counter").textContent =
            (queue.length ? queueIndex + 1 : 0)
            + " / " + queue.length;
    }

    $("queueTitle").textContent =
        "Очередь · " + queue.length;
}

function togglePlayback() {
    if (!widget || !ready) return;
    widget.toggle();
}

function toggleRepeat() {
    repeatMode = !repeatMode;
    updateControls();
    saveState();
}

function toggleShuffle() {
    shuffleMode = !shuffleMode;
    history = [];
    updateControls();
    saveState();
}

function toggleQueue() {
    $("queuePanel").classList.toggle("visible");
    renderQueue();
}

function friendlyName(url) {
    try {
        const u = new URL(url);

        return decodeURIComponent(
            u.pathname.split("/").filter(Boolean).pop()
            || "SoundCloud"
        ).replaceAll("-", " ");
    } catch {
        return "SoundCloud";
    }
}

function renderQueue() {
    const list = $("queueList");

    list.replaceChildren();

    if (!queue.length) {
        const hint = document.createElement("div");
        hint.id = "queueHint";
        hint.textContent =
            "Добавь треки кнопкой +";
        list.append(hint);
    }

    queue.forEach((entry, index) => {
        const row = document.createElement("div");

        row.className =
            "queueItem" +
            (index === queueIndex ? " current" : "");

        row.style.animationDelay =
            Math.min(index, 6) * 24 + "ms";

        const number = document.createElement("span");

        number.className = "queueNumber";
        number.textContent =
            index === queueIndex ? "♪" : String(index + 1);

        const name = document.createElement("div");

        name.className = "queueName";
        name.textContent =
            entry.title || friendlyName(entry.url);

        name.title = name.textContent;

        name.onclick = () => {
            history = [];
            openEntry(index, true);
        };

        const remove = document.createElement("button");

        remove.className = "queueRemove";
        remove.textContent = "×";
        remove.title = "Удалить из очереди";

        remove.onclick = () => removeEntry(index);

        row.append(number, name, remove);

        list.append(row);
    });

    updateControls();
}

function removeEntry(index) {
    if (index < 0 || index >= queue.length) return;

    const wasCurrent = index === queueIndex;
    const wasPlaying = playingNow;

    queue.splice(index, 1);
    history = [];

    if (!queue.length) {
        generation++;

        clearTimeout(loadTimeout);
        clearTimeout(finishTimer);
        clearTimeout(playTimer);

        if (widget) {
            try { widget.pause(); } catch {}
        }

        widget = null;
        ready = false;
        queueIndex = 0;
        soundIndex = 0;
        duration = 0;
        sounds = [];

        $("player").replaceChildren();
        $("official").style.display = "none";
        $("title").textContent = "NOVA Music";
        $("artist").textContent = "SoundCloud";
        $("duration").textContent = "0:00";
        $("cover").style.backgroundImage = "";
        $("ambient").style.backgroundImage = "";
        $("note").style.display = "";

        playing(false);
        progress(0);
        status("Добавь музыку в очередь");

        window.novaSavedUrl = "";
    } else {
        if (index < queueIndex) queueIndex--;

        queueIndex = Math.min(
            queueIndex, queue.length - 1
        );

        if (wasCurrent) {
            openEntry(queueIndex, wasPlaying);
        }
    }

    renderQueue();
    saveState();
}

function readLinks() {
    const text = $("url").value.trim();

    return [
        ...new Set(
            text.split(/\s+/).filter(validUrl)
        )
    ];
}

function addToQueue(open=false) {
    const links = readLinks();

    if (!links.length) {
        status("Вставь ссылку SoundCloud");
        return;
    }

    const wasEmpty = queue.length === 0;
    let first = -1;

    for (const url of links) {
        let index = queue.findIndex(
            entry => entry.url === url
        );

        if (index < 0 && queue.length < 100) {
            queue.push({
                url: url,
                title: friendlyName(url)
            });

            index = queue.length - 1;
        }

        if (first < 0 && index >= 0) {
            first = index;
        }
    }

    if (first < 0) {
        status("Очередь заполнена");
        return;
    }

    $("url").value = "";

    renderQueue();
    saveState();

    if (open || wasEmpty) {
        history = [];
        openEntry(first, open);
    } else {
        status("Добавлено в очередь");
    }
}

function loadTrack() {
    addToQueue(true);
}

function showArtwork(sound, g) {
    const serial = ++artworkSerial;

    const original =
        sound.artwork_url ||
        sound.user?.avatar_url ||
        "";

    $("cover").classList.add("changing");

    if (!original) {
        $("cover").style.backgroundImage = "";
        $("ambient").style.backgroundImage = "";
        $("note").style.display = "";
        $("cover").classList.remove("changing");
        return;
    }

    try {
        const u = new URL(original);

        if (
            u.protocol !== "https:" ||
            !u.hostname.endsWith(".sndcdn.com")
        ) {
            throw new Error("Invalid image");
        }

        const image = new Image();

        let fallback = false;

        image.onload = () => {
            if (
                g !== generation ||
                serial !== artworkSerial
            ) return;

            const bg = "url(" +
                JSON.stringify(image.src) + ")";

            $("ambient").style.opacity = ".08";

            setTimeout(() => {
                if (
                    g !== generation ||
                    serial !== artworkSerial
                ) return;

                $("cover").style.backgroundImage = bg;
                $("ambient").style.backgroundImage = bg;
                $("ambient").style.opacity = ".24";
                $("note").style.display = "none";

                $("cover").classList.remove("changing");
            }, 140);
        };

        image.onerror = () => {
            if (
                g !== generation ||
                serial !== artworkSerial
            ) return;

            if (!fallback) {
                fallback = true;
                image.src = original;
                return;
            }

            $("cover").style.backgroundImage = "";
            $("ambient").style.backgroundImage = "";
            $("note").style.display = "";
            $("cover").classList.remove("changing");
        };

        image.src = original.replace(
            "-large.", "-t300x300."
        );
    } catch {
        $("cover").classList.remove("changing");
    }
}

function metadata(w, g) {
    const request = ++requestNumber;

    w.getCurrentSound(sound => {
        if (
            !sound ||
            g !== generation ||
            request !== requestNumber
        ) return;

        if (currentSoundId !== sound.id) {
            currentSoundId = sound.id;

            $("info").classList.add("changing");

            setTimeout(() => {
                if (
                    g !== generation ||
                    currentSoundId !== sound.id
                ) return;

                $("title").textContent =
                    sound.title || "Без названия";

                $("artist").textContent =
                    sound.user?.username || "SoundCloud";

                $("info").classList.remove("changing");
            }, 140);

            showArtwork(sound, g);
            progress(0);
        }

        w.getCurrentSoundIndex(index => {
            if (
                g !== generation ||
                request !== requestNumber
            ) return;

            soundIndex = Number(index) || 0;

            updateControls();
        });

        w.getDuration(ms => {
            if (
                g !== generation ||
                request !== requestNumber
            ) return;

            duration = ms || sound.duration || 0;

            $("duration").textContent = format(duration);
        });

        if (queue[queueIndex] && sounds.length <= 1) {
            queue[queueIndex].title =
                String(sound.title || "SoundCloud")
                .slice(0, 180);

            renderQueue();
            saveState();
        }
    });
}

function openEntry(index, autoplay=false) {
    if (!window.SC) {
        status("SoundCloud недоступен");
        return;
    }

    if (index < 0 || index >= queue.length) return;

    const url = queue[index].url;

    if (!validUrl(url)) return;

    const g = ++generation;

    clearTimeout(finishTimer);
    clearTimeout(loadTimeout);
    clearTimeout(playTimer);

    queueIndex = index;
    soundIndex = 0;
    sounds = [];
    ready = false;
    switching = false;
    currentSoundId = null;
    duration = 0;

    playing(false);
    progress(0);

    status("Загружаем музыку", true);

    $("duration").textContent = "0:00";

    $("official").style.display = "block";

    if (widget) {
        try { widget.pause(); } catch {}
    }

    const frame = document.createElement("iframe");

    frame.allow = "autoplay";

    frame.src =
        "https://w.soundcloud.com/player/?" +
        new URLSearchParams({
            url: url,
            auto_play: "false",
            visual: "false",
            show_comments: "false",
            show_reposts: "false",
            show_teaser: "false",
            color: "#A38BDD"
        });

    $("player").replaceChildren(frame);

    const w = SC.Widget(frame);
    widget = w;

    renderQueue();
    saveState();

    loadTimeout = setTimeout(() => {
        if (g !== generation || ready) return;

        status("SoundCloud не ответил. Попробуй ещё раз.");
    }, 18000);

    w.bind(SC.Widget.Events.READY, () => {
        if (g !== generation) return;

        clearTimeout(loadTimeout);

        ready = true;

        window.novaSavedUrl = url;

        status("Готово к воспроизведению");

        updateControls();

        w.getSounds(items => {
            if (g !== generation) return;

            sounds = Array.isArray(items)
                ? items
                : [];

            updateControls();

            metadata(w, g);
        });

        metadata(w, g);

        if (autoplay) {
            w.play();

            playTimer = setTimeout(() => {
                if (
                    g === generation &&
                    !playingNow
                ) {
                    status("Нажми ▶ для воспроизведения");
                }
            }, 3000);
        }
    });

    w.bind(SC.Widget.Events.PLAY, () => {
        if (g !== generation) return;

        clearTimeout(playTimer);
        clearTimeout(finishTimer);

        switching = false;

        playing(true);
        status("Воспроизводится");

        metadata(w, g);
    });

    w.bind(SC.Widget.Events.PAUSE, () => {
        if (g !== generation) return;

        playing(false);

        if (!switching) {
            status("На паузе");
        }
    });

    w.bind(SC.Widget.Events.PLAY_PROGRESS, event => {
        if (g !== generation) return;

        progress(event.currentPosition);
    });

    w.bind(SC.Widget.Events.FINISH, () => {
        if (g !== generation) return;

        const finishedIndex = soundIndex;

        playing(false);

        clearTimeout(finishTimer);

        finishTimer = setTimeout(() => {
            if (
                g !== generation ||
                playingNow ||
                switching
            ) return;

            if (repeatMode) {
                w.skip(finishedIndex);
                w.seekTo(0);
                w.play();
                return;
            }

            w.getCurrentSoundIndex(actual => {
                if (
                    g !== generation ||
                    playingNow
                ) return;

                if (actual !== finishedIndex) {
                    soundIndex = Number(actual) || 0;
                    metadata(w, g);
                    return;
                }

                if (
                    soundIndex < sounds.length - 1 ||
                    queueIndex < queue.length - 1 ||
                    (
                        shuffleMode &&
                        (
                            sounds.length > 1 ||
                            queue.length > 1
                        )
                    )
                ) {
                    moveTrack(1);
                } else {
                    status("Очередь завершена");
                }
            });
        }, 650);
    });

    w.bind(SC.Widget.Events.ERROR, () => {
        if (g !== generation) return;

        clearTimeout(loadTimeout);

        playing(false);

        switching = false;
        ready = false;

        status("Трек недоступен в SoundCloud");

        updateControls();

        if (queue.length > 1) {
            $("prev").disabled = false;
            $("next").disabled = false;
        }
    });
}

function randomOther(length, current) {
    if (length < 2) return current;

    let value = Math.floor(
        Math.random() * (length - 1)
    );

    if (value >= current) value++;

    return value;
}

function skipSound(target) {
    if (!widget || !ready) return;

    if (target < 0 || target >= sounds.length) return;

    const w = widget;
    const g = generation;

    switching = true;

    status("Переключаем трек", true);

    $("info").classList.add("changing");
    $("cover").classList.add("changing");

    soundIndex = target;

    updateControls();

    w.skip(target);
    w.play();

    setTimeout(() => {
        if (g !== generation) return;

        metadata(w, g);

        switching = false;

        $("info").classList.remove("changing");
        $("cover").classList.remove("changing");

        if (!playingNow) {
            status("Нажми ▶ для воспроизведения");
        }
    }, 1200);
}

function moveTrack(direction) {
    if (!queue.length || switching) return;

    clearTimeout(finishTimer);

    if (!ready) {
        if (queue.length > 1) {
            openEntry(
                (queueIndex + direction + queue.length)
                % queue.length,
                true
            );
        }

        return;
    }

    if (shuffleMode) {
        if (direction < 0 && history.length) {
            const previous = history.pop();

            if (previous.queue === queueIndex) {
                skipSound(previous.sound);
            } else {
                openEntry(previous.queue, true);
            }

            return;
        }

        history.push({
            queue: queueIndex,
            sound: soundIndex
        });

        if (history.length > 100) {
            history.shift();
        }

        if (sounds.length > 1) {
            skipSound(
                randomOther(sounds.length, soundIndex)
            );
        } else if (queue.length > 1) {
            openEntry(
                randomOther(queue.length, queueIndex),
                true
            );
        }

        return;
    }

    const nextSound = soundIndex + direction;

    if (
        sounds.length > 1 &&
        nextSound >= 0 &&
        nextSound < sounds.length
    ) {
        skipSound(nextSound);
        return;
    }

    if (queue.length > 1) {
        const nextEntry = (
            queueIndex + direction + queue.length
        ) % queue.length;

        openEntry(nextEntry, true);
        return;
    }

    if (sounds.length > 1) {
        skipSound(
            direction > 0
                ? 0
                : sounds.length - 1
        );
    }
}

function seekPosition(event) {
    const rect =
        $("progress").getBoundingClientRect();

    let part = (
        event.clientX - rect.left
    ) / rect.width;

    part = Math.max(0, Math.min(1, part));

    $("fill").style.width = part * 100 + "%";
    $("current").textContent = format(part * duration);

    return part * duration;
}

$("progress").onpointerdown = event => {
    if (!widget || !duration || !ready) return;

    dragging = true;

    $("fill").style.transition = "none";

    $("progress").setPointerCapture(event.pointerId);

    seekPosition(event);
};

$("progress").onpointermove = event => {
    if (dragging) seekPosition(event);
};

$("progress").onpointerup = event => {
    if (!dragging) return;

    const position = seekPosition(event);

    dragging = false;

    $("fill").style.transition = "";

    if (widget && ready) {
        widget.seekTo(Math.round(position));
    }
};

$("progress").onpointercancel = () => {
    dragging = false;
    $("fill").style.transition = "";
};

$("cover").onpointerdown = event => {
    startX = event.clientX;

    $("cover").setPointerCapture(event.pointerId);
};

$("cover").onpointermove = event => {
    if (startX === null) return;

    const delta = Math.max(
        -45,
        Math.min(45, event.clientX - startX)
    );

    $("cover").style.transform =
        "translateX(" + delta * .38 + "px) " +
        "rotate(" + delta * .08 + "deg)";
};

$("cover").onpointerup = event => {
    if (startX === null) return;

    const delta = event.clientX - startX;

    startX = null;

    $("cover").style.transform = "";

    if (Math.abs(delta) > 30) {
        moveTrack(delta < 0 ? 1 : -1);
    }
};

$("cover").onpointercancel = () => {
    startX = null;
    $("cover").style.transform = "";
};

$("url").onkeydown = event => {
    if (event.key === "Enter") {
        addToQueue(!event.shiftKey);
    }
};

const restored = __QUEUE_STATE__;
const saved = __SAVED_URL__;

if (restored && Array.isArray(restored.queue)) {
    queue = restored.queue.filter(
        item => item &&
        typeof item.url === "string" &&
        validUrl(item.url)
    ).slice(0, 100);

    queueIndex = Math.max(
        0,
        Math.min(
            queue.length - 1,
            Number(restored.index) || 0
        )
    );

    shuffleMode = restored.shuffle === true;
    repeatMode = restored.repeat === true;
}

if (!restored && !queue.length && validUrl(saved)) {
    queue.push({
        url: saved,
        title: friendlyName(saved)
    });
}

renderQueue();
saveState();

if (queue.length) {
    openEntry(queueIndex, false);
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

    queue_state = api.load("queue_state", None)

    if not isinstance(queue_state, dict):
        queue_state = None

    queue_encoded = json.dumps(
        queue_state,
        ensure_ascii=True
    ).replace("<", "\\u003c")

    html = HTML.replace(
        "__QUEUE_STATE__", queue_encoded
    )

    html = html.replace(
        "__SAVED_URL__", encoded
    )

    content = html.encode("utf-8")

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


    state = {
        "url": saved,
        "closed": False,
        "last_queue": ""
    }

    def persist_queue(value):
        if state["closed"]:
            return

        if not isinstance(value, str):
            return

        if not value or len(value) > 650000:
            return

        if value == state["last_queue"]:
            return

        try:
            data = json.loads(value)

            if not isinstance(data, dict):
                return

            items = data.get("queue", [])

            if not isinstance(items, list):
                return

            clean = []

            for item in items[:100]:
                if not isinstance(item, dict):
                    continue

                url = item.get("url", "")
                title = item.get("title", "")

                if not isinstance(url, str):
                    continue

                if not url or len(url) > 4096:
                    continue

                parsed = urlparse(url)

                if parsed.scheme != "https":
                    continue

                if parsed.hostname not in {
                    "soundcloud.com",
                    "www.soundcloud.com",
                    "m.soundcloud.com",
                    "on.soundcloud.com"
                }:
                    continue

                if (
                    parsed.username
                    or parsed.password
                    or parsed.port
                ):
                    continue

                clean.append({
                    "url": url,
                    "title": str(title)[:180]
                })

            index = max(
                0,
                min(
                    len(clean) - 1,
                    int(data.get("index", 0))
                )
            )

            result = {
                "queue": clean,
                "index": index,
                "shuffle": data.get("shuffle") is True,
                "repeat": data.get("repeat") is True
            }

            api.save("queue_state", result)

            state["last_queue"] = value

        except Exception:
            return

    def sync():
        if not state["closed"]:
            view.page().runJavaScript(
                "window.novaQueueState || ''",
                persist_queue
            )

    timer = api.every(1200, sync)

    def shutdown():
        if state["closed"]:
            return

        state["closed"] = True

        timer.stop()

        server.shutdown()
        server.server_close()

    QApplication.instance().aboutToQuit.connect(
        shutdown
    )

    page.nova_music_server = server
    page.nova_music_view = view
    page.nova_music_timer = timer
