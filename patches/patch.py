import sys
p='guest-request.html'
s=open(p,encoding='utf-8').read()
def rep(a,b,n=1):
    global s
    assert a in s, a[:80]
    s=s.replace(a,b,n)

# CSS
rep('  </style>', '''    .queue-eta { font-size:12px; color:#94a3b8; white-space:nowrap; }
    .badge-inqueue { background:rgba(245,158,11,.18); color:#fbbf24; }
    .lyrics-drawer { display:none; margin-top:12px; border-top:1px solid rgba(148,163,184,.18); padding-top:10px; }
    .lyrics-drawer.open { display:block; }
    .lyrics-scroll { max-height:260px; overflow-y:auto; text-align:center; padding:8px 4px; scroll-behavior:smooth; }
    .lyrics-line { padding:5px 8px; font-size:14px; line-height:1.5; color:#94a3b8; border-radius:8px; transition:all .3s; }
    .lyrics-line.active { color:#fff; font-size:16px; font-weight:700; background:rgba(239,68,68,.14); }
    .lyrics-empty { text-align:center; color:#94a3b8; font-size:13px; padding:16px 0; }
    .history-card { margin-top:14px; }
    .history-head { display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; }
    .history-title { font-size:15px; font-weight:700; }
    .history-clear { background:none; border:none; color:#94a3b8; font-size:12px; cursor:pointer; }
    .history-sub { font-size:12px; color:#94a3b8; margin:10px 0 6px; }
    .history-item { display:flex; align-items:center; gap:10px; padding:7px 4px; border-bottom:1px solid rgba(148,163,184,.1); }
    .history-rank { width:22px; text-align:center; font-weight:700; color:#f87171; flex:none; }
    .history-main { flex:1; min-width:0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; font-size:14px; }
    .history-count { font-size:12px; color:#fbbf24; white-space:nowrap; }
    .history-add { flex:none; padding:6px 12px; border-radius:999px; border:1px solid rgba(239,68,68,.5); background:rgba(239,68,68,.12); color:#fca5a5; font-size:12px; cursor:pointer; }
    .history-empty { color:#94a3b8; font-size:13px; padding:10px 0; }
  </style>''')

# HTML: lyrics button after skip button block
rep('''            <span>跳过</span>
          </button>''','''            <span>跳过</span>
          </button>
          <button id="lyricsBtn" type="button" class="ctrl-btn" aria-expanded="false">
            <span>歌词</span>
          </button>''')

# HTML: lyrics drawer after queue drawer close (before </section> of player card)
rep('''        <div id="queueList" class="queue-list"></div>
      </div>
    </section>''','''        <div id="queueList" class="queue-list"></div>
      </div>

      <div id="lyricsDrawer" class="lyrics-drawer">
        <div id="lyricsScroll" class="lyrics-scroll"><div class="lyrics-empty">点「歌词」加载当前歌曲歌词</div></div>
      </div>
    </section>''')

# HTML: history section before </main>
rep('  </main>','''    <section class="card history-card" aria-label="点歌记录与热门排行">
      <div class="history-head">
        <span class="history-title">点歌记录 / 热门排行</span>
        <button id="historyClearBtn" type="button" class="history-clear">清空记录</button>
      </div>
      <div class="history-sub">热门排行（本机记录）</div>
      <div id="rankList"></div>
      <div class="history-sub">最近点歌</div>
      <div id="historyList"></div>
    </section>
  </main>''')

# state
rep('        biliPending: null,','''        biliPending: null,
        lyricsOpen: false,
        lyricsLines: [],
        lyricsSongKey: "",
        lyricsActiveIdx: -1,''')

# el refs
rep('        biliCancelBtn: document.getElementById("biliCancelBtn")','''        biliCancelBtn: document.getElementById("biliCancelBtn"),
        lyricsBtn: document.getElementById("lyricsBtn"),
        lyricsDrawer: document.getElementById("lyricsDrawer"),
        lyricsScroll: document.getElementById("lyricsScroll"),
        rankList: document.getElementById("rankList"),
        historyList: document.getElementById("historyList"),
        historyClearBtn: document.getElementById("historyClearBtn")''')

