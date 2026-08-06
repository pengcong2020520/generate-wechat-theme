# wechat-article-publisher

> 个人思考逐字稿 → Deep Research 审计 → 微信公众号草稿箱

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

`wechat-article-publisher` 是一个面向微信公众号创作的 Agent Skill。它把用户的个人思考逐字稿、语音口述、口语草稿或成熟观点，转化为保留本人写作方式、又能经受事实核验和反方追问的公众号文章，并在用户确认后完成视觉、排版和草稿发布。

## 核心能力

- **从用户原话学习风格**：严格区分用户逐字稿、助手表达和纯操作指令，避免把 AI 润色误写成用户风格。
- **四层写作模型**：同时维护写作风格、行文逻辑、思维逻辑和推理逻辑。
- **大纲门禁**：先确认标题、中心命题、主对比轴、章节承接、机制链、反方、边界和可证伪信号，再开始正文。
- **强制 Deep Research**：初稿不直接交付；先做事实、概念、因果、市场判断和反证审计，再形成研究增强稿。
- **Battle 审核**：持续根据用户反馈更新同一正文；中心结构变化时退回大纲重新确认。
- **确认后发布**：只有用户明确确认完稿后，才生成视觉、排版并推送公众号草稿箱。
- **安全替换草稿**：作者字段留空；先创建新草稿，成功后再删除同标题旧稿。

## 工作流程

1. 提取个人语料，建立四层写作卡。
2. 展示完整大纲，等待用户明确确认。
3. 写内部初稿，执行 Deep Research 和反证审计。
4. 交付研究增强稿与独立研究报告，进入反复审核。
5. 用户明确确认完稿后，生成封面与正文图、排版并创建微信草稿。

大纲未确认时不写正文；研究增强稿未确认时不生图、不发布。

## 项目结构

```text
wechat-article-publisher/
├── SKILL.md
├── references/
│   ├── style-guide.md
│   ├── personal-logic-model.md
│   ├── deep-research-protocol.md
│   ├── themes.md
│   └── publishing-pipeline.md
└── scripts/
    ├── extract_personal_transcripts.py
    ├── generate_step_image.py
    └── upload_body_images.py
```

## 安装

克隆仓库，并把其中的 skill 目录链接到 Codex 技能目录：

```bash
git clone https://github.com/pengcong2020520/wechat-article-publisher-skill.git
mkdir -p ~/.codex/skills
ln -s "$(pwd)/wechat-article-publisher-skill/wechat-article-publisher" \
  ~/.codex/skills/wechat-article-publisher
```

也可以将仓库中的 `wechat-article-publisher/` 目录复制到其他支持 Agent Skills 的客户端技能目录。

## 使用

安装后，可直接提出类似请求：

```text
把这份逐字稿写成公众号文章。
按我的风格把这个观点整理成推文。
对这篇成稿做 Deep Research。
确认完稿，可以推送到公众号草稿箱。
```

完整行为约束见 [`wechat-article-publisher/SKILL.md`](wechat-article-publisher/SKILL.md)。

## 发布配置

发布到微信公众号前，需要准备公众号 `AppID`、`AppSecret` 和可调用草稿接口的账号权限。凭证应保存在本地环境，不要提交到 GitHub。

正文图和封面按以下顺序生成：

```text
gpt-image-2 → StepFun step-image-edit-2 → HTML/Playwright
```

StepFun 路径使用每位安装者自己的 `STEP_API_KEY`：

```bash
export STEP_API_KEY="your_stepfun_api_key"
python3 wechat-article-publisher/scripts/generate_step_image.py --check-env
```

详细的视觉、微信 CSS、素材上传、草稿创建和故障处理规则见 [`publishing-pipeline.md`](wechat-article-publisher/references/publishing-pipeline.md) 与 [`themes.md`](wechat-article-publisher/references/themes.md)。

## 测试

```bash
python3 -m unittest discover -s tests
```

## License

MIT © 2025
