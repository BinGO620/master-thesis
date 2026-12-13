#!/usr/bin/env python3
"""生成中期检查报告（Markdown）。

表一律由源文件程序化转出，并与源文件做数字对源校验；图取自论文原图（tools/../figs/）。
正文为手写中文。本脚本是 v1 的生成器；稿子被手改后默认拒绝覆盖，重新生成须加 --force。
"""
import hashlib
import os
import re
import subprocess
import sys

OUT_DIR = "/data/master-thesis/05_submission/school_forms/midterm_2026-12-14"
TH = "/data/master-thesis"
V008 = "438a4119"  # v008 封版的源 commit（05_submission/builds/INDEX.md）
CH3 = f"{TH}/03_main/chapters/ch3_study1.tex"
CH4 = f"{TH}/03_main/chapters/ch4_study2.tex"
P3T = "/home/cb/data/monogs-ours/papers/paper3_rewrite/sections/tables"
MD_PATH = f"{OUT_DIR}/midterm_check_report.md"
SIDE_CAR = f"{OUT_DIR}/.generated.md5"  # 最近一次生成结果的 md5，用来识别稿子是否被手改

# v008 封版各章正文汉字（03_main/tools/check_style.py 口径，2026-12-13 在干净工作区实跑核对）
V008_WORDS = {"ch1": 6512, "ch2": 7454, "ch3": 9232, "ch4": 9862, "ch5": 11465, "ch6": 5441}


def extract_tabular(path, label):
    s = open(path, encoding="utf-8").read()
    i = s.index(f"\\label{{{label}}}") if label else 0
    a = s.index("\\begin{tabular", i)
    b = s.index("\\end{tabular}", a)
    body = s[a:b]
    return re.sub(r"\\begin\{tabular\}[^\n]*", "", body, count=1)  # 去掉列格式说明与同行的工作表命令


def clean(c):
    c = re.sub(r"\\quad\s*", "", c)
    c = re.sub(r"\\cite\{[^}]*\}", "", c)
    c = c.replace("\\ ", " ").replace("~", "")
    c = c.replace("$^\\mathrm{d}$", "ᵈ")
    c = c.replace("$\\pm$", "±").replace("\\pm", "±")
    c = c.replace("$\\times$", "×").replace("\\times", "×")
    c = c.replace("$\\rightarrow$", "→").replace("\\rightarrow", "→")
    c = c.replace("\\%", "%").replace("\\_", "_")
    c = c.replace("---", "—").replace("$--$", "–").replace("--", "–")
    for _ in range(4):
        c = re.sub(r"\\(?:textbf|mathbf|text|texttt|mathrm|gate|emph|textit)\{([^{}]*)\}", r"\1", c)
    c = c.replace("$", "").replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", c).strip()


def parse(body):
    body = re.sub(r"\\(?:toprule|midrule|bottomrule)", "", body)
    rows = []
    for raw in re.split(r"\\\\", body):
        head = raw.strip()
        if head.startswith("\\multicolumn"):  # 分组标题行，整行只有一个跨列单元格
            m = re.search(r"\\multicolumn\{\d+\}\{(?:[^{}]|\{[^{}]*\})*\}\{(.*)\}\s*$", head, re.S)
            rows.append(("GROUP", clean(m.group(1))))
        elif "&" in raw:
            rows.append(("ROW", [clean(x) for x in raw.split("&")]))
    return rows


def nums(s):
    return sorted(re.findall(r"\d+(?:\.\d+)?", s))


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for r in rows:
        if r[0] == "GROUP":
            out.append(f"| **{r[1]}** |" + " |" * (len(header) - 1))
        else:
            out.append("| " + " | ".join(r[1]) + " |")
    return "\n".join(out)


def build_table(path, label, header, maps=None, header_rows=1, canonical=None):
    """源表 -> markdown 表；maps 为逐格正则替换；返回 (markdown, 行数)。数字对源失败则中止。"""
    body = extract_tabular(path, label)
    maps = maps or []
    out, seen = [], 0
    for r in parse(body):
        if r[0] == "ROW" and seen < header_rows:
            seen += 1
            continue
        if r[0] == "GROUP":
            g = r[1]
            for a, b in maps:
                g = re.sub(a, b, g)
            out.append(("GROUP", g))
        else:
            cells = []
            for c in r[1]:
                for a, b in maps:
                    c = re.sub(a, b, c)
                cells.append(c)
            out.append(("ROW", cells))
    src_text = re.sub(r"\\(?:cite|ref|label)\{[^}]*\}", "", body)  # 引用键里的数字不是数据
    dst_text = " ".join(header) + " " + " ".join(" ".join(r[1]) for r in out)
    for a, b in (canonical or []):  # 源表与输出表里叫法不同的标签，比对数字前先归一
        src_text, dst_text = re.sub(a, b, src_text), re.sub(a, b, dst_text)
    src_n = nums(re.sub(r"\\multicolumn\{\d+\}", "", src_text))
    dst_n = nums(dst_text)
    if src_n != dst_n:
        only_src = sorted({x for x in src_n if src_n.count(x) > dst_n.count(x)})
        only_dst = sorted({x for x in dst_n if dst_n.count(x) > src_n.count(x)})
        raise SystemExit(f"[{path.split('/')[-1]} {label}] 数字对源失败：源多出 {only_src}，输出多出 {only_dst}")
    if not all((r[0] == "GROUP") or len(r[1]) == len(header) for r in out):
        raise SystemExit(f"[{path.split('/')[-1]} {label}] 列数不一致")
    return md_table(header, out), len([r for r in out if r[0] == "ROW"])


