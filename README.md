# code-history-short：用代码画竖屏历史动画短片的 Claude Code Skill

不用视频模型，也不用生图模型，每根线都是代码画出来的。

用 Claude Code 一步一步聊，做出 60 到 90 秒的竖屏历史动画：粗线条、大块纯色、大鼻子小人，结尾反转。适合 YouTube Shorts、抖音、视频号、B 站竖屏。

<p align="center"><img src="assets/demo_opening.gif" width="300" alt="鸸鹋战争开头 5 秒"></p>
<p align="center">↑ 用这套做法做出的《鸸鹋战争》开头 5 秒，每一帧都是代码画的</p>

[English](#english) · [安装](#安装) · [先跑通模板](#先跑通模板)

![8 步做法](assets/12_8步做法.jpg)

## 能做什么

- 拆爆款样片：量语速、镜头长度、运镜比例、字幕样式，判断样片是不是 AI 生成的。
- 选故事、写脚本：一句话能说出反转，开头结尾能接上循环播。
- 配音并导出每个词的时间，镜头、动作、字幕、音效全按它对齐。
- 分镜、画风、人物、运镜，先出 15 到 20 秒开头，过了再出全片。
- 10 个真实踩过的坑和绕法。
- 一套能直接跑的代码模板，和一条做完的完整例子（鸸鹋战争的脚本、分镜、史实核对）。

用这套做法做出的两条片子：1932 年澳大利亚“鸸鹋战争”（76 秒，31 个镜头），和 1859 年美英“猪战”（20 秒小样一次通过）。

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
python draw.py       # 画一个人物
python render.py     # 合成 out/demo.mp4
```

![模板跑出来的小样](assets/template_demo.jpg)

## 需要的工具

只有 Claude Code 需要付费会员，其他全免费：

| 工具 | 干什么 |
|---|---|
| Python + numpy、Pillow、resvg_py | 画画、处理图片、写字幕 |
| edge-tts | 免费配音，导出每个词的时间 |
| ffmpeg | 把图片和声音合成视频 |
| yt-dlp | 把样片存下来研究 |

![工具清单](assets/03_工具清单.jpg)

## 文件

```
code-history-short/
├── SKILL.md                 # 8 步流程和规矩（给 Claude 读的）
├── references/
│   ├── prompts.md           # 9 段可以直接复制的提示词 + 纠偏话术
│   ├── pitfalls.md          # 10 个坑和绕法
│   └── example-emu.md       # 完整例子：鸸鹋战争的脚本、分镜、史实核对
└── scripts/                 # 能直接跑的最小代码模板
    ├── script_example.py    # 旁白（换故事只改这里）
    ├── voice.py             # edge-tts 配音，导出逐词时间
    ├── draw.py              # 画风规矩 + 一个人物和背景
    └── render.py            # 按词切镜头、运镜、字幕，合成 mp4
assets/                      # README 配图
```

## 注意

- 样片只拿来研究讲法和节奏，不要搬运别人的视频。
- edge-tts 的商用授权没有写清楚，要商用请换一个写明能商用的配音。
- incompetech 的配乐是 CC BY，发布时要在简介里署名作者。

## 交作业

用这个做出了片子？欢迎在 [Issues](https://github.com/newbeeyu/code-history-short/issues) 里贴链接，也欢迎说说哪一步卡住了。

---

## English

**code-history-short** is a Claude Code skill for making 60–90 second vertical history cartoons (YouTube Shorts, TikTok) drawn entirely in code: Python + SVG + resvg + ffmpeg + edge-tts. No video models, no image models.

You act as the director. Claude studies the reference shorts you like (narration speed, shot length, camera moves, caption style, and whether they were AI-generated), helps you pick a story with a one-line twist, voices it with word-level timing, storyboards it, draws the characters in a flat-ink style, adds camera moves, and renders a 20-second opening for your approval before the full film.

What's inside:

- `SKILL.md`: the 8-step workflow with an approval gate after each step.
- `references/prompts.md`: copy-paste prompts for each step.
- `references/pitfalls.md`: 10 real mistakes and how to avoid them.
- `references/example-emu.md`: a finished 76 s film (The Emu War) — script, shot list, fact check.
- `scripts/`: a minimal runnable template (voice → drawing → timed shots and captions → mp4).

Install:

```bash
git clone https://github.com/newbeeyu/code-history-short.git
cp -r code-history-short/code-history-short ~/.claude/skills/
pip install numpy pillow resvg_py edge-tts   # plus ffmpeg
```

Then tell Claude Code: *"Make a short history cartoon in code. Set up the tools first."*

The skill's instructions are written in Chinese; Claude reads them fine and will answer in your language.

Licence: MIT. Study reference videos for pacing and storytelling only; don't re-upload other people's work. Check edge-tts terms before commercial use; credit CC BY music.
