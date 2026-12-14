#!/usr/bin/env python3
"""apply_v38.py — 中期报告 v3.8：图表随文 + 补读图/读表论述 + 事实修正 + 分段。

对 Word（排版真源）就地改 XML：
  1) 把 14 图 8 表从"每节末尾堆一堆"移回各自引用段之后；
  2) 每张图/表旁补一句正文论述（放在图块注之后或表后），不再只有题注；
  3) 修三处事实：图 5 改与重绘件一致（未修改基线/无掩码臂/组合臂）、
     "四个场景 2.2 到 2.7 cm" 排除 person_tracking2、内容二"分四步"与图 6 对齐；
  4) 拆 7 个过长段落，让图表紧跟引用它的句子。

用法：python3 tools/apply_v38.py [src.docx] [dst.docx]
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
XML_SPACE = '{http://www.w3.org/XML/1998/namespace}space'

HERE = Path(__file__).resolve().parent.parent
DOCX = HERE / "研究生学位论文中期检查报告_2026-12-15_已填写.docx"
BACKUP = Path("/tmp/midterm_v38_prev.docx")
WORK = HERE / "_docx_build_v38"


def s_text(el) -> str:
    return ''.join(t.text or '' for t in el.iter(W + 't')).strip()


def local(el) -> str:
    return etree.QName(el).localname


def make_para(template, text):
    """按模板段落的 pPr/rPr 建一个单 run 新段落。"""
    p = etree.Element(W + 'p')
    ppr = template.find(W + 'pPr')
    if ppr is not None:
        p.append(copy.deepcopy(ppr))
    r = etree.SubElement(p, W + 'r')
    rpr = None
    for rr in template.findall(W + 'r'):
        if rr.find(W + 'rPr') is not None:
            rpr = rr.find(W + 'rPr'); break
    if rpr is not None:
        r.append(copy.deepcopy(rpr))
    t = etree.SubElement(r, W + 't')
    t.set(XML_SPACE, 'preserve')
    t.text = text
    return p


def set_text(p, text):
    runs = p.findall(W + 'r')
    if not runs:
        newp = make_para(p, text)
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


FIG_CAP = re.compile(r'^图 (\d+)  ')
TBL_CAP = re.compile(r'^表 (\d+)  ')


def take_groups(tc):
    """把 图N / 表N 的块摘出来；返回 {key: [elements]} 和剩余元素（不含 tcPr）。"""
    C = [c for c in tc if local(c) in ('p', 'tbl')]
    groups, rest = {}, []
    i = 0
    while i < len(C):
        el = C[i]
        tag = local(el)
        t = s_text(el)
        if tag == 'tbl' and FIG_CAP.match(t):
            key = '图' + FIG_CAP.match(t).group(1)
            grp = [el]
            j = i + 1
            if j < len(C) and local(C[j]) == 'p' and s_text(C[j]).startswith('注：'):
                grp.append(C[j]); j += 1
            groups[key] = grp
            i = j
            continue
        if tag == 'p' and TBL_CAP.match(t):
            key = '表' + TBL_CAP.match(t).group(1)
            grp = [el]
            j = i + 1
            while j < len(C):
                e2 = C[j]; tg = local(e2); t2 = s_text(e2)
                if tg == 'tbl' or (tg == 'p' and (not t2 or t2.startswith('注：'))):
                    grp.append(e2); j += 1
                else:
                    break
            while grp and local(grp[-1]) == 'p' and not s_text(grp[-1]):
                grp.pop()
            groups[key] = grp
            i = j
            continue
        rest.append(el)
        i += 1
    return groups, rest


def find(el_list, prefix):
    for e in el_list:
        if s_text(e).startswith(prefix):
            return e
    return None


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
    tc = rows[3].findall(W + 'tc')[0]

    groups, rest = take_groups(tc)
    print("groups:", sorted(groups, key=lambda k: (k[0], int(k[1:]))))
    tmpl = find(rest, "动态场景里，人一走动")
    assert tmpl is not None

    def reading(text):
        return make_para(tmpl, text)

    # ---------- 替换与拆段（按原文前缀匹配，返回处理后的元素序列） ----------
    out = []

    def emit_block(key, read_text=None):
        out.extend(groups.pop(key))
        if read_text:
            out.append(reading(read_text))

    for el in rest:
        t = s_text(el)

        # ===== 开篇总体：图 1 / 表 1 =====
        if t.startswith("这条链在数据上也是接起来的"):
            out.append(el)
            emit_block('图1', "图 1 中三项内容首尾相接：研究内容一作用在跟踪入口，研究内容二作用在运行后地图，研究内容三作用在载入下一会话；前一项的输出就是后一项的输入。")
            emit_block('表1', "表 1 按三项内容列出对应小论文、当前状态与学位论文的章节归属：一项已录用、一项已投稿、一项完成初稿，分别对应第 3、4、5 章。")
            continue

        # ===== 内容一：入口段拆三段，图 2 / 图 3 / 表 2 / 图 4 / 图 5 =====
        if t.startswith("我们换了一个入口。"):
            p1 = ("我们换了一个入口。不判断一个像素属于哪一类，只判断它此刻值不值得信，把它写成连续量而不是开关。"
                  "冻结的光流网络给出观测光流，由当前深度与自运动重投影得到刚性场景应有的光流，两者之差衡量观测偏离刚体假设的程度。"
                  "这个差经稳健归一化后与深度线索融合，转成跟踪权重，同时送进跟踪残差和候选基元的确认环节，见图 2。")
            p2 = ("权重取 Cauchy 型降权，一个像素对位姿更新的贡献随残差增大而衰减。权重有 0.10 的下界，一个像素最多被衰减十倍，"
                  "观测永远不会被移除，这是它与掩码最尖锐的差别。阈值取自本帧自己的分布，崩溃点为 50%，不需要跨场景调参。"
                  "完整配置把这一信号与语义掩码组合使用，语义掩码是可选组件。")
            p3 = "把这一降权写成式子。以 d=1−s 记像素的动态分数，跟踪权重取 Cauchy 型，d 越大权重越小，但不截断，观测始终保留："
            out.append(set_text(el, p1))
            out.append(reading("图 2 把在线主干与下方的可靠性信号分开画：同一个信号挂在两处，因此既影响位姿又影响地图，而不只是过滤观测。"))
            out.extend(groups.pop('图2'))
            out.append(make_para(tmpl, p2))
            out.append(make_para(tmpl, p3))
            continue

        if t.startswith("式中，s 为由光流与深度两路线索融合"):
            out.append(el)
            emit_block('图3', "图 3 说明连续降权与掩码的差别不止是形状：掩码越过阈值后权重归零、观测被移除；本文的曲线在 d=τ 时仍有 0.5，到达地板 0.10 后不再下降，观测始终保留。")
            continue

        if t.startswith("人群场景的改善最大。"):
            new = ("人群场景的改善最大。在 BONN 动态数据集的四个场景上，除 person_tracking2 外，完整方法的 ATE 为 2.2 到 2.7 cm，"
                   "未修改的基线在两条人群序列上为 86.5 与 147.5 cm，差距接近两个数量级。person_tracking2 上完整方法为 10.4 cm，"
                   "是四个场景里最难的。读数均为全轨迹 RMSE、3 种子，对比方法全部由我们在同一复现协议下自行复现，见表 2。")
            out.append(set_text(el, new))
            emit_block('表2', "表 2 按表示族把外部方法与本文两臂放在一起：人群两列上完整方法领先未修改基线近两个数量级；person_tracking2 一列上外部方法更低（3.1 到 8.8 cm），这是完整方法的短板。")
            continue

        if t.startswith("增益从哪里来，我们做了两组实验。"):
            p1 = ("增益从哪里来，我们做了两组实验。一组是受控对照，对照臂用同一份冻结光流，关键帧规则、鲁棒核、生命周期和优化预算全部相同，"
                  "区别只在光流怎样进入残差。对照臂用朴素阈值把光流变成硬掩码，4 条序列上只有 2 条稳定改善，我们的加权 4 条全部改善。")
            p2 = ("另一组是预注册的析因实验，共 120 次，三个组件是关键帧覆盖、鲁棒重加权与可靠性信号。"
                  "结果是没有任何一条序列上三个组件同时必要，八种组合的逐序列读数见图 4。")
            p3 = "图 5 是 balloon 序列的地图渲染对比。"
            out.append(set_text(el, p1))
            out.append(make_para(tmpl, p2))
            out.append(reading("图 4 按序列并排八种组合：同一组件在五个序列上的作用方向并不一致，没有一组配置在每条序列上都最好。"))
            out.extend(groups.pop('图4'))
            out.append(make_para(tmpl, p3))
            out.append(reading("图 5 说明残影的去处：未修改基线把行人的观测一起烘进地图，同一帧的渲染留下鬼影；无掩码臂与组合臂都没有这个鬼影，可见这个问题由可靠性加权本身解决，不依赖语义掩码。"))
            out.extend(groups.pop('图5'))
            continue

        # ===== 内容二 =====
        if t.startswith("我们把地图当作独立的对象来读"):
            p1 = ("我们把地图当作独立的对象来读。在线与离线的分工见图 6：跟踪与在线生长产生地图，压缩与动态内容修复都在运行结束后对存盘地图做。")
            p2 = ("先看一个基元里存了什么，见图 7。每个基元的字节里有三成是光栅化器从不读取的记账字段，但这一项不是压缩收益的来源，"
                  "这些字段是常量，第一遍通用熵编码就把它们的冗余消掉了，对全部 20 个字段编码与只对渲染器读取的 14 个字段编码相比，码率只差 1.04 倍。")
            p3 = ("真正可利用的冗余在渲染器读取的字段里：旋转的四元数普遍偏离单位范数，而旋转用四个参数编码三个自由度，本就多一维；"
                  "多数基元接近各向同性，三个尺度分量几乎相等；少数极端基元把数值范围撑开，又是承重的，不能简单截掉。"
                  "无损通用压缩器在这类地图上最多只能到 1.62 倍，再往下必须靠有损量化，收益主要来自对渲染字段的量化方式。"
                  "逐地图一致的均匀量化加熵编码，压缩 6 倍时渲染 PSNR 只损失约 0.01 dB，激进工作点为 15 倍，见表 3 与图 8。")
            p4 = ("后训练的学习型压缩器与我们的近无损点相比，压缩率相差不到 10%，学习带来的额外收益有限，收益主要来自量化方式的选择。")
            p5 = "编解码器对每个属性组的量化按该图自身范围取均匀步长，再按该组的位宽取整："
            out.append(set_text(el, p1))
            out.append(reading("图 6 的要点在下方两个方框：压缩与修复都不改在线主干，只在存档地图上做，因此不占跟踪时间。"))
            out.extend(groups.pop('图6'))
            out.append(make_para(tmpl, p2))
            out.append(reading("图 7 的分界就是压缩该从哪里下手：56 字节的渲染字段才是要压的部分；记账字段虽然占三成，却是常量，压不出码率。"))
            out.extend(groups.pop('图7'))
            out.append(make_para(tmpl, p3))
            out.append(reading("表 3 里无损通用压缩器最多 1.62 倍；本文三个工作点不做重训练，近无损 5.96 倍只掉 0.01 dB，中等 8.77 倍，激进 15.11 倍。"))
            out.extend(groups.pop('表3'))
            out.append(reading("图 8 把七个序列的曲线摊开：(a) 全图 PSNR 越过约 6 字节/基元后基本平了，(b) 静态区 PSNR 在 10 到 12 字节处见顶后回落，激进压缩的代价主要集中在静态区。"))
            out.extend(groups.pop('图8'))
            out.append(make_para(tmpl, p4))
            out.append(make_para(tmpl, p5))
            continue

        if t.startswith("排除动态内容不是没有代价的。"):
            p1 = "排除动态内容不是没有代价的。在被擦除区域，这相当于 17.9 到 22.2 dB 的渲染质量，见表 4。"
            p2 = "把被擦除的内容放回去，同一机制可以放在线，也可以放离线，我们两种都测了，见表 5。"
            p3 = ("放在线时，掩码重算、动态层拟合和生命周期管理都挤在跟踪环路里，每帧必须在下一帧到来之前结束，逐帧建图开销增加接近一倍，"
                  "还损伤静态区，没有通过判据。放到离线后这些步骤成批执行，开销降到原运行时间的三成以内，动态区恢复 5.5 到 9.0 dB，"
                  "静态区变化在 ±0.25 dB 以内，21 格全部通过，见图 9。差距来自放置位置，不是实现效率；这一对照是描述性的，不是单变量实验。")
            out.append(set_text(el, p1))
            out.append(reading("表 4 逐序列列出：动态区增益 17.9 到 22.2 dB，动态区深度比 0.16 到 0.27（越低越好），五条序列的静态区变化全部为正。"))
            out.extend(groups.pop('表4'))
            out.append(make_para(tmpl, p2))
            out.append(reading("表 5 三行对照：在线同一机制代价 +88.6% 到 +95.1%、静态区掉 0.49 到 1.02 dB，未通过判据；离线开销只有原运行时间的 0.11 到 0.30 倍，21 格全部通过。"))
            out.extend(groups.pop('表5'))
            out.append(make_para(tmpl, p3))
            out.append(reading("图 9 同一帧里擦除与修复的差别集中在红框：擦除后框内是空的，离线修复把人和物放回；静态背景在各列基本一致。"))
            out.extend(groups.pop('图9'))
            continue

        # ===== 内容三 =====
        if t.startswith("我们把失败拆成两类"):
            p1 = ("我们把失败拆成两类，见图 10。一类是状态失效，载入的参数到了，维护它的优化器与生命周期账本没有跟着迁移。"
                  "另一类是坐标失效，前一类修好之后它仍然在，而且未处理时不报任何错误。")
            p2 = ("状态一致性按前提处理，要求参数张量、账本张量与优化器统计量三者的长度在追加、收缩、载入三条路径上始终相等。"
                  "坐标才是这一项工作的核心。每个会话的世界坐标系锚定在该会话的首帧相机位姿上，而 RGB-D 载入器读取的是逐帧位姿文件，"
                  "不是米制的传感器轨迹，所以同一房间的两次录制可以相差数十度的旋转和米级的平移，两者各自都是对的。"
                  "修正取单个刚体变换，在载入时作用于每个基元的位置与朝向。变换由公开量算出，包括基准数据集随附的传感器到米制矩阵、"
                  "固定的轴映射矩阵，以及每个会话首帧的真值位姿，不向系统估计出的轨迹拟合。首帧真值位姿是协议的输入条件，"
                  "这一点在结论里如实计入。记该刚体变换对基元位置与朝向的作用为：")
            out.append(set_text(el, p1))
            out.append(reading("图 10 把两类失效分开画：一类是同一坐标系内的记账不一致，另一类是两套坐标系本身不同；前者靠长度校验可以发现，后者不报任何错。"))
            out.extend(groups.pop('图10'))
            out.append(make_para(tmpl, p2))
            continue

        if t.startswith("实验在 Bonn RGB-D Dynamic 同一房间"):
            out.append(el)
            out.append(reading("表 6 中修正接管三对的 ATE 为 1.815、2.598、1.816 cm，与同会话从头建图的差值在 −0.026 到 +0.153 cm 之间；未修正列为 2.996、3.946、3.281 cm。"))
            out.extend(groups.pop('表6'))
            out.append(reading("图 11 把三对会话的三个臂并排：修正接管在三对上都贴近从头建图，未修正一臂明显更高。"))
            out.extend(groups.pop('图11'))
            continue

        if t.startswith("修正之后，相对从头建图的残余"):
            p1 = ("修正之后，相对从头建图的残余在 crowd3 上为 0.13 到 0.15 cm，与种子间波动同量级，约为 1.1 到 1.3 倍。"
                  "在 crowd 会话上，该会话从头建图自身的种子极差有 0.91 cm，残余在那里检不出。在 crowd3 内把重叠率从 83.6% 降到 28.6%，"
                  "修正接管的 ATE 只变化 0.0012 cm，对此我们只报告“未检出额外退化”。")
            p2 = ("偏移在时间上的结构见表 7，逐帧差值见图 12。前 50 帧的超出量是其余帧的 1.99 倍与 4.05 倍，其余帧仍为正，"
                  "按均值口径贡献了全程均值的 94.5% 与 84.8%，按求和口径是 89.0% 与 79.9%，两个口径不能混用。")
            p3 = ("逐帧误差还带着一个慢摆动，去趋势后 10 到 90 分位的幅度为 0.51 与 0.70 cm，是均值的 3.5 与 5.4 倍；"
                  "两臂各自的摆动更大，为 1.53 到 1.69 cm，同种子配对的相关系数为 0.79 到 0.89。"
                  "所以臂间的小差值不代表两臂逐帧一致，摆动的来源也没有定位。")
            p4 = "先验实例的影响见表 8。"
            p5 = ("逐基元追踪谱系显示，终地图里以原样存活的载入基元不到 0.5%，连同后代却占 43.5% 到 46.5%，见图 13。"
                  "载入的地图是材料，不是成品。")
            p6 = "可复现性核验了两项，从头建图同配置同种子重跑后四项文件逐位相同，谱系追踪开关的一对对照运行有两个文件逐字节相同。"
            out.append(set_text(el, p1))
            out.append(make_para(tmpl, p2))
            out.append(reading("表 7 两行是配对 1 与配对 3：前 50 帧均值 +0.2691 与 +0.4479 cm，其余帧 +0.1355 与 +0.1106 cm，比值 1.99 与 4.05 倍。"))
            out.extend(groups.pop('表7'))
            out.append(reading("图 12(a) 全程 50 帧滑动平均，两条曲线都围绕正偏移波动；(b) 前 50 帧原始值显示开头几帧冲高后回落。"))
            out.extend(groups.pop('图12'))
            out.append(make_para(tmpl, p3))
            out.append(make_para(tmpl, p4))
            out.append(reading("表 8 的两行先验实例均值 1.8147 与 1.7948 cm，同会话从头建图 1.6628 cm；两行均值之差 0.02 cm 小于各自种子极差。"))
            out.extend(groups.pop('表8'))
            out.append(make_para(tmpl, p5))
            out.append(reading("图 13 说明载入地图的最终去向：原样存活的不到 0.5%，大部分以克隆和分裂的后代留在图里；后代与原生基元的不透明度接近，承担同样的渲染功能。"))
            out.extend(groups.pop('图13'))
            out.append(make_para(tmpl, p6))
            continue

        out.append(el)

    if groups:
        print("WARNING leftover groups:", list(groups))
        for k, v in groups.items():
            out.extend(v)

    # 重排 tc：tcPr 保留，其余按 out 重挂
    tcPr = tc.find(W + 'tcPr')
    for ch in list(tc):
        if ch is not tcPr:
            tc.remove(ch)
    for el in out:
        tc.append(el)

    # 图块单格表改为普通段落（与外层单元格跨页时 LibreOffice 会错位）
    def _txt(e):
        return ''.join(t.text or '' for t in e.iter(W + 't')).strip()
    for tbl in list(tc.findall(W + 'tbl')):
        if not _txt(tbl).startswith('图'):
            continue
        rows_ = tbl.findall(W + 'tr')
        if len(rows_) != 1:
            continue
        tcs = rows_[0].findall(W + 'tc')
        if len(tcs) != 1:
            continue
        ps = tcs[0].findall(W + 'p')
        if not ps:
            continue
        idx = list(tc).index(tbl)
        tc.remove(tbl)
        for k, pp in enumerate(ps):
            tc.insert(idx + k, pp)

    # 更新图 5 注（新五联图）
    for p in tc.findall(W + 'p'):
        if s_text(p).startswith("注：左列为真值，后两列为两臂存盘地图"):
            set_text(p, "注：前两幅为观测场景，第 80 帧有人、第 400 帧人已离开；后三幅为未修改基线、无掩码臂与组合臂的存盘地图在第 400 帧的离线渲染。行人残影只留在未修改基线里；两臂外观接近，差别在跟踪稳定性（ATE 12.1 与 3.1 cm）。")
            break

    # ===== 栏⑥ 图 14 后补一句读图 =====
    row5 = rows[5].findall(W + 'tc')[0]
    for p in list(row5.findall(W + 'p')):
        if s_text(p).startswith("注：按月粒度；红色虚线为四个节点。"):
            row5.insert(list(row5).index(p) + 1, reading("图 14 把上述节点按月排开：1 月投出研究内容三论文，2 至 3 月写第 5 章并补实验，3 月全文统稿，4 月送审与答辩准备。"))
            break

    # 图 5 重绘件：替换包内 media 与 extent（高度随图变）
    newpng = HERE / "figs_embed/c1_fig3_map.png"
    if newpng.exists():
        shutil.copy2(newpng, WORK / "word/media/c1_fig3_map.png")
        from PIL import Image as _Im
        wpx, hpx = _Im.open(newpng).size
        cx = 5397783
        cy = int(round(hpx / wpx * cx))
        for inl in root.iter():
            if etree.QName(inl).localname != "inline":
                continue
            blip = inl.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}blip")
            if blip is None:
                continue
            rid = blip.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed")
            if rid != "rId104":
                continue
            ext = inl.find("{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent")
            if ext is not None:
                ext.set("cx", str(cx)); ext.set("cy", str(cy))
            for aext in inl.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}ext"):
                aext.set("cx", str(cx)); aext.set("cy", str(cy))
            print("fig5 media+extent ->", cx, cy)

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
