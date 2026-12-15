#!/usr/bin/env python3
"""apply_v312.py — 中期报告 v3.12：按同学通过稿的骨架重排栏④（三级小标题），
压缩栏⑤⑥⑦，图表改为“如图/见表”自然引出并删除模板化的“注：”段。

对 Word（排版真源）就地改 XML：
  - 栏④（外层表第 4 行单元格）重建：保留官方栏目名、13 张图（drawing 段）、
    8 张表（w:tbl）、3 个 OMML 公式原样不动；正文全部改写为同学报告那种
    “一、方法名（论文状态）/ 1.1 小标题 / 1.2 … / 实验结果分析”的骨架；
    图题/表题把原“注：”内容并进题注括号，删除单独的“注：”段；
  - 栏⑤ 两段压短（并补 f3_st_hf 反例数字）；
  - 栏⑥ 四段改为日期行，图 14 题注并入注、删除读图句；
  - 栏⑦ 两段压短。

用法：python3 tools/apply_v312.py [src.docx] [dst.docx]
"""
from __future__ import annotations

import copy
import re
import shutil
import sys
import zipfile
from pathlib import Path

from lxml import etree

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
XML_SPACE = '{http://www.w3.org/XML/1998/namespace}space'

HERE = Path(__file__).resolve().parent.parent
DOCX = HERE / "研究生学位论文中期检查报告_2026-12-15_已填写.docx"
BACKUP = Path("/tmp/midterm_v312_prev.docx")
WORK = HERE / "_docx_build_v312"


def T(el) -> str:
    return ''.join(t.text or '' for t in el.iter(W + 't')).strip()


def local(el) -> str:
    return etree.QName(el).localname


def add_fonts(rpr, sz: int, bold: bool = False) -> None:
    if bold:
        etree.SubElement(rpr, W + 'b')
        etree.SubElement(rpr, W + 'bCs')
    rf = etree.SubElement(rpr, W + 'rFonts')
    rf.set(W + 'hint', 'default')
    rf.set(W + 'ascii', 'Times New Roman')
    rf.set(W + 'hAnsi', 'Times New Roman')
    rf.set(W + 'eastAsia', '宋体')
    rf.set(W + 'cs', 'Times New Roman')
    s = etree.SubElement(rpr, W + 'sz')
    s.set(W + 'val', str(sz))
    sc = etree.SubElement(rpr, W + 'szCs')
    sc.set(W + 'val', str(sz))


def make_body(text: str):
    p = etree.Element(W + 'p')
    ppr = etree.SubElement(p, W + 'pPr')
    ind = etree.SubElement(ppr, W + 'ind')
    ind.set(W + 'firstLineChars', '200')
    ind.set(W + 'firstLine', '420')
    rpr0 = etree.SubElement(ppr, W + 'rPr')
    add_fonts(rpr0, 21)
    r = etree.SubElement(p, W + 'r')
    rpr = etree.SubElement(r, W + 'rPr')
    add_fonts(rpr, 21)
    t = etree.SubElement(r, W + 't')
    t.set(XML_SPACE, 'preserve')
    t.text = text
    return p


def make_heading(text: str, level: int):
    """level 1: 一、…… 小四加粗；level 2: 1.1 …… 小四不加粗（同学稿样式）。"""
    p = etree.Element(W + 'p')
    ppr = etree.SubElement(p, W + 'pPr')
    etree.SubElement(ppr, W + 'keepNext')
    sp = etree.SubElement(ppr, W + 'spacing')
    sp.set(W + 'before', '220' if level == 1 else '150')
    sp.set(W + 'after', '70' if level == 1 else '40')
    rpr0 = etree.SubElement(ppr, W + 'rPr')
    add_fonts(rpr0, 24)
    r = etree.SubElement(p, W + 'r')
    rpr = etree.SubElement(r, W + 'rPr')
    add_fonts(rpr, 24, bold=(level == 1))
    t = etree.SubElement(r, W + 't')
    t.set(XML_SPACE, 'preserve')
    t.text = text
    return p


def set_keep_lines(p) -> None:
    """题注段禁止跨页拆行（keepLines 须排在 keepNext 之后）。"""
    ppr = p.find(W + 'pPr')
    if ppr is None:
        return
    if ppr.find(W + 'keepLines') is not None:
        return
    kl = etree.Element(W + 'keepLines')
    kn = ppr.find(W + 'keepNext')
    if kn is not None:
        ppr.insert(list(ppr).index(kn) + 1, kl)
    else:
        ppr.insert(0, kl)


