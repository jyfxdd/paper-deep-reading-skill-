# Paper Deep Reading · 2.2

先看一次预测从输入到输出怎么走，再沿着原图核对关键模块。默认讲义把训练、对照与局限放在主线之后，按需展开工程和复现细节。

**例如，模型能预测未来，推理时它已经知道什么？** 追查每个输入是在现场测得、从历史估计，还是由外部提前给定。再看新信息何时真正改变输出。[读一遍 20 毫秒的更新示例](examples/online.md)。

[手算 token 与注意力](examples/README.md) · [模型架构阅读法](references/architecture.md) · [精读输出规范](references/report.md) · [完整审计](references/audit.md) · [版本变更](CHANGELOG.md)

## 安装

将整个仓库放到支持 SKILL.md 的 Agent 的技能目录，目录名用 paper-deep-reading。已安装旧版时先保留本地修改，再同步整个目录。以下为 Codex 的首次安装示例，QoderWork 可通过 GitHub 导入同一地址。

~~~sh
git clone https://github.com/jyfxdd/paper-deep-reading-skill-.git ~/.codex/skills/paper-deep-reading
cd ~/.codex/skills/paper-deep-reading
python -m pip install -r requirements.txt
python -m unittest discover -s tests
~~~

在新会话中提供 PDF、论文链接或文本。示例请求如下。

> 用 paper-deep-reading 讲这篇论文。沿一条样本讲清谁输入了什么、新模块改了哪一步、去掉后结果差多少。把原图和一轮手算放在 Markdown 里。

Agent 负责语义分析、边界确认和写作。脚本负责 PDF 候选、局部渲染和静态校验。默认交付 papers/<id>/README.md 与 figures/，可以指定其他目录。覆盖不足时明确列出缺失部分。仅有摘要不作全文结论。保留初学、进阶、专家三档及速读选项。公式采用 LaTeX。

## 交付前检查

在 Skill 目录运行 `python scripts/check.py papers/example/README.md`，可追加多个报告路径。行内图片使用报告目录下的相对路径，含空格时可写成 `figures/method%201.png`。检查器不会下载图片。请另行对照同一版本的原文，核实图例、指标条件和页码。示例中还演算了为什么屏蔽一个键后仍可能存在间接信息路径。

## 参考项目与依赖

- [PDFFigures 2](https://github.com/allenai/pdffigures2/tree/3d7ad46753d4a315cccd1c2bcab398380e88c534)（Apache-2.0）启发了图注候选与页面区域分开确认的流程。这里使用独立实现，未移植其 Scala 检测器。
- [pdfplumber](https://github.com/jsvine/pdfplumber)（MIT）可作为文本与坐标复核工具。主脚本使用 [pypdfium2](https://github.com/pypdfium2-team/pypdfium2) 渲染矢量图文并通过 [Pillow](https://github.com/python-pillow/Pillow) 输出 PNG。两者由用户环境安装，项目不再分发其二进制文件。分发环境时保留各包及 PDFium 随附的许可证。
- [ChatPaper](https://github.com/kaixindelele/ChatPaper) 用于对照分段阅读方式。此处采用单篇阅读与本地脚本，未引入外部 API、源码或素材。

## License

MIT · [LICENSE](LICENSE)