# helpers after songKey
rep('''      function songKey(song) {
        return (song.platform || "netease") + ":" + String(song.id);
      }''','''      function songKey(song) {
        return (song.platform || "netease") + ":" + String(song.id);
      }

      function queueIndexOfSong(song) {
        if (!song) return -1;
        return (state.queue || []).findIndex((item) =>
          String(item.id) === String(song.id) &&
          (!song.platform || !item.platform || item.platform === song.platform));
      }

      function formatWait(sec) {
        if (!Number.isFinite(sec) || sec <= 0) return "马上";
        if (sec < 60) return "约 " + Math.ceil(sec) + " 秒后";
        const m = Math.floor(sec / 60);
        const r = Math.round(sec % 60);
        return r > 0 ? ("约 " + m + " 分 " + r + " 秒后") : ("约 " + m + " 分钟后");
      }

      /* 点歌记录（存本机浏览器） */
      const HISTORY_KEY = "guestRequestHistoryV1";
      function loadHistory() {
        try { return JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]"); } catch (_) { return []; }
      }
      function recordHistory(song) {
        try {
          const list = loadHistory();
          list.unshift({ id: song.id, platform: song.platform || "netease", name: song.name || "未知歌曲", artist: song.artist || "", coverUrl: song.coverUrl || "", duration: song.duration || 0, album: song.album || "", ts: Date.now() });
          localStorage.setItem(HISTORY_KEY, JSON.stringify(list.slice(0, 200)));
        } catch (_) {}
        renderHistory();
      }
      function renderHistory() {
        const list = loadHistory();
        if (!list.length) {
          el.rankList.innerHTML = '<div class="history-empty">还没有点歌记录，点一首就会出现在这里</div>';
          el.historyList.innerHTML = "";
          return;
        }
        const counts = new Map();
        list.forEach((it) => {
          const k = it.platform + ":" + it.id;
          if (!counts.has(k)) counts.set(k, { song: it, count: 0 });
          counts.get(k).count++;
        });
        const ranked = [...counts.values()].sort((a, b) => b.count - a.count).slice(0, 10);
        el.rankList.innerHTML = "";
        ranked.forEach((entry, i) => {
          el.rankList.appendChild(buildHistoryItem(entry.song, i + 1, entry.count));
        });
        const seen = new Set();
        const recent = [];
        for (const it of list) {
          const k = it.platform + ":" + it.id;
          if (seen.has(k)) continue;
          seen.add(k); recent.push(it);
          if (recent.length >= 10) break;
        }
        el.historyList.innerHTML = "";
        recent.forEach((it) => el.historyList.appendChild(buildHistoryItem(it, 0, 0)));
      }
      function buildHistoryItem(song, rank, count) {
        const row = document.createElement("div");
        row.className = "history-item";
        const inQ = queueIndexOfSong(song) >= 0;
        row.innerHTML =
          (rank ? '<span class="history-rank">' + rank + "</span>" : "") +
          '<span class="history-main">' + escapeHtml(song.name) +
          (song.artist ? ' <span style="color:#94a3b8">- ' + escapeHtml(song.artist) + "</span>" : "") + "</span>" +
          (count > 1 ? '<span class="history-count">点了 ' + count + " 次</span>" : "") +
          (inQ ? '<span class="tag-badge badge-inqueue">已在队列</span>' : "");
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "history-add";
        btn.textContent = "再点一首";
        btn.addEventListener("click", () => requestAddSong(Object.assign({}, song), "tail", null));
        row.appendChild(btn);
        return row;
      }

      /* 歌词 */
      async function loadLyrics() {
        const song = state.bot && state.bot.currentSong;
        if (!song) {
          el.lyricsScroll.innerHTML = '<div class="lyrics-empty">当前没有正在播放的歌曲</div>';
          state.lyricsLines = []; state.lyricsSongKey = "";
          return;
        }
        const key = songKey(song);
        if (key === state.lyricsSongKey && state.lyricsLines.length) return;
        state.lyricsSongKey = key;
        state.lyricsActiveIdx = -1;
        el.lyricsScroll.innerHTML = '<div class="lyrics-empty">加载歌词中…</div>';
        try {
          const data = await apiFetch("/api/music/lyrics/" + encodeURIComponent(String(song.id).split("?")[0]) + "?platform=" + encodeURIComponent(song.platform || "netease"));
          const lines = (data && Array.isArray(data.lyrics)) ? data.lyrics : [];
          if (state.lyricsSongKey !== key) return;
          state.lyricsLines = lines;
          if (!lines.length) {
            el.lyricsScroll.innerHTML = '<div class="lyrics-empty">这首歌暂无歌词</div>';
            return;
          }
          el.lyricsScroll.innerHTML = lines.map((l, i) =>
            '<div class="lyrics-line" data-idx="' + i + '">' + escapeHtml(l.text || "") +
            (l.translation ? '<div style="font-size:12px;opacity:.75">' + escapeHtml(l.translation) + "</div>" : "") +
            "</div>").join("");
          syncLyricsHighlight(true);
        } catch (_) {
          if (state.lyricsSongKey === key) el.lyricsScroll.innerHTML = '<div class="lyrics-empty">歌词加载失败</div>';
        }
      }
      function syncLyricsHighlight(force) {
        if (!state.lyricsOpen || !state.lyricsLines.length) return;
        const cur = getLiveElapsed();
        let idx = -1;
        for (let i = 0; i < state.lyricsLines.length; i++) {
          if ((state.lyricsLines[i].time || 0) <= cur) idx = i; else break;
        }
        if (idx === state.lyricsActiveIdx && !force) return;
        state.lyricsActiveIdx = idx;
        const nodes = el.lyricsScroll.querySelectorAll(".lyrics-line");
        nodes.forEach((n, i) => n.classList.toggle("active", i === idx));
        if (idx >= 0 && nodes[idx]) nodes[idx].scrollIntoView({ block: "center", behavior: "smooth" });
      }''')

