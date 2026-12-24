import subprocess, sys

def run(*args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != 0:
        print("FAIL", args, r.stdout, r.stderr); sys.exit(1)
    return r.stdout.strip()

cid = run("sudo", "docker", "ps", "-q").splitlines()[0]
run("sudo", "docker", "cp", f"{cid}:/app/dist/web/api/player.js", "/tmp/player.js")
src = open("/tmp/player.js", encoding="utf-8").read()
if "/presence" in src:
    print("ALREADY_PATCHED")
else:
    anchor = 'router.delete("/:botId/queue/:index"'
    if anchor not in src:
        print("ANCHOR_NOT_FOUND"); sys.exit(2)
    route = '''router.post("/:botId/presence", authorize({ roomPlayback: true, capability: "player.queue", guestFlag: "removeClear" }), async (req, res) => {
        try {
            const store = globalThis.__guestPresence || (globalThis.__guestPresence = new Map());
            const now = Date.now();
            const id = String(req.body?.id || "").slice(0, 64);
            const name = String(req.body?.name || "游客").slice(0, 12) || "游客";
            if (id) store.set(id, { name, t: now });
            for (const [k, v] of store) { if (now - v.t > 25000) store.delete(k); }
            const names = [...store.values()].map((v) => v.name);
            res.json({ ok: true, count: names.length, names });
        } catch (err) {
            res.status(500).json({ error: err.message });
        }
    });
    '''
    src = src.replace(anchor, route + anchor, 1)
    open("/tmp/player.js", "w", encoding="utf-8").write(src)
    run("sudo", "docker", "cp", "/tmp/player.js", f"{cid}:/app/dist/web/api/player.js")
    print("PATCHED")
run("sudo", "docker", "restart", cid)
print("RESTARTED")