def v008_counts():
    """v008 封版各章的图、表环境数（从封版源 commit 读取，不受当前工作区改动影响）。"""
    fig, tab = {}, {}
    for k in sorted(V008_WORDS):
        p = subprocess.run(["git", "-C", TH, "ls-tree", "--name-only", V008, "03_main/chapters/"],
                           capture_output=True, text=True).stdout.split()
        name = [x for x in p if x.rsplit("/", 1)[-1].startswith(k)][0]
        s = subprocess.run(["git", "-C", TH, "show", f"{V008}:{name}"], capture_output=True, text=True).stdout
        fig[k] = len(re.findall(r"\\begin\{figure", s))
        tab[k] = len(re.findall(r"\\begin\{table", s))
    return fig, tab


def main():
    parts = []
    add = parts.append

    SRC = []  # 图表数据来源，集中列在不随表提交的附录里

    def fig(name, cap, src):
        add(f"![{cap[:20]}](figs/{name}.png)\n\n**{cap}**\n")
        SRC.append((cap.split("  ")[0], src))

    def tbl(cap, body, src):
        add(f"**{cap}**\n\n{body}\n")
        SRC.append((cap.split("  ")[0], src))

    add("# 济南大学研究生学位论文中期检查报告（内容稿）\n")
    add("本稿为 v1（2026 年 12 月 13 日）。提交窗口 2026 年 12 月 14 日。栏①至栏⑦誊入官方表对应栏目，标有“随表提交”的图表作附页。"
        "五号宋体，不改表格格式，A4 双面打印，签名处碳素笔手签。\n")

    # ---------- ① ② ----------
    add("## ① 中期检查时拟定题目\n")
    add("动态场景三维高斯泼溅 SLAM 的鲁棒跟踪、地图压缩与跨会话复用研究\n")
    add("## ② 开题报告时拟定题目\n")
    add("面向动态复杂环境的语义增强点线视觉 SLAM 系统研究\n")

    # ---------- ③ ----------
    add("## ③ 题目变更原因\n")
    add(
        "开题报告的题目以点、线特征的语义增强视觉 SLAM 为对象。开题后我们按这条路线做了前期工作，遇到三方面困难。"
        "动态场景下线段特征的提取与匹配不稳定，运动物体形成的线段短、位置随时间变化，帧间容易误匹配，跟踪误差难以稳定在可用范围。"
        "工程调试成本高，点特征、线特征与语义信息三套前端要分别调参、相互对齐，更换序列就要重新调试，时间大多花在让系统跑通上，难以进入成体系的实验。"
        "可比对的公开基准与同类工作也有限，动态场景下以线特征为主的公开系统和统一协议下的评测结果都少，缺少对照条件。"
        "三点叠加，这条路线难以支撑学位论文所需的工作量。"
        "相比之下，三维高斯泼溅在近几年已有公开数据集、可复现的基线系统和通用的评测协议，地图成为可以单独存储、分析和再利用的对象，成体系的对照实验具备条件。"
        "因此我们把表征方式改为三维高斯泼溅，研究动态场景下的鲁棒跟踪、地图压缩与跨会话复用。"
        "题目中的“语义增强”随之去掉，原因是新路线不再以语义分割作为主要手段，语义信息只在部分配置中作为可选项。\n")

    # ---------- ④ ----------
    add("## ④ 学位论文进展情况、所取得的阶段性成果\n")
    add("学位论文按三项研究内容组织，各对应一篇小论文，它们在系统中的位置见图 A1，成果状态见表 A1。\n")
    add("*附页 A（随表提交）*\n")
    fig("ov_framework",
        "图 A1  三项研究内容在系统中的位置。上排为一次运行的数据流，下排为三项研究内容各自作用的环节。",
        "本稿自绘")
    a1 = md_table(
        ["研究内容", "对应小论文", "成果状态", "学位论文对应章"],
        [("ROW", ["研究内容一  动态场景鲁棒跟踪", "MMM 2027", "已录用，camera-ready 终稿已交付", "第 3 章，已成文"]),
         ("ROW", ["研究内容二  高斯地图压缩与离线修复", "CVM 2027", "已投稿，暂无审稿消息", "第 4 章，已成文"]),
         ("ROW", ["研究内容三  跨会话地图接管的坐标一致性", "论文初稿完成", "未投稿", "第 5 章，重写中"])])
    tbl("表 A1  三项研究内容与成果状态（截至 2026 年 12 月 13 日）", a1,
        "master-thesis/README.md、monogs-ours/paper3/VENUE.md（2026-12-13）、monogs-ours/papers/paper3_rewrite/")

    add("### 1. 研究内容一：动态场景鲁棒跟踪\n")
    add(
        "动态场景里运动的人与物破坏了静态世界假设，常规做法靠语义分割找出动态像素再剔除，分割出错时误差直接进入位姿估计。"
        "我们换了一个入口，给每个像素算一个可靠性权重。观测光流与刚性场景应有的光流不一致的地方权重低，其余地方权重高。"
        "权重只在 0.10 到 1 之间下调，同时送进跟踪残差和候选基元的确认环节，见图 B1。"
        "完整配置把这一信号与语义掩码组合使用，两种配置都用一个冻结的光流网络。\n")
    add(
        "在 BONN 动态数据集的四个场景上，完整方法的 ATE 为 2.2 到 2.7 cm，person_tracking2 上为 10.4±0.8 cm，"
        "显存 4.0±1.0 GB，均为全轨迹 RMSE、3 种子，见表 B1。"
        "同一复现协议下未修改的基线在两条人群序列上为 86.5 与 147.5 cm，表中的对比方法全部由我们自行复现，"
        "十八条序列的完整读数见表 B2。"
        "组件是否必要用预注册的析因实验测定，共 120 次，结论是它随场景类型而变，没有任何一条序列上三个组件同时必要，见图 B2。"
        "图 B3 是 balloon 序列的地图对比，行人残影只留在未修改的基线里。"
        "论文已被 MMM 2027（International Conference on Multimedia Modeling）录用，camera-ready 终稿已交付，目前没有 DOI，尚未见刊。\n")
    add("*附页 B（随表提交）*\n")
    fig("c1_fig1_pipeline",
        "图 B1  RoGS-SLAM 的系统流程与各组件的挂载位置。可靠性信号在位姿求解处进入跟踪残差，在地图维护处参与基元的确认与删除；"
        "语义掩码只在组合配置中使用。",
        "master-thesis/01_small_papers/MMM2027/figures/fig1_pipeline.pdf（camera-ready 定稿）")
    fig("c1_fig2_factorial",
        "图 B2  预注册三因子析因实验的逐序列读数，ATE RMSE，单位 cm，8 种组件组合 × 5 条序列 × 3 种子，共 120 次。"
        "析因实验使用简化的归因配置，读数与表 B1 不属同一批次，不并排比较。",
        "master-thesis/03_main/figures/fig3_factorial.pdf")
    fig("c1_fig3_map",
        "图 B3  balloon 序列的地图渲染对比。未修改的基线把行人的残影留在地图里；同一设置下无掩码臂 ATE 为 12.1 cm，组合臂为 3.1 cm。",
        "master-thesis/03_main/figures/ch3_map_appearance.pdf")
    b1, n1 = build_table(
        CH3, "tab:study1-main",
        ["方法", "crowd", "crowd2", "mv_no_box", "person_tracking2", "平均", "显存 (GB)"],
        maps=[(r"^div\.$", "发散"), (r"^pt2$", "person_tracking2"),
              (r"^动态 3DGS$", "动态 3DGS，外部方法"), (r"^动态（非 3DGS）$", "动态（非 3DGS），外部方法"),
              (r"^静态$", "静态，外部方法")])
    tbl("表 B1  四个 BONN 动态场景上的轨迹精度对比。ATE RMSE，单位 cm，3 种子均值±标准差；"
        "每行均为我们在同一复现协议下的复现，含外部方法。数据出自第一项研究的实验批次。",
        b1, "master-thesis/03_main/chapters/ch3_study1.tex 表 tab:study1-main")
    b2, n2 = build_table(CH3, "tab:study1-allseq", ["序列", "场景类型", "组合臂（含掩码）", "无掩码臂"])
    tbl("表 B2  十八条序列上的轨迹精度。ATE RMSE，单位 cm，3 种子均值±标准差；全部读数为同机、同协议。数据出自第一项研究的实验批次。",
        b2, "master-thesis/03_main/chapters/ch3_study1.tex 表 tab:study1-allseq")

    add("### 2. 研究内容二：高斯地图压缩与离线修复\n")
    add(
        "动态场景 SLAM 的评价几乎只看轨迹误差，可系统存盘、交付和再次载入的是高斯地图。"
        "这类地图里存了什么，能压到多小，排除动态内容的代价有多大，被排除的内容能否事后补回，此前缺少系统的测量。"
        "我们把运行后存下的地图当作独立对象，分四步处理，见图 C1。"
        "先解剖存储内容，再用不含学习参数的编解码器压缩，然后量化“排除动态内容”这一策略在地图侧的代价，"
        "最后用离线修复算子把被擦除的动态内容按层序列放回地图。\n")
    add(
        "解剖的结果是每个基元 80 字节里有 24 字节是光栅化器从不读取的记账字段，占 30%。"
        "编解码器用逐地图一致的均匀量化加熵编码，在 42 张地图上压缩 6 倍时渲染 PSNR 损失约 0.01 dB，"
        "激进工作点为 15 倍，见表 C1 与图 C2。"
        "排除动态内容的代价在被擦除区域为 17.9 到 22.2 dB，离线修复恢复其中 5.5 到 9.0 dB，"
        "静态区变化在 ±0.25 dB 以内，耗时为产生该地图那次运行墙钟时间的 11% 到 30%，"
        "通过判据在 7 序列 × 3 种子共 21 格全部通过，见表 C2、表 C3 与图 C3。"
        "以上读数出自 7 条 BONN 序列的实验批次，与内容一的实验批次不同，两类数字不并排比较。"
        "论文已投 CVM 2027（International Conference on Computational Visual Media），2026 年 10 月投出，目前尚无审稿消息。\n")
    add("*附页 C（随表提交）*\n")
    fig("c2_fig1_pipeline",
        "图 C1  研究内容二的系统概览。上排为在线部分，产生地图；下排为离线部分，是本文的工作。"
        "图中的 6.0 倍为 42 张地图上的压缩率，+6.8 dB 为 crowd2、balloon2、person_tracking2 三条序列动态区增益的均值。",
        "monogs-ours/papers/paper2/figs/fig1_pipeline.pdf（CVM 投稿件图 1）")
    fig("c2_fig2_rd",
        "图 C2  七条 BONN 序列上的率失真曲线，三种子均值。横轴为码率，单位是字节每基元；(a) 全图 PSNR，(b) 静态区 PSNR。",
        "master-thesis/03_main/figures/ch4_rd_curves.pdf")
    fig("c2_fig3_repair",
        "图 C3  离线修复的渲染对比，crowd2 与 balloon2 的四个帧。左列为真值，中列为擦除后的地图，右列为离线修复后的地图；橙色框内为放大区域。",
        "monogs-ours/papers/paper2/figs/fig6_dynport_repair.pdf")
    c1, n3 = build_table(
        CH4, "tab:study2-rd",
        ["方法", "量化位宽", "压缩率", "字节/基元", "全图 PSNR (dB)", "Δ (dB)", "静态 PSNR (dB)", "留出序列 Δ (dB)"],
        maps=[(r"^source \(uncompressed, 20-field f32\)$", "原始文件，20 字段 float32"),
              (r"^blosc2 \(shuffle\+delta\) \(lossless\)$", "blosc2（shuffle+delta，无损）"),
              (r"^blosc2 TRUNC_PREC=(\d+) \(lossy\)$", r"blosc2 截断到 \1 位（有损）"),
              (r"\s*\(lossless\)$", "（无损）"), (r"\s*\(lossy\)$", "（有损）"),
              (r"^near-lossless$", "近无损工作点"), (r"^mid$", "中等工作点"), (r"^aggressive$", "激进工作点"),
              (r"^near-lossless \+ voxel merge$", "近无损工作点 + 体素合并"),
              (r"^mid \+ voxel merge$", "中等工作点 + 体素合并"),
              (r"^aggressive \+ voxel merge$", "激进工作点 + 体素合并")])
    tbl("表 C1  七条 BONN 序列上的压缩率与质量，42 张地图，三种子均值。量化位宽依次为位置/不透明度/缩放/旋转/球谐；"
        "留出序列为未参与调参的序列，Δ 为相对未压缩文件的 PSNR 变化。数据出自第二项研究的实验批次。",
        c1, "master-thesis/03_main/chapters/ch4_study2.tex 表 tab:study2-rd")
    c2, n4 = build_table(
        CH4, "tab:study2-dyncost",
        ["序列", "动态区增益 (dB)", "动态区深度比，越低越好", "全图增益 (dB)", "静态区变化 (dB)"],
        header_rows=2)
    tbl("表 C2  排除动态内容的代价，逐序列读数。动态区为真实损坏子集，每序列取两张图。数据出自第二项研究的实验批次。",
        c2, "master-thesis/03_main/chapters/ch4_study2.tex 表 tab:study2-dyncost")
    c3, n5 = build_table(
        CH4, "tab:study2-dynport",
        ["放置", "动态区增益 J1 (dB)", "深度比 J2", "静态区 J3 (dB)", "代价", "结果"],
        maps=[(r"^fail$", "未通过"), (r"^pass 21/21$", "通过 21/21")])
    tbl("表 C3  同一动态内容管理的在线与离线放置对照，对照基线为擦除。离线为 7 序列 × 3 种子的完整网格，在线只有两条序列；"
        "该对照是描述性的，不是单变量实验。数据出自第二项研究的实验批次。",
        c3, "master-thesis/03_main/chapters/ch4_study2.tex 表 tab:study2-dynport")

    add("### 3. 研究内容三：跨会话地图接管的坐标一致性\n")
    add(
        "一次会话建好的高斯地图，载入另一次会话继续建图时会出错，而且错得不报错。我们把失败拆成两类，见图 D1。"
        "一类是状态失效，载入的参数到了，维护它的优化器与生命周期账本没有跟着迁移。"
        "另一类是坐标失效，前一类修好之后它仍然在。"
        "状态一致性按前提处理，要求参数张量、账本张量与优化器统计量三者的长度在追加、收缩、载入三条路径上始终相等，"
        "载入的基元按新建基元初始化，优化器在载入后无条件重建。"
        "坐标才是这一项工作的核心。"
        "每个会话的世界坐标系锚定在该会话的首帧相机位姿上，而 RGB-D 载入器读取的是逐帧位姿文件，不是米制的传感器轨迹，"
        "所以同一房间的两次录制可以相差数十度的旋转和米级的平移，两者各自都是对的。"
        "修正取单个刚体变换，在载入时作用于每个基元的位置与朝向，不透明度、尺度与账本不动。"
        "变换由公开量算出，包括基准数据集随附的传感器到米制矩阵、传感器与渲染约定之间固定的轴映射矩阵，"
        "以及每个会话首帧的真值位姿，其中没有任何一部分是向系统估计出的轨迹拟合的，也没有针对测试序列做过优化。\n")
    add(
        "实验在 Bonn RGB-D Dynamic 同一房间的三对会话上做，先验轨迹重叠率为 83.6%、63.4% 和 28.6%，"
        "比较同会话从头建图、修正接管与未修正接管三个臂，ATE 取自由刚体对齐、不允许重缩放的平移 RMSE，见表 D1 与图 D2。"
        "不做修正时低重叠的一对上 ATE 为 3.28 cm，修正后为 1.81 与 1.82 cm，相差 1.47 cm，见表 D2；"
        "未修正的接管跑完全部 854 帧，没有任何报错。"
        "三个配对上未修正相对修正的 ATE 差为 1.18、1.35、1.46 cm，对应的所需旋转为 10.56°、38.19°、44.05°。"
        "这三点分属两个测试会话，种子数也不同，我们只陈述幅度，不把它读成随错位角单调变化的关系。"
        "修正之后，相对从头建图的残余在 crowd3 上为 0.13 到 0.15 cm，与种子间波动同量级，约为 1.1 到 1.3 倍。"
        "在 crowd 会话上残余为 −0.03 cm，逐种子符号不一致，该会话从头建图自身的种子极差有 0.91 cm，残余在那里检不出。"
        "在 crowd3 内把重叠率从 83.6% 降到 28.6%，修正接管的 ATE 只变化 0.0012 cm，对此我们只报告“未检出额外退化”。"
        "偏移的时间结构、先验实例的影响分别见表 D3 与表 D4。"
        "逐基元追踪谱系可以看到载入基元的去向，终地图里以原样存活的不到 0.5%，连同克隆与分裂后代则占 43.5% 到 46.5%，见图 D3 与表 D5。"
        "可复现性核验了两项。从头建图同配置同种子重跑后 ATE 差为 0.000000 cm，轨迹等四项文件逐位相同；"
        "谱系追踪开关的一对对照运行，逐帧误差与终图点云两个文件逐字节相同。"
        "论文稿已完成，尚未投稿。\n")
    add("*附页 D（随表提交）*\n")
    fig("c3_fig1_failure",
        "图 D1  跨会话接管的两类失效。(a) 状态失效，载入替换了参数与账本，却没有替换优化器状态；"
        "(b) 坐标失效，两个会话各自锚定在自己的首帧相机位姿上，相差一个刚体变换。",
        "monogs-ours/papers/paper3_rewrite/figs/fig1_failure_modes.pdf")
    fig("c3_fig2_necessity",
        "图 D2  三对会话上的三个臂。柱高为 ATE 的种子均值，单位 cm，误差线为种子极差的一半，只有一个种子的臂不画误差线。"
        "三对分属两个测试会话，所需旋转不是三点之间唯一变化的量。",
        "monogs-ours/papers/paper3_rewrite/figs/fig2_necessity.pdf")
    fig("c3_fig3_lineage",
        "图 D3  载入基元的去向。(a) 终地图的谱系构成，占比均以终地图为分母；(b) 载入后代与原生基元的不透明度中位数，"
        "灰色为载入后代，斜线为原生基元。",
        "monogs-ours/papers/paper3_rewrite/figs/fig4_lineage.pdf")
    d1, n6 = build_table(
        f"{P3T}/tab_rw_crossarm.tex", None,
        ["配对，括号内为所需旋转", "臂", "种子数", "逐种子 ATE (cm)", "均值 (cm)", "极差 (cm)",
         "关键帧 ATE (cm)", "RPE (cm)", "基线 (cm)", "残余 (cm)"],
        maps=[(r"^BE$", "自建"), (r"^uncorr$", "未修正"), (r"^corr$", "修正"),
              (r"\s*\(([\d.]+) deg\)$", r"（\1°）")])
    tbl("表 D1  三对会话全部臂的轨迹精度。ATE 为自由刚体对齐、不允许重缩放后的平移 RMSE；基线为同一测试会话从头建图的种子均值；"
        "残余只对修正接管给出，为该臂均值减基线。",
        d1, "monogs-ours/papers/paper3_rewrite/sections/tables/tab_rw_crossarm.tex（脚本直出）")
    d2, n7 = build_table(
        f"{P3T}/tab_rw_c3_matrix.tex", None,
        ["臂", "ATE (cm)", "关键帧 ATE (cm)", "RPE (cm)"],
        maps=[(r"^BE s(\d) \(rerun\)$", r"自建，种子 \1，重跑"), (r"^BE s(\d)$", r"自建，种子 \1"),
              (r"^corr\. s(\d)$", r"修正接管，种子 \1"), (r"^uncorr\. s(\d)$", r"未修正接管，种子 \1")])
    tbl("表 D2  低重叠配对 crowd→crowd3 的逐种子读数，每一行都跑满 854 帧。“重跑”一行是同配置同种子在当前代码上的重跑，与上一行逐位相同。",
        d2, "monogs-ours/papers/paper3_rewrite/sections/tables/tab_rw_c3_matrix.tex（脚本直出）")
    d3, n8 = build_table(
        f"{P3T}/tab_rw_transient.tex", None,
        ["配对", "全程", "第 1–50 帧", "第 51–854 帧", "比值"],
        maps=[(r"^pair1 \(n=(\d)\)$", r"配对 1（n=\1）"), (r"^C3 \(n=(\d)\)$", r"配对 3（n=\1）")])
    tbl("表 D3  接管偏移的时间结构，修正接管相对从头建图的逐帧 APE 差，单位 cm。比值为前 50 帧与其余帧之比；"
        "帧之间不独立，不做显著性检验。",
        d3, "monogs-ours/papers/paper3_rewrite/sections/tables/tab_rw_transient.tex（脚本直出）")
    d4, n9 = build_table(
        f"{P3T}/tab_rw_prior_grid.tex", None,
        ["先验实例或参照", "种子 0", "种子 1", "种子 2", "均值", "极差"],
        maps=[(r"^prior1$", "先验实例 1"), (r"^prior2$", "先验实例 2"), (r"^BE$", "从头建图")])
    tbl("表 D4  两个先验实例与同会话从头建图的对照，ATE，单位 cm。两个先验由同一建图配置、不同的建图种子得到；"
        "两行均值的差小于各自的种子极差，本稿不对两个先验排序。",
        d4, "monogs-ours/papers/paper3_rewrite/sections/tables/tab_rw_prior_grid.tex（脚本直出）")
    d5, n10 = build_table(
        f"{P3T}/tab_rw_lineage.tex", None,
        ["指标", "配对 1", "配对 3，种子 0", "配对 3，种子 1"],
        maps=[(r"^Root/final \(%\)$", "以原样存活的载入基元占比 (%)"),
              (r"^Lineage/final \(%\)$", "载入谱系占比，根与后代合计 (%)")],
        canonical=[(r"\bB5\b", "配对1"), (r"\bC3\b", "配对3")])
    tbl("表 D5  终地图的谱系构成。配对 1 为高重叠配对的一次运行，所需旋转 10.6°；配对 3 为低重叠配对的两次运行，44.1°。"
        "配对 1、2、3 依次为 crowd2→crowd3、crowd2→crowd、crowd→crowd3。所有占比以终地图为分母。",
        d5, "monogs-ours/papers/paper3_rewrite/sections/tables/tab_rw_lineage.tex（脚本直出）")

    add("### 4. 学位论文撰写进度\n")
    add(
        "六章全部成文，2026 年 12 月 5 日定稿的全文共 100 页，正文约 5.0 万字、18 幅图，各章情况见表 A2。"
        "第 5 章的现有稿子还是按研究内容三早期的思路写的，目前正在按现行方案重写，第 1 章与第 6 章的相关表述同步修改。"
        "全文题目同时改为中期检查拟定的题目。\n")
    fg, tb = v008_counts()
    assert sum(V008_WORDS.values()) == 49966 and sum(fg.values()) == 18, (V008_WORDS, fg)
    meta = [("ch1", "第 1 章  绪论", "成文"), ("ch2", "第 2 章  相关工作与理论基础", "成文"),
            ("ch3", "第 3 章  研究内容一  动态场景鲁棒跟踪", "成文"),
            ("ch4", "第 4 章  研究内容二  高斯地图压缩与离线修复", "成文"),
            ("ch5", "第 5 章  研究内容三", "按现行方案重写中"),
            ("ch6", "第 6 章  结论与展望", "成文")]
    rows = [("ROW", [n, f"{V008_WORDS[k]:,}", str(fg[k]), str(tb[k]), st]) for k, n, st in meta]
    rows.append(("ROW", ["合计", f"{sum(V008_WORDS.values()):,}", str(sum(fg.values())), str(sum(tb.values())), "100 页"]))
    tbl("表 A2  学位论文各章情况（2026 年 12 月 5 日定稿的全文；字数为正文汉字数）",
        md_table(["章", "正文汉字", "图", "表", "状态"], rows),
        "master-thesis/05_submission/builds/INDEX.md、03_main/tools/check_style.py")

    # ---------- ⑤ ----------
    add("## ⑤ 存在的主要问题及与开题报告内容不相符的部分\n")
    add("### （一）与开题报告不相符的部分\n")
    add("1. 表征方式变了。开题报告以点、线特征为表征，现行研究以三维高斯泼溅为表征，研究对象由稀疏几何特征转为可渲染的稠密地图。\n")
    add("2. 语义信息的位置变了。开题报告把语义增强作为主要手段；现行研究中语义信息只在跟踪环节作为一个可选配置，与可靠性信号组合使用。\n")
    add("3. 研究内容收敛为三个方向，即动态场景鲁棒跟踪、高斯地图压缩与离线修复、跨会话地图接管的坐标一致性，各对应一篇小论文。\n")
    add("### （二）研究内容本身存在的问题\n")
    add("**研究内容一**\n")
    add("1. person_tracking2 上的 ATE 为 10.4±0.8 cm，是四个场景中最高的。同一复现协议下，三个使用外部单目特征或不建稠密地图的系统在这条序列上为 3.1、6.6、8.8 cm，差距来自信息源。\n")
    add("2. 组件是否必要随场景类型变化，见图 B2。120 次析因实验中，三个组件没有在任何一条序列上同时必要；person_tracking 上同时加覆盖与可靠性两个组件后为 56.1 cm，高于全部关闭的 44.0 cm。目前给不出一组对所有场景都合适的组件配置。\n")
    add("3. 场景没有动态内容时，几何一致性信号会把正常观测错误降权。TUM 静坐序列 f3_st_hf 上，未修改基线为 2.8 cm，动态防御开满的配置升到 29.4 cm，方法的使用前提是先知道场景有多动态。\n")
    add("4. 无掩码配置在部分序列上跨种子不稳定，balloon 上三个种子的标准差为 28.3 cm，这类读数只能看方向。\n")
    add("**研究内容二**\n")
    add("1. 修复只收回一部分。排除动态内容的代价为 17.9 到 22.2 dB，离线修复恢复 5.5 到 9.0 dB，见表 C2。\n")
    add("2. 结论都是离线、事后成立的。测量基于冻结的地图与离线渲染器，不改善在线跟踪，也不减少在线建图的开销；同一机制放到在线上，逐帧建图开销增加 88.6% 到 95.1%，见表 C3。修复输出是按时间的层序列，不能直接替换合并后的地图文件。\n")
    add("3. 适用范围有边界。代价与修复的读数来自同一个系统产生的地图，第二个系统只参加了解剖对照；留出面板取自 BONN 与 TUM 两个基准，是序列外、不是基准外；全部证据限于 RGB-D。修复质量依赖跟踪环节的掩码，掩码出错会直接变成放错位置的几何。\n")
    add("**研究内容三**\n")
    add("1. 首帧真值位姿是硬性输入。修正要用到新会话首帧的真值位姿，只此一个，其后全部在线估计，所以该协议不是纯在线定位方法。首帧位姿受到扰动时接管如何变化，目前没有测量。\n")
    add("2. 覆盖范围有限。三对会话在同一个房间的同一数据集上；“未检出额外退化”只有 crowd3 上的两个工作点，重叠率为 83.6% 与 28.6%，28.6% 以下没有测点。\n")
    add("3. 样本量小。低重叠配对的未修正臂只有 1 个种子，必要性三点分属两个测试会话。修正后的残余只在一个会话上给出有界范围，为 0.13 到 0.15 cm；另一个会话从头建图自身的种子极差为 0.91 cm，残余在那里检不出，这部分方差来自序列、初始化还是硬件尚未区分。逐位复现的一项对照跨了两个代码版本，不是严格的单变量实验。\n")
    add("4. 变换只处理零阶球谐系数。当前各配置的基元外观是单一颜色，旋转朝向与旋转位置等价；高阶系数还需要旋转系数基，这部分没有实现，也没有评测。\n")
    add("### （三）方法层面的两个问题\n")
    add("1. 状态一致不等于几何一致。载入之后参数、账本、优化器统计量三者长度相等，只说明系统内部的记账没有分叉，地图仍可能整体放错位置。"
        "未修正的接管跑完 854 帧、没有任何报错，ATE 却比修正后高 1.47 cm。"
        "状态一致性只能作为实验前提，几何一致性要单独处理、单独度量，现有的一致性校验发现不了它。\n")
    add("2. 先验误差的传播机制尚未刻画。现有测量给出了残余的幅度、时间结构与更换先验实例后的差别，"
        "前 50 帧的超出量是其余帧的 1.99 与 4.05 倍，之后仍有一个小的正向偏移，两个先验实例的均值相差 0.02 cm。"
        "这些测量没有回答先验地图自身的重建误差经由哪条路径进入新会话、为什么在 crowd 会话上被种子间波动淹没。"
        "逐帧误差中 0.5 到 0.7 cm 的慢摆动，两臂各自都有且幅度更大，为 1.53 到 1.69 cm，来源也没有定位。\n")

    # ---------- ⑥ ----------
    add("## ⑥ 下一步研究内容及工作计划\n")
    add(
        "2027 年 1 月，完成研究内容三期刊论文的投稿。把摘要从 334 词压到 250 词以内，逐项核对正文数字与原始实验数据，"
        "按目标期刊 Machine Vision and Applications 的投稿要求整理源文件与图件，准备投稿信与声明材料。\n")
    add(
        "第 5 章的重写与补充实验安排在 2027 年 2 月至 3 月。"
        "第 5 章按现行方案整体替换，包括章标题、问题定义、方法、实验与小结，图表由论文稿的 4 图 5 表改写为中文；"
        "第 1 章的研究内容与贡献、第 2 章 2.4 节和第 6 章中涉及研究内容三的表述同步修改。"
        "补充三项实验。低重叠配对的未修正臂补到 3 个种子；给首帧位姿加入已知扰动，测量接管误差随扰动的变化；"
        "为 crowd 会话补跑从头建图的种子，查明其种子间方差的来源。\n")
    add(
        "2027 年 3 月做全文统稿与口径统一。封面与全文题目统一为中期检查拟定的题目，三项内容的数字各自注明出自哪一批实验，不把不同批次实验的数字并列，"
        "更新目录、图表编号与交叉引用，按学校模板完成排版。\n")
    add(
        "2027 年 4 月进入送审与答辩准备。完成查重、送审与答辩申请，整理三项内容的代码与复现说明，制作答辩报告。"
        "研究内容二若在此前收到审稿意见，按意见修改，并把改动同步到学位论文第 4 章。时间安排见表 E1 与图 E1。\n")
    add("*附页 E（随表提交）*\n")
    e1 = md_table(
        ["时间", "工作内容", "完成标志"],
        [("ROW", ["2026 年 12 月", "中期检查材料定稿与提交", "完成中期检查"]),
         ("ROW", ["2027 年 1 月", "研究内容三期刊论文：摘要压到 250 词以内，正文数字与原始实验数据逐项核对，整理投稿包", "论文投出"]),
         ("ROW", ["2027 年 2 月至 3 月", "第 5 章按现行方案重写；补充三项实验；第 1、2、6 章相关表述同步修改", "第 5 章定稿，补充实验数据齐备"]),
         ("ROW", ["2027 年 3 月", "全文统稿与口径统一：题目、实验批次标注、图表编号与交叉引用、排版", "全文定稿"]),
         ("ROW", ["2027 年 4 月", "查重、送审、答辩申请，整理代码与复现说明，制作答辩报告", "完成送审与答辩准备"])])
    tbl("表 E1  下一步工作计划", e1, "栏⑥")
    fig("plan_gantt", "图 E1  2026 年 12 月至 2027 年 5 月的工作安排，按月粒度。红色虚线为四个节点。", "本稿自绘，时间段取自栏⑥")

    # ---------- ⑦ ----------
    add("## ⑦ 按时完成的可能性\n")
    add("可以按时完成。\n")
    add(
        "风险主要来自三处。研究内容三的论文计划 2027 年 1 月投出，审稿周期不受我们控制，答辩前未必有结果；"
        "它影响的是成果形式，不影响学位论文，论文稿的实验已经做完，第 5 章的重写不依赖审稿进度。"
        "研究内容二的审稿结果未出，若需要修改，改动集中在地图一侧，不触动学位论文的主线，可以与第 5 章的重写并行。"
        "第 5 章是整体替换而不是修改。现有第 5 章约 1.1 万字、6 图 8 表全部不再使用，重写稿还要连同第 1、2、6 章中相关的表述一起改，"
        "这是工作量最大的一项，目前已经动笔，排在写作计划的最前面。\n")
    add(
        "可控的依据在于，研究内容三的英文稿已经写成，实验数据与结果表格齐备，第 5 章的工作是中文重写与补充实验；"
        "其余五章已成文；1 月至 3 月底有约三个月可用于写作与补充实验。\n")

    # ---------- 附：核对记录 ----------
    add("\n---\n\n# 附  数据来源与已确认事项（不随表提交）\n")
    add("## 一、图表数据来源\n")
    for label, src in SRC:
        add(f"- {label}：{src}")
    add("\n## 二、已确认的事项\n")
    add("- 中期题目：作者 2026 年 12 月 13 日确认，学校对题目字数没有要求。\n")
    add("- 开题题目：栏②填的是教务系统里备案的题目；中期可以换题，报告以现行研究内容为准。\n")
    add("- 论文二投的是 CVM 2027 会议，2026 年 10 月投出，目前没有审稿消息。\n")
    add("- 学位论文封面题目由另一会话同步改为中期题目。\n")
    md = "\n".join(parts)
    # 稿子自 v1 起直接手改，是唯一可编辑的文件；检测到手改就拒绝覆盖，除非显式 --force
    if os.path.exists(MD_PATH) and os.path.exists(SIDE_CAR):
        current = hashlib.md5(open(MD_PATH, "rb").read()).hexdigest()
        if current != open(SIDE_CAR).read().strip() and "--force" not in sys.argv:
            raise SystemExit(
                "稿子在上次生成之后被手改过，已拒绝覆盖。\n"
                "手改内容只在 midterm_check_report.md 里；确需重新生成时先提交当前稿子，再运行 build_md.py --force。")
    with open(MD_PATH, "w", encoding="utf-8") as f:
        f.write(md)
    with open(SIDE_CAR, "w", encoding="utf-8") as f:
        f.write(hashlib.md5(md.encode("utf-8")).hexdigest() + "\n")
    rows = {"B1": n1, "B2": n2, "C1": n3, "C2": n4, "C3": n5, "D1": n6, "D2": n7, "D3": n8, "D4": n9, "D5": n10}
    print("written", MD_PATH)
    print("tables (data rows):", rows, "| 数字对源：全部通过")
    print("v008 图/表:", sum(fg.values()), sum(tb.values()))


if __name__ == "__main__":
    main()