# renderQueue ETA
rep('''        const html = queue.map((item, idx) => {''','''        let waitAcc = 0;
        if (curIdx >= 0 && currentSong) {
          const dur = Number((state.bot && state.bot.effectiveDuration) || currentSong.duration || 0);
          waitAcc = Math.max(0, dur - getLiveElapsed());
        }
        const html = queue.map((item, idx) => {''')
rep('''          return (
            '<div class="queue-item' + (isCurrent ? " current" : "") + '">' +''','''          let eta = "";
          if (isCurrent) {
            eta = '<span class="queue-eta">剩余 ' + formatTime(waitAcc) + "</span>";
          } else if (curIdx < 0 || idx > curIdx) {
            eta = '<span class="queue-eta">' + formatWait(waitAcc) + "轮到</span>";
            waitAcc += Number(item.duration || 0);
          }
          return (
            '<div class="queue-item' + (isCurrent ? " current" : "") + '">' +''')
rep('''              badge +
            "</div>"''','''              eta + badge +
            "</div>"''')

# queue hint total wait
rep('''          el.queueWaitHint.textContent = aheadTotal > 0 ? ("当前第 " + (curIdx + 1) + " 首 · 后续待播 " + aheadTotal + " 首") : ("当前位于队尾（第 " + (curIdx + 1) + " 首）");''','''          const totalWait = queue.slice(curIdx + 1).reduce((a, it) => a + Number(it.duration || 0), 0);
          el.queueWaitHint.textContent = aheadTotal > 0 ? ("当前第 " + (curIdx + 1) + " 首 · 后续待播 " + aheadTotal + " 首 · 全部播完约 " + formatTime(totalWait)) : ("当前位于队尾（第 " + (curIdx + 1) + " 首）");''')

# duplicate tag in search results
rep('''          if (song.vip) {''','''          if (queueIndexOfSong(song) >= 0) {
            const inQTag = document.createElement("span");
            inQTag.className = "tag-badge badge-inqueue";
            inQTag.textContent = "已在队列";
            titleLine.appendChild(inQTag);
          }
          if (song.vip) {''')

# duplicate guard in requestAddSong
rep('''      async function requestAddSong(song, mode, rowEl) {
        const key = songKey(song);
        if (state.btnStates.has(key)) return;''','''      async function requestAddSong(song, mode, rowEl) {
        const key = songKey(song);
        if (state.btnStates.has(key)) return;
        const dupIdx = queueIndexOfSong(song);
        if (dupIdx >= 0) {
          showToast("《" + (song.name || "歌曲") + "》已在队列第 " + (dupIdx + 1) + " 首，不用重复点", "info");
          return;
        }''')

# record history on success
rep('''          // 立即刷新队列以计算准确排位
          await fetchBotAndQueue(true);''','''          recordHistory(song);
          // 立即刷新队列以计算准确排位
          await fetchBotAndQueue(true);''')

# after queue refresh: update dup tags + lyrics song change
rep('''          renderPlayer();
          renderQueue();
          return { bot: state.bot, queue: state.queue };''','''          renderPlayer();
          renderQueue();
          if (state.searchSongs.length) renderSearchResults();
          renderHistory();
          if (state.lyricsOpen) loadLyrics();
          return { bot: state.bot, queue: state.queue };''')

# lyrics highlight in progress tick interval
rep('''            renderProgressTick();
          }
        }, 250);''','''            renderProgressTick();
            syncLyricsHighlight(false);
          }
        }, 250);''')

# bind lyrics + clear history
rep('''        el.playPauseBtn.addEventListener("click", handlePlayPause);''','''        el.playPauseBtn.addEventListener("click", handlePlayPause);
        el.lyricsBtn.addEventListener("click", () => {
          state.lyricsOpen = !state.lyricsOpen;
          el.lyricsDrawer.classList.toggle("open", state.lyricsOpen);
          el.lyricsBtn.setAttribute("aria-expanded", String(state.lyricsOpen));
          if (state.lyricsOpen) loadLyrics();
        });
        el.historyClearBtn.addEventListener("click", () => {
          try { localStorage.removeItem(HISTORY_KEY); } catch (_) {}
          renderHistory();
          showToast("点歌记录已清空", "info");
        });''')

# initial history render
rep('''      bindEvents();
      startTimers();''','''      bindEvents();
      renderHistory();
      startTimers();''')

open(p,'w',encoding='utf-8').write(s)
print('patched', len(s))
