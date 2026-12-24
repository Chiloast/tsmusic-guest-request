# TS Music Guest Request

TeamSpeak 音乐机器人游客点歌页（单文件 `guest-request.html`），配合 ZHANGTIANYAO1/teamspeak-music-bot 使用。

- 网易云 / B站搜索点歌、歌单/合集、收藏
- 队列拖动排序、批量删除、播放模式切换
- 扁平唱片 + 100°弧形音量（1% = 1°，50% 在3点方向）
- 在线人数、雪花背景与鼠标轨迹
- `patches/` 为后端补丁：队列移动、模式权限、在线人数、中文命令等

部署：将 `guest-request.html` 放入机器人容器 `/app/web/dist/`。