def set_text(p, text: str):
    """替换段落的可见文字：保留第一个 run 的 rPr（与 apply_v38 同）。"""
    runs = p.findall(W + 'r')
    if not runs:
        newp = make_body(text)
        p.getparent().replace(p, newp)
        return newp
    first = runs[0]
    for r in runs[1:]:
        p.remove(r)
    for t in list(first.findall(W + 't')):
        first.remove(t)
    t = etree.SubElement(first, W + 't')
    t.set(XML_SPACE, 'preserve')
    t.text = text
    return p


# ------------------------------------------------------------------ 内容
OPENING = [
    "动态场景里，人一走动，静态世界的假设就不再成立。学位论文的三项工作对应同一张高斯地图的三个时刻：地图尚未成形时，哪些观测能进入跟踪；地图成形之后，它由什么构成、能否压缩与修复；地图被下一次会话载入时，能否被正确接受。三项内容分别对应学位论文第 3、4、5 章：研究内容一已录用（MMM 2027），研究内容二已投稿（CVM 2027），研究内容三完成初稿。第二项研究用的地图由第一项系统在 BONN 序列上产出，第三项载入的先验地图同样出自这套系统。三项工作在系统中的位置如图 1 所示，各自的成果状态见表 1。",
]

AFTER_T1 = None

