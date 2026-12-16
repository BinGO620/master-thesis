#!/usr/bin/env python3
"""apply_v315.py — 中期报告 v3.15：在三节中间补厚「方法」部分（基于作者上传的 陈彬-中期检查报告.docx）。

对 Word（排版真源）就地改 XML：
  - 第 1 节：1.2 改标题为「方法：可靠性信号与四个组件」；补方法总览、可靠性信号
    （光流不一致、稳健归一化、几何线索、融合 s）、关键帧覆盖、鲁棒重加权、
    密度生命周期、可选掩码、权重的两个消费位置；
  - 第 2 节：补压缩编解码器的三步做法（分组、旋转三分量、逐图范围量化、zlib、
    三个工作点）；补离线修复的做法（搬到离线、两阶段、静态层冻结、保护项）
    与探针测法；
  - 第 3 节：把「状态一致性按前提处理」扩成契约的三条路径与同构说明；
    补接管协议（载入基元按一等几何体接纳、单位变换是合法未配置）。

开头问题与结尾结果不动。用法：python3 tools/apply_v315.py [src.docx] [dst.docx]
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
DOCX = HERE / "陈彬-中期检查报告.docx"
BACKUP = Path("/tmp/midterm_v315_prev.docx")
WORK = HERE / "_docx_build_v315"


def T(el) -> str:
    return ''.join(t.text or '' for t in el.iter(W + 't')).strip()


def set_text(p, text: str):
    runs = p.findall(W + 'r')
    if not runs:
        raise RuntimeError('no w:r: ' + T(p)[:30])
    first = runs[0]
    for r in runs[1:]:
        p.remove(r)
    for t in list(first.findall(W + 't')):
        first.remove(t)
    t = etree.SubElement(first, W + 't')
    t.set(XML_SPACE, 'preserve')
    t.text = text


def clone_para(tmpl, text: str):
    """按模板段落的 pPr / 段落首个 run 的 rPr，造一个单 run 的新段落。"""
    p = etree.Element(W + 'p')
    ppr = tmpl.find(W + 'pPr')
    if ppr is not None:
        p.append(copy.deepcopy(ppr))
    r0 = tmpl.find(W + 'r')
    if r0 is None:
        raise RuntimeError('template has no run: ' + T(tmpl)[:30])
    rpr0 = r0.find(W + 'rPr')
    r = etree.SubElement(p, W + 'r')
    if rpr0 is not None:
        r.append(copy.deepcopy(rpr0))
    t = etree.SubElement(r, W + 't')
    t.set(XML_SPACE, 'preserve')
    t.text = text
    return p


def find_p(tc, prefix: str):
    hits = [p for p in tc.findall(W + 'p') if T(p).startswith(prefix)]
    if len(hits) != 1:
        raise RuntimeError(f'prefix {prefix!r}: {len(hits)} hits')
    return hits[0]


def insert_after(anchor, tmpl, texts):
    parent = anchor.getparent()
    idx = list(parent).index(anchor)
    for k, txt in enumerate(texts):
        parent.insert(idx + 1 + k, clone_para(tmpl, txt))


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
    tc = big.findall(W + 'tr')[3].findall(W + 'tc')[0]

    body_tmpl = find_p(tc, '式中 s 为由光流')

    # ============================================================ 第 1 节
    h12 = find_p(tc, '1.2 可靠性信号与连续降权')
    set_text(h12, '1.2 方法：四个组件与可靠性信号')
    insert_after(h12, body_tmpl, [
        "方法整体由四个组件构成，挂在流水线的不同位置：关键帧覆盖决定哪些帧进入优化，鲁棒重加权决定每个像素的残差在位姿求解里算多重，可靠性信号决定哪些像素被当作静态证据，密度生命周期决定新建的高斯能不能留下来。第五个是可选的语义人像掩码，它不与这四个并列，只在组合配置里作一条额外证据通道。基座是 MonoGS，不改变表示，也不改变光栅化器，改变的只是跟踪入口的加权与密度的生命周期。四个组件彼此互补而非替代，共享一个前提：动态内容在像素层面表现为与刚体假设不符。",
        "可靠性信号由两条线索合成。冻结的 RAFT 反向光流给出观测流，当前深度与自运动重投影给出刚性场景应有的刚体流，两者之差 a 在运动物体上变大，遮挡边界与光流误差也会抬高它，所以先做稳健归一化：取 a 的中位数与绝对中位差 MAD，σ = max(1.4826 × MAD(a), 2.0 像素)，2.0 像素的地板用来防止静态帧上 MAD 塌到零；提示量 e_flow = 1 − exp(−ã / σ)，其中 ã 是 a 超出中位数的部分。非有限或越界的光流像素直接排除，不记零分。深度残差经过同一个归一化器得到几何线索 g，并在渲染不透明度 v 上门控，使未建图区域不能投票。两条线索融合成静态置信度 s = (1 − e_flow)(1 − v·g)，再令 d = 1 − s，d 越大表示这个像素此刻越偏离刚体假设。权重图每帧在跟踪 10 次迭代之后计算一次然后冻结；没有冻结光流时权重恒为 1，估计器退化为未修改形态。",
    ])

    cap_fig3 = find_p(tc, '图 3  跟踪权重随动态分数的变化')
    insert_after(cap_fig3, body_tmpl, [
        "关键帧覆盖在原生判据上补一条地板规则。MonoGS 按共视关系自适应地选关键帧，关键帧密度随场景在每帧 0.045 到 0.075 个之间浮动；本方法在共视判据之外加一条：距上一个关键帧超过 gap_cap = 5 帧就强制插入。改后密度落在 0.198 到 0.204，代价是关键帧数约为原来的 2.7 到 4.5 倍、地图规模约翻倍。它买到的不是更好的选择，而是更均匀的时间覆盖：行人经过时画面剧烈变化会催生密集关键帧，强制间隔把关键帧从「画面变化驱动」改成「时间覆盖驱动」，长程约束不再取决于场景里有没有扰动。",
        "鲁棒重加权保留基座的 L1 目标，在其上叠一层迭代重加权最小二乘：残差 r 的权重取 Huber 形式 w = min(δ / |r|, 1)，δ = 0.1 逐通道，权重在每一次跟踪迭代都重新计算，跟着位姿一起更新。两个通道的损失按权重之和而不是像素数归一化：L = α · Σ w_rgb · v · |I − Î| / Σ w_rgb + (1 − α) · Σ w_d · |D − D̂| / Σ w_d，α = 0.9。按权重和归一化让权重只重新分配「哪些像素参与」，不缩放目标函数；所有权重相等时退化为未修改的损失。",
        "密度生命周期把「每创建一个高斯就立即提交」换成证据检验。每个高斯创建时带一个谱系标识，之后每个看到它的关键帧重投影它；设 τ_d = max(0.03 m, 0.02 × 深度)，观测深度与投影深度之差为 δ，则 |δ| ≤ τ_d 且平均绝对颜色差不超过 0.15 的视角支持该谱系，δ > τ_d 反驳，δ < −τ_d 视为被遮挡、既不支持也不反驳。证据按 C+ = Σ s·h 在支持视角累加、按 C− = Σ s 在反驳视角累加，其中 h = clip(1 − |δ| / τ_d, 0, 1)：C+ ≥ 2 且 C+ > C− 时晋升，C− ≥ 2 且 C− > C+ 时整体拒绝，连续五个关键帧未确认则过期。关闭可靠性时，同一检验改用整数计数。创建出的谱系中位数约 0.55 被删除，所以与未修改基线的比较实际上是两套密度规则之间的比较，未修改基线因此单列一行。",
        "可选的语义掩码只在组合配置里打开：Mask R-CNN 人像掩码（膨胀 7 像素）有三个消费点，建图损失、关键帧插入门、跟踪残差；最后一项只在跟踪的前 10 次迭代里起硬掩码作用，之后由软权重接管。无掩码臂只是在这一个组件内部关闭三条通路，从不触碰可靠性信号。权重最终消费在两个位置：跟踪残差处把 max(w_rel, 0.10) 乘在 Huber 权重上，候选确认处把静态置信度 s 当作证据权重送入密度生命周期；前者影响位姿，后者影响地图。",
    ])

    # ============================================================ 第 2 节
    p_lossless = find_p(tc, '无损通用压缩器在这类地图上')
    insert_before = p_lossless
    parent = insert_before.getparent()
    idx = list(parent).index(insert_before)
    codec_para = clone_para(
        body_tmpl,
        "压缩的做法分三步。第一步按属性分组：位置、不透明度、缩放、旋转与球谐系数各成一组；旋转组不直接存四元数的四个分量，而是把归一化后的四元数存成三个非首分量（首分量符号固定为非负），第四个分量在解码时由单位约束恢复，因此只占三个字段。第二步按该图自身的取值范围对每组做均匀量化：步长由该组的位宽 b 决定，两端点写进文件头，不向评测面板拟合（式 (2)）；只有取值范围来自每张图自己，位宽等其余参数对所有图固定。第三步把量化后的整数流用 zlib 熵编码，解码按逆映射还原为标准 PLY，交给与源地图相同的光栅化器。三个工作点只改一组位宽，按位置/不透明度/缩放/旋转/球谐的顺序依次为 16/8/8/8/8、10/6/6/6/6、8/4/4/4/4。",
    )
    parent.insert(idx, codec_para)

    h23 = find_p(tc, '2.3 离线修复与在线/离线放置')
    insert_after(h23, body_tmpl, [
        "离线修复把 DynaGSLAM 式的动态高斯管理从运行期搬到离线：对象是冻结后的地图，静态层逐位不变，只对腾空区按观测重建，输出是按时间的动态层序列，而不是改写合并后的地图。机制本体沿用 DynaGSLAM 的动态高斯管理，本工作的增量是放置方式、静态层冻结隔离与在线/离线放置对照，不主张机制本身是新的。算子分两阶段：先在腾空区内部按多视角一致性挑出可靠的深度观测，再按观测表面补一组新基元并做局部优化；优化目标只包含静态层与新基元的渲染一致性，不触碰原始地图。静态层冻结与生命周期管理是两项必需的防护，拿掉就失效。",
        "测量上，反动态代价用一个探针：在冻结地图的腾空区把被抹掉的动态内容原样插回，得到「如果保留会怎样」的天花板，再拿实际读数去比；放置对照则把同一机制分别放到在线与离线两种位置。",
    ])

    # ============================================================ 第 3 节
    p_state = find_p(tc, '状态一致性按前提处理')
    set_text(p_state,
             "状态一致性按前提处理：要求参数张量、账本张量与优化器统计量三者的长度在任意时刻相等，三条变异路径按同一条规则维护。追加把新基元按「创建即锚定」纳入：归属关键帧写当前帧号、观测计数置零、谱系按来源分配；收缩用同一个掩码同时删参数与账本；载入把存档地图当作刚出生来初始化，锚定在载入帧、观测置零、谱系标为未跟踪、优化器统计量随参数重建。载入之后的状态与原生生长出来的地图在结构上同构，下游任何一条变异路径都不需要为载入的基元写特例；契约由运行期一致性校验强制执行。坐标才是这一项工作的核心：每个会话的世界坐标系锚定在该会话的首帧相机位姿上，而 RGB-D 载入器读取的是逐帧位姿文件，不是米制的传感器轨迹，所以同一房间的两次录制可以相差数十度的旋转和米级的平移，两者各自都是对的。")

    p_pub = find_p(tc, '变换必须由公开量算出')
    insert_after(p_pub, body_tmpl, [
        "接管协议上，载入的基元按一等几何体接纳：锚定在当前关键帧、观测计数置零、不带谱系，优化器无条件重建，使参数与账本张量一起交换。用单位变换载入是管线接受的合法配置，未修正臂就用它，管线不会拒绝；坐标修正的必要性因此必须由测量来建立。",
    ])

    tree.write(str(docp), xml_declaration=True, encoding='UTF-8', standalone=True)
    tmp = dst.with_suffix('.tmp')
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(WORK.rglob('*')):
            if f.is_file():
                z.write(f, f.relative_to(WORK))
    tmp.replace(dst)
    print('written', dst)


if __name__ == '__main__':
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else DOCX
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else src
    main(src, dst)
