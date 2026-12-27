# Paper Deep Reading · 2.1

跟一个输入样本走完整篇论文。每条箭头都能回答“传了什么、张量多大、这一步改了什么、下一层如何使用它”。

[看一个可手算的例子](examples/README.md) · [模型架构阅读法](references/architecture.md) · [精读输出规范](references/report.md) · [版本变更](CHANGELOG.md)

## 安装

将整个仓库放到支持 SKILL.md 的 Agent 的技能目录，目录名用 paper-deep-reading。已安装旧版时先保留本地修改，再同步整个目录。以下为 Codex 的首次安装示例，QoderWork 可通过 GitHub 导入同一地址。

~~~sh
git clone https://github.com/jyfxdd/paper-deep-reading-skill-.git ~/.codex/skills/paper-deep-reading
cd ~/.codex/skills/paper-deep-reading
python -m pip install -r requirements.txt
python -m unittest discover -s tests
~~~

在新会话中提供 PDF、论文链接或文本。示例请求如下。

> 用 paper-deep-reading 精读这篇论文。先解释一张图里有几个 token，再跟一个位置走到输出。把原图、资源开销和消融证据保存在 Markdown 里。

Agent 负责语义分析、边界确认和写作。脚本负责 PDF 候选、局部渲染和静态校验。默认交付 papers/<id>/README.md 与 figures/，可以指定其他目录。覆盖不足时明确列出缺失部分。仅有摘要不作全文结论。保留初学、进阶、专家三档及速读选项。公式采用 LaTeX。

## 交付前检查

在 Skill 目录运行 `python scripts/check.py papers/example/README.md`，可追加多个报告路径。行内图片使用报告目录下的相对路径，含空格时可写成 `figures/method%201.png`。检查器不会下载图片。请另行对照同一版本的原文，核实图例、指标条件和页码。示例中还演算了为什么屏蔽一个键后仍可能存在间接信息路径。

## 参考项目与依赖

- [PDFFigures 2](https://github.com/allenai/pdffigures2/tree/3d7ad46753d4a315cccd1c2bcab398380e88c534)（Apache-2.0）启发了图注候选与页面区域分开确认的流程。这里使用独立实现，未移植其 Scala 检测器。
- [pdfplumber](https://github.com/jsvine/pdfplumber)（MIT）可作为文本与坐标复核工具。主脚本使用 [pypdfium2](https://github.com/pypdfium2-team/pypdfium2) 渲染矢量图文并通过 [Pillow](https://github.com/python-pillow/Pillow) 输出 PNG。两者由用户环境安装，项目不再分发其二进制文件。分发环境时保留各包及 PDFium 随附的许可证。
- [ChatPaper](https://github.com/kaixindelele/ChatPaper) 用于对照分段阅读方式。此处采用单篇阅读与本地脚本，未引入外部 API、源码或素材。

## License

MIT · [LICENSE](LICENSE)