CONTENT = [
    ("H1", "一、基于可靠性引导加权的动态场景鲁棒跟踪（MMM 2027，已录用）"),
    ("H2", "1.1 问题与思路"),
    ("P", "动态场景中已有方法多走先检测、再剔除的路线：用语义分割划出动态区域后整体丢掉，动态判断变成逐帧分类，一旦出错就不可恢复。这里要回答的是，不依赖语义类别，一个观测值不值得信能否由一致性本身给出。我们只判断一个像素此刻值不值得信，并把它写成连续量：冻结的光流网络给出观测光流，当前深度与自运动重投影给出刚性场景应有的光流，两者之差衡量观测偏离刚体假设的程度；差值经稳健归一化后与深度线索融合，得到静态置信度 s，令动态分数 d=1−s。可靠性信号同时送入跟踪残差与候选基元确认两个环节，既影响位姿也影响地图，如图 2 所示。"),
    ("FIG", 2, "图 2  RoGS-SLAM 的系统流程与各组件挂载位置"),
    ("H2", "1.2 可靠性信号与连续降权"),
    ("P", "跟踪权重取 Cauchy 型，以 d=1−s 记像素的动态分数，d 越大权重越小，但不截断，观测始终保留："),
    ("EQ", 1),
    ("P", "式中 s 为由光流与深度两路线索融合得到的静态置信度，τ 为膝点，取自本帧 d 分布的中位数与绝对中位差。权重有 0.10 的下界，一个像素最多被衰减十倍，观测永远不会被移除；d=τ 时权重仍为 0.5，随后平滑下降到 0.10。阈值取自本帧自己的分布，崩溃点为 50%，不需要跨场景调参。完整配置把这一信号与语义掩码组合使用，语义掩码是可选组件。权重随动态分数的变化如图 3 所示。"),
    ("FIG", 3, "图 3  跟踪权重随动态分数的变化"),
    ("H2", "1.3 实验结果分析"),
    ("P", "表 2 给出 BONN 动态数据集四个场景上的 ATE（cm，3 种子均值±标准差；对比方法全部由我们在同一复现协议下自行复现）。在 crowd 与 crowd2 上，完整方法为 2.3 与 2.2 cm，未修改的 MonoGS 为 86.5 与 147.5 cm，差距接近两个数量级；mv_no_box 上为 2.7 cm；person_tracking2 是最弱的一格，10.4 cm，外部方法更低（3.1 到 8.8 cm）。无掩码臂在两条人群序列上为 34.9 与 45.9 cm，语义掩码的增益集中在人群场景。"),
    ("TBL", 2, "表 2  四个 BONN 动态场景上的轨迹精度（ATE RMSE，cm，3 种子均值±标准差；组合臂含语义掩码，无掩码臂不含）"),
    ("P", "增益从哪里来，做了两组实验。一组是受控对照：对照臂使用同一份冻结光流，关键帧规则、鲁棒核、生命周期和优化预算全部相同，区别只在光流怎样进入残差；对照臂用朴素阈值把光流变成硬掩码，4 条序列上只有 2 条稳定改善，连续加权 4 条全部改善。另一组是预注册的析因实验，共 120 次，三个组件为关键帧覆盖、鲁棒重加权与可靠性信号；没有任何一条序列上三个组件同时必要，八种组合的逐序列读数如图 4 所示，同一组件在五个序列上的作用方向并不一致，没有一组配置在每条序列上都最好。"),
    ("FIG", 4, "图 4  三因子析因实验的逐序列 ATE（cm，3 种子；析因用简化归因配置，读数与表 2 不同批）"),
    ("P", "图 5 是 balloon 序列的地图渲染对比。未修改基线把行人的观测一起烘进地图，第 400 帧的渲染留下鬼影；无掩码臂与组合臂都没有鬼影，残影问题由可靠性加权本身解决，不依赖语义掩码。两臂外观接近，差别在跟踪稳定性（ATE 12.1 与 3.1 cm）。"),
    ("FIG", 5, "图 5  balloon 序列的地图渲染对比（后三幅为第 400 帧离线渲染：未修改基线、无掩码臂、组合臂）"),
    ("P", "另有四项检验支撑上述结果。稳健核换成另外两种常用形式，6 条序列 × 2 种核 × 3 种子共 36 次，没有一种在这批序列上更好，两种都会让 person_tracking2 变差 1.8 与 2.5 cm，增益不靠核函数的形状。掩码与覆盖的 2×2 对照在 balloon 上沿掩码轴 ATE 变化约四倍，沿覆盖轴只有 3.06 与 3.03 cm 之差，覆盖不是主要因素。单变量阶梯在两条序列上共 24 次：mv_no_box 上只开覆盖即追平全开（2.71 对 2.63 cm）；crowd2 上任何单个组件或组合都远不及全开（覆盖 5.16、可靠性 6.00、两者并用 4.55、插入门控 5.66，全开 2.11 cm），人群场景的增益归于整个组合。18 条序列的评测与主表交叉核对，crowd2 为 2.19 cm、mv_no_box 为 2.66 cm，落在预留的三成批次漂移之内。"),
    ("P", "代价方面，完整配置在单张 RTX 3090 上为 0.75 FPS、显存 4.02 GB；这个帧率只算在线阶段，预计算的光流网络不在计时内，把它加回去每帧多 54 毫秒，端到端约 0.6 FPS。方法需要先知道场景有多动态，静态序列上的反例见栏⑤。"),

    ("H1", "二、动态场景高斯地图的离线压缩与修复（CVM 2027，已投稿）"),
    ("H2", "2.1 问题与思路"),
    ("P", "动态场景 SLAM 的评价几乎只看轨迹误差，而系统真正存盘、交付和再次载入的是高斯地图。已有的高斯地图压缩以训练好的静态或 4D 模型为输入，动态场景 SLAM 运行时写出的地图还没有被当作一类输入刻画过。这一部分回答四个问题：这类地图里存了什么，能压到多小，排除动态内容的代价有多大，被排除的内容能否事后补回。在线与离线的分工如图 6 所示：跟踪与在线生长产生地图，压缩与动态内容修复都在运行结束后对存盘地图做，不改在线主干，也不占跟踪时间。"),
    ("FIG", 6, "图 6  研究内容二的系统概览"),
    ("H2", "2.2 地图字节构成与压缩编解码器"),
    ("P", "先看一个基元里存了什么，见图 7。一个基元的 80 字节里，56 字节是光栅化器实际读取的渲染字段（图中蓝色），24 字节（三成）是从不读取的六个记账字段（图中灰色）。记账字段不是压缩收益的来源：它们是常量，第一遍通用熵编码就消掉了冗余，对全部 20 个字段编码与只对渲染器读取的 14 个字段编码，码率只差 1.04 倍。真正可利用的冗余在渲染字段里：旋转的四元数普遍偏离单位范数，而四个参数编码三个自由度本就多一维；多数基元接近各向同性，三个尺度分量几乎相等；少数极端基元把数值范围撑开，又是承重的，不能简单截掉。"),
    ("FIG", 7, "图 7  一个高斯基元的 80 字节构成"),
    ("P", "无损通用压缩器在这类地图上最多到 1.62 倍，再往下必须靠有损量化，收益主要来自对渲染字段的量化方式。编解码器按每个属性组在该图自身的范围取均匀步长，再按该组的位宽取整："),
    ("EQ", 2),
    ("P", "式中 a 为该组内一个属性值，b 为该组的位宽，ℓ、u 为该图自身该组属性的最小值与最大值，两端点写入文件头，不向评测面板拟合，解码端按逆映射恢复。三个工作点不做重训练：近无损 5.96 倍只掉 0.01 dB，中等 8.77 倍，激进 15.11 倍，结果见表 3 与图 8（三条线为三种子均值，实线基线臂、虚线最终臂）。表 3 同时列出无损与有损基线：lzma 最多 1.62 倍，SOG 6.53 倍、Niedermayr 6.15 倍。"),
    ("TBL", 3, "表 3  七条 BONN 序列上的压缩率与质量（42 张地图，3 种子均值；位宽依次为位置/不透明度/缩放/旋转/球谐；Δ 为相对未压缩文件的 PSNR 变化）"),
    ("P", "图 8 把七个序列的曲线摊开：(a) 全图 PSNR 越过约 6 字节/基元后基本平了，(b) 静态区 PSNR 在 10 到 12 字节处见顶后回落，激进压缩的代价主要集中在静态区。"),
    ("FIG", 8, "图 8  七条 BONN 序列上的率失真曲线"),
    ("P", "后训练的学习型压缩器与近无损点相比，压缩率相差不到 10%，学习带来的额外收益有限，收益主要来自量化方式的选择。编解码器刻意做得朴素：逐图范围的均匀量化加 zlib 熵编码，不带学习参数；带学习参数的编解码器报出十倍压缩率，读者分不清其中有多少来自地图本身的可压缩性、多少来自训练调优，朴素方案报出同样的数字，说明可压缩性内在于地图的统计结构。分区量化、按重要度分配比特、收缩取值范围、轨迹剪枝四类操作都试过，收益都在预注册门槛之下；体素合并有明显额外效果，但静态区质量拉低太多，同样过不了门槛，只作消融行，不进工作点。"),
    ("P", "压缩不在在线做，因为编解码器处理的是冻结的地图文件，在线运行时地图每帧都在变，压缩只能反复重做。实测单线程 CPU 上编码约 0.7 微秒每基元、解码 0.13 到 0.15 微秒每基元，几十万个基元的地图在几百毫秒内完成，放在运行结束后做，不占训练时间。"),
    ("H2", "2.3 离线修复与在线/离线放置"),
    ("P", "排除动态内容不是没有代价的。在被擦除区域，这相当于 17.9 到 22.2 dB 的渲染质量，逐序列结果见表 4：动态区深度比 0.16 到 0.27（越低越好），五条序列的静态区变化全部为正。"),
    ("TBL", 4, "表 4  排除动态内容的代价（dB；动态区为真实损坏子集）"),
    ("P", "把被擦除的内容放回去，同一机制可以放在线，也可以放离线，两种都测了，见表 5。放在线时，掩码重算、动态层拟合和生命周期管理都挤在跟踪环路里，每帧必须在下一帧到来之前结束，逐帧建图开销增加接近一倍（代价 +88.6% 到 +95.1%），还损伤静态区（掉 0.49 到 1.02 dB），没有通过判据。放到离线后这些步骤成批执行，开销降到原运行时间的 0.11 到 0.30 倍，动态区恢复 5.5 到 9.0 dB，静态区变化在 ±0.25 dB 以内，21 格全部通过，修复效果见图 9。差距来自放置位置，不是实现效率；该对照是描述性的，不是单变量实验。"),
    ("TBL", 5, "表 5  动态内容管理的在线与离线放置对照（对照基线为擦除）"),
    ("FIG", 9, "图 9  离线修复的渲染对比"),
    ("P", "图 9 中同一帧里擦除与修复的差别集中在红框：擦除后框内是空的，离线修复把人和物放回；静态背景在各列基本一致。"),
    ("P", "离线修复有两项保护是必需的，拿掉就失效：静态层冻结与生命周期管理。两者同时去掉，动态区增益反而高 0.8 到 2.0 dB，但静态区掉 11.7 到 16.7 dB，图层规模涨到十万到百万量级、约为操作者的 100 倍，原因是物体离开视野后没有任何环节去删它的基元。修复质量依赖跟踪环节的掩码，掩码出错会直接变成放错位置的几何。"),
    ("P", "修复的输出是一串按时间的层，可以单独压缩。去掉被抑制基元的排除，压缩率从 8.12 倍降到 6.20 倍，这一项决定压缩率。去掉旋转的三分量表示，压缩率只降约 0.5 倍，动态区增益反而高 0.29 dB，是拿精度换压缩率。去掉匀速预测，字节一点不省，压缩率还升到 8.33 倍，增益却低 0.06 dB，只起保精度的作用。换到另外四条序列上是 7.9 到 9.3 倍，修复增益保留 84% 到 96%。静态区另做对照，10 张图里 9 张提升 0.04 到 0.39 dB，剩下 1 张降 0.03 dB，没有一张超出 ±0.25 dB 的带。另有一项负对照：把修复后的内容故意横移 0.3 米，七条序列上动态区的深度误差比放对位置差 1.33 到 2.31 倍，说明修复的作用来自放对了位置，不是单纯多加了基元。"),
    ("H2", "2.4 结果与适用范围"),
    ("P", "结论的适用范围也做了检验。留出面板由未参与调参的 36 张地图组成，位宽事先定死，近无损点仍是 5.96 倍，逐图在 5.72 到 6.12 倍之间，全图 PSNR 与原文件持平，是序列外、不是基准外。按场景类别分开看，干净静态序列与动态序列的三个工作点几乎一样，压缩率不随动态程度变化；第二个系统的地图字节构成与尺度分布不同，字节层面的结论不迁移。本部分读数出自 7 条 BONN 序列，与内容一的实验批次不同，两类数字不并排比较。"),
    ("P", "这一部分有三条结论：地图的贵与差可以定位到具体成分，不必整体判断好坏；不含学习参数的离线编解码器能拿到大部分压缩收益，学习带来的额外收益不到一成；同一机制放到离线才负担得起。三条都是关于地图这一类对象的认识。"),

    ("H1", "三、跨会话地图接管的坐标修正与代价（初稿完成）"),
    ("H2", "3.1 问题与两类失效"),
    ("P", "一次会话建好的高斯地图，载入另一次会话继续建图时会出错，而且不报错。已有的跨会话工作多在对齐位姿或子图，逐基元的状态怎样跨越会话边界还没有被正面回答过。这里把失败拆成两类，如图 10 所示：一类是状态失效，载入的参数到了，维护它的优化器与生命周期账本没有跟着迁移；另一类是坐标失效，前一类修好之后它仍然在，而且未处理时不报任何错误。"),
    ("FIG", 10, "图 10  跨会话接管的两类失效"),
    ("P", "状态一致性按前提处理，要求参数张量、账本张量与优化器统计量三者的长度在追加、收缩、载入三条路径上始终相等。坐标才是这一项工作的核心：每个会话的世界坐标系锚定在该会话的首帧相机位姿上，而 RGB-D 载入器读取的是逐帧位姿文件，不是米制的传感器轨迹，所以同一房间的两次录制可以相差数十度的旋转和米级的平移，两者各自都是对的。"),
    ("H2", "3.2 坐标修正"),
    ("P", "修正取单个刚体变换，在载入时作用于每个基元的位置与朝向："),
    ("EQ", 3),
    ("P", "式中 x、q 分别为载入基元的位置与朝向四元数，R 为正旋转（det R=+1），t 为平移；协方差随朝向旋转，尺度张量不变，不透明度、缩放与生命周期账本原样保留。变换由公开量算出：基准数据集随附的传感器到米制矩阵、固定的轴映射矩阵，以及每个会话首帧的真值位姿，不向系统估计出的轨迹拟合；首帧真值位姿是协议的输入条件，其余各帧的位姿与地图在线估计。"),
    ("P", "变换必须由公开量算出，这一点不是实现上的偏好，而是由失效的性质决定的。未修正的接管跑完全程不报任何错，ATE 却高出 1.47 cm，说明系统内部的残差与一致性校验对这类错误不敏感：位姿、账本、优化器统计量三者都自洽，错的是它们共处的那套坐标，一套自洽的优化无法发现自己锚在错误的原点上。它与跨会话对齐不是一回事：已有的多会话工作对齐的是位姿或子图，目的是让两次建图在几何上拼得上；这里处理的是逐基元的状态能否跨越会话边界，变换只是让状态可迁移的前置条件，每次会话只要一个位姿，因此不称作标定，也不写成在线重定位。"),
    ("H2", "3.3 实验结果分析"),
    ("P", "实验在 Bonn RGB-D Dynamic 同一房间的三对会话上做，比较同会话从头建图、修正接管与未修正接管三个臂。表 6 给出三对会话的 ATE（括号内为种子极差）；修正接管三对的 ATE 为 1.815、2.598、1.816 cm，与同会话从头建图的差值在 −0.026 到 +0.153 cm 之间；未修正列为 2.996、3.946、3.281 cm，三个配对上未修正比修正高 1.18 到 1.46 cm。不做修正时，低重叠的一对上接管跑完全程而不报错，ATE 比修正后高 1.47 cm，失败是静默的，修正必须由外部施加。三个配对所需旋转各不相同（10.56°、38.19°、44.05°），又分属两个测试会话，种子数也不一样，因此只陈述幅度，不把它读成随错位角单调变化的关系。图 11 把三个臂并排：修正接管在三对上都贴近从头建图，未修正一臂明显更高。"),
    ("TBL", 6, "表 6  三对会话全部臂的轨迹精度（cm；括号内为种子极差；配对 1–3 依次为 crowd2→crowd3、crowd2→crowd、crowd→crowd3）"),
    ("FIG", 11, "图 11  三对会话上三个臂的 ATE（cm）"),
    ("P", "修正之后，相对从头建图的残余在 crowd3 上为 0.13 到 0.15 cm，与种子间波动同量级（约为 1.1 到 1.3 倍）；在 crowd 会话上，该会话从头建图自身的种子极差有 0.91 cm，残余在那里检不出。在 crowd3 内把重叠率从 83.6% 降到 28.6%，修正接管的 ATE 只变化 0.0012 cm，未检出额外退化。偏移在时间上的结构见表 7 与图 12：前 50 帧的超出量是其余帧的 1.99 倍与 4.05 倍，其余帧仍为正，按均值口径贡献了全程均值的 94.5% 与 84.8%（按求和口径是 89.0% 与 79.9%，两个口径不能混用）。"),
    ("TBL", 7, "表 7  接管偏移的时间结构（cm；比值为前 50 帧与其余帧之比）"),
    ("FIG", 12, "图 12  修正接管的逐帧偏移（cm）"),
    ("P", "图 12(a) 中两条曲线都围绕正偏移波动，(b) 的前 50 帧原始值显示开头几帧冲高后回落。逐帧误差还带着一个慢摆动，去趋势后 10 到 90 分位的幅度为 0.51 与 0.70 cm，是均值的 3.5 与 5.4 倍；两臂各自的摆动更大，为 1.53 到 1.69 cm，同种子配对的相关系数为 0.79 到 0.89，臂间的小差值不代表两臂逐帧一致，摆动的来源也没有定位。"),
    ("P", "先验实例的影响见表 8：两行先验实例均值 1.8147 与 1.7948 cm，同会话从头建图 1.6628 cm，两行均值之差 0.02 cm 小于各自种子极差。"),
    ("TBL", 8, "表 8  两个先验实例与同会话从头建图的对照（cm；两先验由同一建图配置、不同的建图种子得到）"),
    ("P", "逐基元追踪谱系显示，终地图里以原样存活的载入基元不到 0.5%，连同后代却占 43.5% 到 46.5%，如图 13 所示；后代与原生基元的不透明度接近，承担同样的渲染功能。载入的地图是材料，不是成品。可复现性核验了两项：从头建图同配置同种子重跑后四项文件逐位相同，谱系追踪开关的一对对照运行有两个文件逐字节相同。"),
    ("FIG", 13, "图 13  载入基元的去向"),
    ("P", "这一部分的结论有三条：接管有两类失效，修好状态不等于修好坐标；坐标修正是必要的，省掉它的代价量级为 1.18 到 1.46 cm；修正之后的残余在一个会话上有界，在另一个会话上被种子间波动淹没，偏移由哪条路径传播进来还没有定位。"),
]

