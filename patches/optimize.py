import pathlib
p = pathlib.Path.home()/"workspace/tsmusic/opt/guest-request.html"
s = p.read_text()
def rep(old,new,n=1):
    global s
    assert s.count(old)>=n, old[:80]
    s=s.replace(old,new,n)

# CSS perf
rep("filter: blur(44px) saturate(135%) brightness(0.75);","filter: blur(36px) saturate(135%) brightness(0.75);\n      contain: strict;")
rep("transition: all 0.14s ease;","transition: color 0.14s ease, background-color 0.14s ease, border-color 0.14s ease;")
rep("transition: all 0.12s ease;","transition: color 0.12s ease, background-color 0.12s ease, border-color 0.12s ease;")
# content-visibility for long lists (append before </style> first occurrence)
rep("</style>", """    /* 性能：长列表离屏项跳过渲染 */
    .queue-item, .song-row, .playlist-row, .part-item {
      content-visibility: auto;
      contain-intrinsic-size: auto 52px;
    }
    #snowCanvas { contain: strict; }
    img { decoding: async; }
  </style>""")

# Poll faster but cheaper
rep("const POLL_INTERVAL_MS = 5000;","const POLL_INTERVAL_MS = 3000;")

# Single request poll when bot known (queue response carries status)
rep("""          const [botData, queueData] = await Promise.all([
            apiFetch("/api/bot"),
            apiFetch("/api/player/" + encodeURIComponent(state.botId) + "/queue")
          ]);""",
"""          const queueData = await apiFetch("/api/player/" + encodeURIComponent(state.botId) + "/queue");
          const botData = (queueData && queueData.status)
            ? { bots: [queueData.status] }
            : await apiFetch("/api/bot");""")

# Queue list rebuild skip when unchanged
rep("""        if (queue.length === 0) {
          el.queueList.innerHTML = '<div class="queue-empty">当前播放队列为空</div>';
          return;
        }""",
"""        if (queue.length === 0) {
          if (state._queueSig !== "empty") {
            state._queueSig = "empty";
            el.queueList.innerHTML = '<div class="queue-empty">当前播放队列为空</div>';
          }
          return;
        }
        const queueSig = curIdx + "|" + Math.floor(curRemain / 30) + "|" +
          (state.batchMode ? "b" + (state.batchSelected ? state.batchSelected.size : 0) : "") + "|" +
          state.confirmDelIdx + "|" +
          queue.map((it) => (it.id || "") + ":" + (it.name || "")).join(",");
        if (queueSig === state._queueSig) return;
        state._queueSig = queueSig;""")

# Progress DOM writes only when second changes
rep("""        if (!state.seeking) {
          const cur = getLiveElapsed();""",
"""        if (!state.seeking) {
          const cur = getLiveElapsed();
          const secKey = Math.floor(cur) + "/" + Math.floor(dur);
          if (state._progressSecKey === secKey) return;
          state._progressSecKey = secKey;""")

# Volume realtime a bit faster
rep("const wait = 120 - (now - (state.volLastSentAt || 0));","const wait = 80 - (now - (state.volLastSentAt || 0));")

# Snow: DPR cap, fewer flakes, 30fps, pause hidden, debounced resize
rep("const dpr = Math.min(2, window.devicePixelRatio || 1);","const dpr = Math.min(1.5, window.devicePixelRatio || 1);")
rep("const count = Math.max(50, Math.min(130, Math.round(W * H / 16000)));","const count = Math.max(40, Math.min(90, Math.round(W * H / 24000)));")
rep("""        resize();
        window.addEventListener("resize", resize);""",
"""        resize();
        let resizeTimer = null;
        window.addEventListener("resize", () => {
          clearTimeout(resizeTimer);
          resizeTimer = setTimeout(resize, 180);
        });""")
rep("""        const tick = (now) => {
          const dt = Math.min(50, now - last) / 16.7;""",
"""        const tick = (now) => {
          if (document.hidden) { last = now; requestAnimationFrame(tick); return; }
          if (now - last < 33) { requestAnimationFrame(tick); return; }
          const dt = Math.min(50, now - last) / 16.7;""")

p.write_text(s)
print(len(s.encode()))
