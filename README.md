# code-history-short：用代码画竖屏历史动画短片的 Claude Code Skill

不用视频模型，也不用生图模型，每根线都是代码画出来的。

用 Claude Code 一步一步聊，做出 60 到 90 秒的竖屏历史动画：粗线条、大块纯色、大鼻子小人，结尾反转。适合 YouTube Shorts、抖音、视频号、B 站竖屏。

![8 步做法](assets/12_8步做法.jpg)

## 能做什么

- 拆爆款样片：量语速、镜头长度、运镜比例、字幕样式，判断样片是不是 AI 生成的。
- 选故事、写脚本：一句话能说出反转，开头结尾能接上循环播。
- 配音并导出每个词的时间，镜头、动作、字幕、音效全按它对齐。
- 分镜、画风、人物、运镜，先出 15 到 20 秒开头，过了再出全片。
- 10 个真实踩过的坑和绕法。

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

## 需要的工具

只有 Claude Code 需要付费会员，其他全免费：

| 工具 | 干什么 |
|---|---|
| Python + numpy、opencv-python、Pillow、resvg_py | 画画、处理图片、写字幕 |
| edge-tts | 免费配音，导出每个词的时间 |
| ffmpeg | 把图片和声音合成视频 |
| yt-dlp | 把样片存下来研究 |

![工具清单](assets/03_工具清单.jpg)

## 文件

```
code-history-short/
├── SKILL.md                 # 8 步流程和规矩（给 Claude 读的）
└── references/
    ├── prompts.md           # 9 段可以直接复制的提示词 + 纠偏话术
    └── pitfalls.md          # 10 个坑和绕法
assets/                      # README 配图
```

## 注意

- 样片只拿来研究讲法和节奏，不要搬运别人的视频。
- edge-tts 的商用授权没有写清楚，要商用请换一个写明能商用的配音。
- incompetech 的配乐是 CC BY，发布时要在简介里署名作者。