ROW4_P1 = "本研究围绕动态场景下的三维高斯泼溅 SLAM，已完成鲁棒跟踪、地图压缩与离线修复、跨会话地图接管三个方向的主体实验。当前存在的主要问题有三方面：一是研究内容一在含外部单目特征输入的对比方法面前精度不占优（person_tracking2 上 10.4 cm，WildGS-SLAM 为 3.1 cm），组件必要性随场景类型变化，场景缺少动态内容时几何一致性信号存在误降权风险（f3_st_hf 上动态防御开满 29.4 cm，未修改基线 2.8 cm），方法的使用需要先判断场景的动态程度；二是研究内容二的压缩与修复结论均在离线事后成立，修复只收回部分动态区质量，且读数来自同一系统产生的地图，适用范围有待扩展；三是研究内容三的坐标修正依赖新会话首帧的真值位姿，实验覆盖限于同一数据集同一房间的三对会话，样本量较小，先验误差的传播机制尚未刻画。"

ROW4_P2 = "研究定位未变，仍为面向动态复杂环境的视觉 SLAM。与开题报告不相符的有两点：一是表征方式由点、线特征改为三维高斯泼溅，研究对象由稀疏几何特征转为可渲染的稠密地图；二是语义信息由主要手段改为跟踪环节的可选配置。研究内容相应收敛为动态场景鲁棒跟踪、高斯地图压缩与离线修复、跨会话地图接管的坐标一致性三个方向，各对应一篇小论文。"

