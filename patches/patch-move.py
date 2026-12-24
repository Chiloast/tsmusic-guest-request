import subprocess, sys

def run(*args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != 0:
        print("FAIL", args, r.stdout, r.stderr); sys.exit(1)
    return r.stdout.strip()

cid = run("sudo", "docker", "ps", "-q").splitlines()[0]
run("sudo", "docker", "cp", f"{cid}:/app/dist/web/api/player.js", "/tmp/player.js")
src = open("/tmp/player.js", encoding="utf-8").read()
if "/queue/move" in src:
    print("ALREADY_PATCHED")
else:
    anchor = 'router.delete("/:botId/queue/:index"'
    if anchor not in src:
        print("ANCHOR_NOT_FOUND"); sys.exit(2)
    route = '''router.post("/:botId/queue/move", authorize({ roomPlayback: true, capability: "player.queue", guestFlag: "removeClear" }), async (req, res) => {
        try {
            const bot = req.bot;
            const q = bot.getQueueManager();
            const from = Number(req.body?.from);
            const to = Number(req.body?.to);
            if (!Number.isInteger(from) || !Number.isInteger(to) || from < 0 || to < 0 || from >= q.songs.length || to >= q.songs.length) {
                return res.status(400).json({ error: "Invalid queue index" });
            }
            if (from <= q.currentIndex || to <= q.currentIndex) {
                return res.status(400).json({ error: "Cannot move played or current song" });
            }
            const [song] = q.songs.splice(from, 1);
            q.songs.splice(to, 0, song);
            const remap = (idx) => {
                if (idx === from) return to;
                if (from < to && idx > from && idx <= to) return idx - 1;
                if (to < from && idx >= to && idx < from) return idx + 1;
                return idx;
            };
            q.playedIndices = new Set([...q.playedIndices].map(remap));
            q.history = q.history.map(remap);
            q.forwardStack = q.forwardStack.map(remap);
            q.mutation++;
            res.json({ ok: true });
        } catch (err) {
            res.status(500).json({ error: err.message });
        }
    });
    '''
    src = src.replace(anchor, route + anchor, 1)
    open("/tmp/player.js", "w", encoding="utf-8").write(src)
    run("sudo", "docker", "cp", "/tmp/player.js", f"{cid}:/app/dist/web/api/player.js")
    print("PATCHED")
run("sudo", "docker", "commit", cid, "tsmusicbot-cn:latest")
run("sudo", "docker", "restart", cid)
print("RESTARTED")
