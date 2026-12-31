# code-history-short：用代码画竖屏历史动画短片的 Claude Code Skill

不用视频模型，也不用生图模型，每根线都是代码画出来的。

用 Claude Code 一步一步聊，做出 60 到 90 秒的竖屏历史动画：粗线条、大块纯色、大鼻子小人，结尾反转。适合 YouTube Shorts、抖音、视频号、B 站竖屏。

<p align="center">
<img src="assets/demo_captain.gif" width="270" alt="科佩尼克上尉开头 5 秒">
<img src="assets/demo_opening.gif" width="270" alt="鸸鹋战争开头 5 秒">
</p>
<p align="center">↑ 用这套做法做出的两条片子的开头 5 秒：《科佩尼克上尉》和《鸸鹋战争》，每一帧都是代码画的</p>

[English](#english) · [安装](#安装) · [先跑通模板](#先跑通模板) · [更新记录](CHANGELOG.md)

> **v1.1 新增：** 先搭骨架再画人、导演镜头表、照着笑点剪配乐、成片自动检查，还有第二条完整例子。

![8 步做法](assets/12_8步做法.jpg)

## 能做什么

- 拆爆款样片：量语速、镜头长度、运镜比例、字幕样式，判断样片是不是 AI 生成的。
- 选故事、写脚本：一句话能说出反转，开头结尾能接上循环播。
- 配音并导出每个词的时间，镜头、动作、字幕、音效全按它对齐。
- 写镜头表：每个镜头怎么拍、为什么这样拍、笑点落在第几秒，写完再画。
- 画人先搭骨架：骨头长度写死，手够不着就报错，不会偷偷把胳膊拉长。
- 分层运镜，先出 15 到 20 秒开头，过了再出全片。
- 配乐：量出曲子的拍子和段落，照着笑点剪，说话时音乐自动退后。
- 成片自动检查：每个镜头三张图、响度、停帧、运镜比例。
- 18 个真实踩过的坑和绕法，两条做完的完整例子。

用这套做法做出的片子：1906 年德国“科佩尼克上尉”（51 秒，16 个镜头），1932 年澳大利亚“鸸鹋战争”（76 秒，31 个镜头），和 1859 年美英“猪战”（20 秒小样一次通过）。

![科佩尼克上尉的 16 个镜头](assets/15_科佩尼克上尉_16镜.jpg)

《科佩尼克上尉》的场景另外用 Blender 搭了简单的立体模型，人物还是平面画。模板里没有这部分代码，做法和代价写在[镜头表指南](code-history-short/references/directing.md)里。

![先搭骨架，再穿衣服](assets/16_先搭骨架.jpg)

![音乐停在哪，笑点就在哪](assets/17_音乐停在哪.jpg)

![开场 4 秒](assets/07_开场4秒.jpg)

![换个故事：猪战](assets/14_换个故事_猪战.jpg)

## 安装

下载这个仓库，把里面的 `code-history-short` 文件夹复制到 Claude Code 的 skills 目录：

```bash
git clone https://github.com/newbeeyu/code-history-short.git
cp -r code-history-short/code-history-short ~/.claude/skills/
```

不会用 git 的话：点页面上绿色的 Code 按钮 → Download ZIP，解压后把里面的 `code-history-short` 文件夹放进 `~/.claude/skills/`。

然后在 Claude Code 里说一句：

```text
用代码帮我做一条历史动画短片，先帮我把工具装好。
```

## 先跑通模板

装好后可以先跑一遍模板，几分钟出一条 10 秒小样，确认电脑上的工具都好用：

```bash
pip install numpy pillow resvg_py edge-tts   # 另外要装 ffmpeg
cd ~/.claude/skills/code-history-short/scripts
python voice.py      # 配音 + 逐词时间
python draw.py       # 画一个半身人物
python skeleton.py   # 画一个全身的人，旁边叠上骨架
python mix.py        # 混声音（没配音乐也能跑）
python render.py     # 合成 out/demo.mp4
python check.py      # 检查成片，出一张总览图 out/check.jpg
```

![模板跑出来的小样](assets/template_demo.jpg)

## 需要的工具

只有 Claude Code 需要付费会员，其他全免费：

| 工具 | 干什么 |
|---|---|
| Python + numpy、Pillow、resvg_py | 画画、处理图片、写字幕 |
| edge-tts | 免费配音，导出每个词的时间 |
| ffmpeg | 把图片和声音合成视频 |
| opencv-python（可选） | 量镜头停着、慢动、快动各占多少 |
| yt-dlp | 把样片存下来研究 |

![工具清单](assets/03_工具清单.jpg)

## 文件

```
code-history-short/
├── SKILL.md                 # 8 步流程和规矩（给 Claude 读的）
├── references/
│   ├── prompts.md           # 10 段可以直接复制的提示词 + 纠偏话术
│   ├── directing.md         # 镜头表怎么写：先当导演，再动手画
│   ├── music.md             # 配乐怎么找、怎么量、怎么照着笑点剪
│   ├── pitfalls.md          # 18 个坑和绕法
│   ├── example-emu.md       # 完整例子一：鸸鹋战争
│   └── example-captain.md   # 完整例子二：科佩尼克上尉
└── scripts/                 # 能直接跑的最小代码模板
    ├── script_example.py    # 旁白（换故事只改这里）
    ├── voice.py             # edge-tts 配音，导出逐词时间
    ├── draw.py              # 画风规矩 + 一个半身人物和背景
    ├── skeleton.py          # 先搭骨架再穿衣服，够不着就报错
    ├── camera.py            # 分层运镜 + 镜头表检查
    ├── render.py            # 按词切镜头、字幕，合成 mp4
    ├── beat.py              # 量曲子的拍子、段落和最后一声
    ├── sound_example.py     # 音乐和音效放在第几秒（换故事改这里）
    ├── mix.py               # 混音：说话时音乐自动退后
    └── check.py             # 检查成片
assets/                      # README 配图
```

## 注意

- 样片只拿来研究讲法和节奏，不要搬运别人的视频。
- edge-tts 的商用授权没有写清楚，要商用请换一个写明能商用的配音。
- 仓库里不带音乐。自己找的录音要核对授权；incompetech 的配乐是 CC BY，发布时要在简介里署名作者。

## 交作业

用这个做出了片子？欢迎在 [Issues](https://github.com/newbeeyu/code-history-short/issues) 里贴链接，也欢迎说说哪一步卡住了。

---

## English

**code-history-short** is a Claude Code skill for making 60–90 second vertical history cartoons (YouTube Shorts, TikTok) drawn entirely in code: Python + SVG + resvg + ffmpeg + edge-tts. No video models, no image models.

You act as the director. Claude studies the reference shorts you like (narration speed, shot length, camera moves, caption style, and whether they were AI-generated), helps you pick a story with a one-line twist, voices it with word-level timing, storyboards it, draws the characters in a flat-ink style, adds layered camera moves, cuts real recordings to the jokes, and renders a 20-second opening for your approval before the full film.

What's inside:

- `SKILL.md`: the 8-step workflow with an approval gate after each step.
- `references/prompts.md`: copy-paste prompts for each step.
- `references/directing.md`: how to write a shot list with a reason and a joke time for every shot.
- `references/music.md`: finding real recordings, measuring them, and cutting them to the jokes.
- `references/pitfalls.md`: 18 real mistakes and how to avoid them.
- `references/example-emu.md`, `references/example-captain.md`: two finished films (76 s and 51 s) with script, shot list and fact check.
- `scripts/`: a runnable template: voice → skeleton-based figures → layered camera → captions → music mix → final check.

New in v1.1: figures built on fixed bone lengths (it stops with an error instead of stretching an arm), a shot-list checker, music ducking and beat measuring, and an automatic review sheet of the finished film. See [CHANGELOG.md](CHANGELOG.md).

Install:

```bash
git clone https://github.com/newbeeyu/code-history-short.git
cp -r code-history-short/code-history-short ~/.claude/skills/
pip install numpy pillow resvg_py edge-tts   # plus ffmpeg
```

Then tell Claude Code: *"Make a short history cartoon in code. Set up the tools first."*

The skill's instructions are written in Chinese; Claude reads them fine and will answer in your language.

Licence: MIT. Study reference videos for pacing and storytelling only; don't re-upload other people's work. Check edge-tts terms before commercial use; credit CC BY music.