ROW5_PARAS = [
    "2027 年 1 月：把研究内容三的论文投出。摘要已按 Machine Vision and Applications 的 250 词上限压到 248 词，核对正文数字与原始数据，整理源文件、图件与投稿材料。",
    "2027 年 2 月至 3 月：写作第 5 章，同步修改第 1、2、6 章的相关表述；补充三项实验：低重叠配对的未修正臂补到 3 个种子，给首帧位姿加入已知扰动测量接管误差的变化，为 crowd 会话补跑从头建图的种子查明其种子间方差的来源。",
    "2027 年 3 月：全文统稿，题目按中期检查拟定的题目统一，各数字注明所属实验批次，更新目录、图表编号与交叉引用，按学校模板排版。",
    "2027 年 4 月：查重、送审与答辩申请，整理代码与复现说明，制作答辩报告；研究内容二若收到审稿意见，同步修改第 4 章。时间安排见图 14。",
]
FIG14_CAPTION = "图 14  2026 年 12 月至 2027 年 4 月的工作安排"

ROW6_PARAS = [
    "可以按时完成。",
    "风险主要在审稿周期不受控制：研究内容三的论文计划 2027 年 1 月投出，答辩前未必有结果，但它影响的是成果形式，不影响学位论文，论文稿的实验已经做完，第 5 章的写作不依赖审稿进度；研究内容二的审稿结果未出，若需要修改，改动集中在地图一侧，可与第 5 章的写作并行。第 5 章是下一步工作量最大的一项，排在写作计划最前面。",
    "可控的依据在于，研究内容三的英文稿已经写成，实验数据与结果表格齐备，第 5 章要做的是写作与补三项实验；内容一、二对应的两章已定稿，2027 年 1 月至 3 月底约三个月可用。",
]


