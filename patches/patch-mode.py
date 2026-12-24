import os, subprocess, sys

home = os.path.expanduser("~")
work = os.path.join(home, "player-patched.js")
cid = subprocess.check_output(["sudo", "docker", "ps", "-q"], text=True).splitlines()[0].strip()
subprocess.check_call(["sudo", "docker", "cp", f"{cid}:/app/dist/web/api/player.js", work])
subprocess.check_call(["sudo", "chown", f"{os.getuid()}:{os.getgid()}", work])
src = open(work, encoding="utf-8").read()
old = 'router.post("/:botId/mode", authorize({ roomPlayback: true, capability: "player.control", guestFlag: "playMode" })'
new = 'router.post("/:botId/mode", authorize({ roomPlayback: true, capability: "player.control", guestFlag: "removeClear" })'
if new in src:
    print("ALREADY_PATCHED")
elif old in src:
    open(work, "w", encoding="utf-8").write(src.replace(old, new, 1))
    subprocess.check_call(["sudo", "docker", "cp", work, f"{cid}:/app/dist/web/api/player.js"])
    print("PATCH_OK")
else:
    print("PATTERN_NOT_FOUND")
    sys.exit(1)
subprocess.check_call(["sudo", "docker", "exec", cid, "rm", "-f", "/app/web/dist/dbg.txt"])
subprocess.check_call(["sudo", "docker", "commit", cid, "tsmusicbot-cn:latest"])
print("COMMIT_OK")
