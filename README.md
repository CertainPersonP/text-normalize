# text-normalize

订正文档体例与排版的 AI skill。它读入一份已经写好的文档，判断文体，对照该文体的必备要素检查骨架，再查字符、版面与内部自洽，出分级报告；用户确认之后才动原稿。

不是代写，也不是润色。润色管句子顺不顺，它管这份文档能不能用。

## 覆盖的文种

| 文种 | 判定依据 |
|---|---|
| 商业计划书、活动策划书 | 投资人尽调与审批追问 |
| 项目申报书、可行性研究报告 | 主管部门评审与审批口径 |
| 合同（十三类） | 条款要素表与民法典条文 |
| 学位论文、期刊论文 | 国标、本校规范、期刊投稿指南 |
| 党政机关公文 | GB/T 9704 |
| 普通文本 | 可替换性检验与结构扫描 |

## 安装

把 `text-normalize/` 整个目录放到你的 skills 目录下，确保 `SKILL.md` 在该目录根部。

Claude Code 等平台可直接上传 `text-normalize.zip`，包内顶层目录为 `text-normalize/`。

## 目录结构

```
text-normalize/
├── SKILL.md                    主文件：路由、工作流、判定与问询
├── references/
│   ├── proposal.md             商业计划书与策划书
│   ├── application.md          项目申报书与可研报告
│   ├── contract.md             合同通用条款与形式硬检
│   ├── contract-types.md       十三类合同专属条款
│   ├── thesis.md               学位论文
│   ├── journal.md              期刊投稿格式
│   ├── official-doc.md         公文
│   ├── generic.md              普通文本同质化
│   ├── typography.md           空格、标点、字号行距、批次
│   ├── grading.md              七级分诊与挂起
│   ├── report-format.md        报告与问询样式
│   ├── templates.md            版式模板与重排
│   ├── tables.md               表格列定义
│   ├── format-library.md       真实样本格式档案
│   └── format-sources.md       标准与来源核验记录
├── examples/
│   └── report-example.md       一份完整交付样例
└── scripts/
    ├── scan.py                 只读扫描：空格、标点、省略号、假缩进
    └── lint_skill.py           自检：断链、陈旧表述、批次命名
```

## 脚本

两个脚本都只用标准库，不联网、不写文件、不调用外部程序。

```
python scripts/scan.py <文件或目录> [--json out.json]
python scripts/lint_skill.py [skill根目录]
```

`scan.py` 只做确定性判断，会自动跳过文献著录、目录前导符、标准号、产品名这类保护区，避免把该保留的写法当错误删掉。

## 使用

把文档路径交给它，说明这份文档给谁看。它先出报告与问询单，不会先动文件。

需要用户拿主意的事在同一轮里问完，每条附推荐答案。改动分七批勾选，重排单独授权。

## 边界

不代写内容，不编数字与文献；不判断商业模式是否成立、条款是否公平；不改作者风格；不动原稿。合同实体条款需执业律师复核。

## 许可

本仓库采用 MIT 许可证。你可以自由使用、复制、修改和分发本仓库内容，包括商业用途，只需保留版权与许可声明。详见 [LICENSE](LICENSE)。