def main(src: Path, dst: Path) -> None:
    if not BACKUP.exists() and src == DOCX:
        shutil.copy2(src, BACKUP)
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir()
    with zipfile.ZipFile(src) as z:
        z.extractall(WORK)
    docp = WORK / "word/document.xml"
    tree = etree.parse(str(docp))
    root = tree.getroot()
    body = root.find(W + 'body')
    big = [t for t in body.findall(W + 'tbl') if len(t.findall(W + 'tr')) == 17][0]
    rows = big.findall(W + 'tr')

    # ============================================================ 栏④
    tc = rows[3].findall(W + 'tc')[0]
    tcPr = tc.find(W + 'tcPr')
    C = [c for c in tc if c is not tcPr]

    fig_blocks, tbl_blocks, eqs = {}, {}, {}
    i = 0
    while i < len(C):
        el = C[i]
        if local(el) == 'p':
            m = re.match(r'^图 (\d+)  ', T(el))
            if m:
                n = int(m.group(1))
                img = C[i - 1]
                assert local(img) == 'p' and img.find('.//' + W + 'drawing') is not None, (n, T(img))
                fig_blocks[n] = (img, el)
                i += 1
                continue
            m = re.match(r'^表 (\d+)  ', T(el))
            if m:
                n = int(m.group(1))
                j = i + 1
                while j < len(C) and local(C[j]) != 'tbl':
                    j += 1
                assert j < len(C), ('no table for', n)
                tbl_blocks[n] = (el, C[j])
                i = j + 1
                continue
            if el.find('.//' + M + 'oMath') is not None:
                last = T(el)[-3:]
                mm = re.search(r'（(\d)）', T(el))
                if mm:
                    eqs[int(mm.group(1))] = el
                i += 1
                continue
        i += 1

    assert sorted(fig_blocks) == list(range(1, 14)), sorted(fig_blocks)
    assert sorted(tbl_blocks) == list(range(1, 9)), sorted(tbl_blocks)
    assert sorted(eqs) == [1, 2, 3], sorted(eqs)

    label_p = C[0]
    assert T(label_p).startswith('学位论文进展情况')

    new_children = [label_p]
    for text in OPENING:
        new_children.append(make_body(text))
    img, cap = fig_blocks[1]
    set_text(cap, "图 1  三项研究内容在系统中的位置")
    set_keep_lines(cap)
    new_children += [img, cap]
    cap, tbl = tbl_blocks[1]
    set_text(cap, "表 1  三项研究内容与成果状态（截至 2026 年 12 月 13 日）")
    set_keep_lines(cap)
    new_children += [cap, tbl]

    for item in CONTENT:
        kind = item[0]
        if kind == 'P':
            new_children.append(make_body(item[1]))
        elif kind == 'H1':
            new_children.append(make_heading(item[1], 1))
        elif kind == 'H2':
            new_children.append(make_heading(item[1], 2))
        elif kind == 'FIG':
            n, caption = item[1], item[2]
            img, cap = fig_blocks[n]
            set_text(cap, caption)
            set_keep_lines(cap)
            new_children += [img, cap]
        elif kind == 'TBL':
            n, caption = item[1], item[2]
            cap, tbl = tbl_blocks[n]
            set_text(cap, caption)
            set_keep_lines(cap)
            new_children += [cap, tbl]
        elif kind == 'EQ':
            new_children.append(eqs[item[1]])
        else:
            raise ValueError(kind)

    # 数据表整体不跨页：除末行外，单元格段落加 keepNext；行加 cantSplit
    for tbl in new_children:
        if local(tbl) != 'tbl':
            continue
        trs = tbl.findall(W + 'tr')
        for ri, tr in enumerate(trs):
            trpr = tr.find(W + 'trPr')
            if trpr is None:
                trpr = etree.Element(W + 'trPr')
                tr.insert(0, trpr)
            if trpr.find(W + 'cantSplit') is None:
                trpr.insert(0, etree.Element(W + 'cantSplit'))
            if ri == len(trs) - 1:
                continue
            for par in tr.iter(W + 'p'):
                ppr = par.find(W + 'pPr')
                if ppr is None:
                    ppr = etree.Element(W + 'pPr')
                    par.insert(0, ppr)
                if ppr.find(W + 'keepNext') is None:
                    ppr.insert(0, etree.Element(W + 'keepNext'))

    # 末尾：小论文成果（保留原 [1] 段与标题段）
    cite_head = cite_body = None
    for el in C:
        t = T(el)
        if t.startswith('已取得的主要研究成果'):
            cite_head = el
        elif t.startswith('[1] Chen B'):
            cite_body = el
    assert cite_head is not None and cite_body is not None
    # 成果标题段与引文同页
    chp = cite_head.find(W + 'pPr')
    if chp is not None and chp.find(W + 'keepNext') is None:
        chp.insert(0, etree.Element(W + 'keepNext'))
    new_children += [cite_head, cite_body]

    for ch in list(tc):
        if ch is not tcPr:
            tc.remove(ch)
    for el in new_children:
        tc.append(el)

    # ============================================================ 栏⑤
    tc4 = rows[4].findall(W + 'tc')[0]
    tc4_p = tc4.findall(W + 'p')
    # [0] label, [1] 一、, [2] body1, [3] 二、, [4] body2
    set_text(tc4_p[2], ROW4_P1)
    set_text(tc4_p[4], ROW4_P2)

    # ============================================================ 栏⑥
    tc5 = rows[5].findall(W + 'tc')[0]
    kids5 = [c for c in tc5 if local(c) in ('p', 'tbl')]
    # label, 4 date paras, tbl, note p, reading p, empty p
    dates = [c for c in kids5 if local(c) == 'p' and re.match(r'^2027 年', T(c))]
    assert len(dates) == 4, [T(c)[:20] for c in dates]
    for p, txt in zip(dates, ROW5_PARAS):
        set_text(p, txt)
    # 图 14 表内题注
    fig14_tbl = [c for c in kids5 if local(c) == 'tbl'][0]
    changed = False
    for p in fig14_tbl.iter(W + 'p'):
        if T(p).startswith('图 14  '):
            set_text(p, FIG14_CAPTION)
            set_keep_lines(p)
            changed = True
    assert changed
    # 删掉注段与读图段（保留末尾空段）
    for c in list(tc5):
        t = T(c)
        if local(c) == 'p' and (t.startswith('注：按月粒度') or t.startswith('图 14 把上述节点')):
            tc5.remove(c)

    # ============================================================ 栏⑦
    tc6 = rows[6].findall(W + 'tc')[0]
    kids6 = [c for c in tc6 if local(c) == 'p']
    # [0] label, [1] 可以按时完成。, [2] risk, [3] basis, [4] empty
    assert len(kids6) >= 5, len(kids6)
    for p, txt in zip(kids6[1:4], ROW6_PARAS):
        set_text(p, txt)

    tree.write(str(docp), xml_declaration=True, encoding='UTF-8', standalone=True)

    tmp = dst.with_suffix('.tmp')
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(WORK.rglob('*')):
            if f.is_file():
                z.write(f, f.relative_to(WORK))
    tmp.replace(dst)
    print("written", dst)


if __name__ == "__main__":
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else DOCX
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else src
    main(src, dst)
