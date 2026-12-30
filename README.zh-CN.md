# PenRehearsal  |  只读一次，先在物理模型里试接

[English](README.md) · [27 秒正反对照视频](https://raw.githubusercontent.com/ArtificialZeng/PenRehearsal/main/replay.mp4) · [105 行预演程序](rehearse.py) · [逐轮数据](paired.csv) · [离线复核](verify.py)

**只看一眼，22 个关节能把笔接住，连续转满一分钟吗？**

第 845241 轮，原版出手后 0.515 秒笔就落地了。预演程序把动作时序推迟 40 毫秒，笔在手上转满一分钟，累计 30.72 个有效净圈。换到第 845231 轮，预演最看好的动作却在第 35.78 秒掉了笔，原版反而成功。视频保留了这两个结果。

[![第 845241 轮的同一时刻，左边是原版，右边是预演版](845241_at_136.png)](https://raw.githubusercontent.com/ArtificialZeng/PenRehearsal/main/replay.mp4)

## 两组测试各赢了多少次

ArtificialZeng · AI 辅助编程和实验 · CPU 仿真自测

研究标的为翁家翌 [Beating Neural Nets with Code](https://trinkle23897.github.io/beating-neural-nets/#en-appendix-unitree) 里的 [Unitree Dex5-S 转笔公开挑战](https://github.com/Trinkle23897/beating-neural-nets/tree/bbf62bc062c414a93d293769867ca0a9adfae2ae/unitree)。原版把 8 组、每组 22 个关节目标编码进 365 字节，通过初始观测挑选循环起点。原文 913/1024 是视频测试成绩。本包的原版分数来自同机重跑。比较限于 CPU 公开协议，未复现视频所用 GPU 投放，也未对战宇树的神经网络。

**结果**　公开组 111/128 → 114/128，追加组 222/256 → 241/256。公开组净增 3 次，单独看差异不显著。追加组少失败 19 次，从 34 次降到 15 次，降幅 55.88%。代价是每次决策需要更多计算，预热后 CPU 耗时中位数从 0.320 毫秒增至 459.549 毫秒。仿真会等待计划完成，实机实时性尚未验证。见 [研究定位与代价](readout.md)、[逐次配对结果](paired.csv) 及 [原命令抽查](official-cli.txt)。本机重新下载固定版本后，分别用原始命令对 4 个场景的两版动作进行复核，8 项通过状态及打印的圈数与逐轮表相符。

![成对比较](paired.png)

## 方法与边界

1. 输入为评测器给出的 6 个带噪数值，分别编码位置和方向。整个回合只读一次。模型没有拿到种子、精确初态、评分环境句柄或执行期反馈。
2. 从手掌坐标系做逆变换，结合投放范围估计初态。以该估计为中心，沿三组由手工指定的位置和角度偏移各取正负，得到共 7 种假设。它们是用于稳健性检查的样本，不是对真实误差分布的精确推断。
3. 以原动作循环为起点。依次考虑原时序、相位前后移动 2 或 4 个控制周期、4 个短暂停顿方案、2 个短时缩放方案。针对每个方案，在独立的同型物理模型上向前模拟至多 52 步控制，即 1.04 仿真秒。
4. 用笔心高度、是否仍在手掌附近、转动方向和累计旋转量判断试接效果。只要当前方案的失误数已不可能严格小于已知最优值，就停止这个方案。平局保留先出现的方案。某一方案全部通过时停止搜索。
5. 最终只提交一条动作序列，前 30 个控制周期后进入长度 48 的循环。没有权重拟合、强化学习、神经网络、反向传播或梯度下降。编程时试了多种规则，正式投放时仍要做离散试算。该方法依赖原版动作循环，属于公开挑战允许的改写实验，不满足原始封闭任务中禁止参考已有解法的独立生成条件。

每轮时长 60 秒，手腕固定，22 个关节从零位开始。物理更新 200 Hz，控制更新 50 Hz。手要碰到笔，笔不能触地，还要累积至少 10 个有效净圈。计圈由相邻时刻笔轴的水平有向叉积累加，反转相消。使用 16 毫米直径笔。通过分数只来自原评测器，预演的成功不计入成绩。

## 实验设计与验证

- [本地冻结说明](PLAN.md) 与 [哈希](FROZEN.sha256)。先在从 0 开始的小编号上开发。两组正式评测均不用于选动作常数。开发期间启动了原程序的测试，候选程序定稿后才开始对其正式评分。未做第三方预注册或认证。
- 公开组 845230–845357 是作者指定的 128 次。追加组 179201–179456 是实验前选定的连续 256 次。两组分开报告。合并行是探索性汇总，不能算另一批独立验证。两侧各 384 个完整回合，不用短时代理替代正式结果。
- [原始记录](raw) 含四个 CSV。列次为种子、是否通过、有效圈数和带负载墙钟秒数。[配对表](paired.csv) 与 [统计](report.json) 可用标准库脚本重建。精确双侧检验仅考察胜负不同的投放，使用二项分布 p=0.5 的两侧小尾概率。它评估的是这一组投放的配对差异，不说明能泛化到真机、其他手、其他笔或其他传感器。
- [决策举例](examples.json) 为正式评估后选出的一次挽救和一次退步。完整枚举 11 个方案只是为了复核先前的选择。实际策略会提前结束。两份 .npz 中 old、new 均为 12001 行，每行含 22 个关节位置和笔的 xyz、wxyz 四元数。eye 是唯一的初始观测。渲染只改颜色、光照和镜头。视频含变速，屏幕显示仿真时间。
- 预演版的新增入口文件 rehearse.py 共 3189 字节，调用原 365 字节代码，合计 3554 字节。运行时还读取挑战提供的场景包 4351182 字节，其中包括两种笔的场景和摩擦参数，只使用原尺寸。外部依赖、Python 运行环境及 MuJoCo 不计源码字节。原版控制本身不用加载场景。不能把此策略的成绩说成来自 332 字节。
- 单独的 [压缩工具](compact.py) 把原版 176 个量化数值逐字节平移后改用 Latin-1。解码整数逐项相等，原版相位计算和后续乘法保持原样。对 384 次读数比较每次输出的全部 48 × 22 个浮点数，字节完全相同。compact-local.py 的 332 字节包括编码声明，生成器本身另计。没有重新评测一项新的成功率。

## 复核步骤

从本包根目录运行。第一步用 Python 标准库检查文件摘要，并在临时目录从四份原始记录重建配对表和统计结果。执行仿真前需获取原作者公开的 3 个文件，下载后自动检查 SHA-256。本包不重新分发原版代码和原场景。参阅原作者的 [任务材料与上游许可](https://github.com/Trinkle23897/beating-neural-nets/tree/bbf62bc062c414a93d293769867ca0a9adfae2ae/unitree/licenses)。

```bash
python3 verify.py
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python fetch.py
python -B -m unittest -v test_public
python compact.py
python verify_choice.py
```

按作者原始命令独立执行公开组。耗时可能较长。

```bash
python upstream/eval.py upstream/365b.py
python upstream/eval.py rehearse.py
```

并行运行时，每个工作进程调用原版 eval.py 的 evaluate。以不同输出目录保留随包证据。按机器配置调整 jobs。

```bash
mkdir rerun
python runner.py upstream/365b.py rerun/base128.csv --jobs 7
python runner.py rehearse.py rerun/ours128.csv --jobs 6
python runner.py upstream/365b.py rerun/base256.csv --start 179201 --n 256 --jobs 5
python runner.py rehearse.py rerun/ours256.csv --start 179201 --n 256 --jobs 8
```

如需生成对照视频，可在 macOS 设置 MUJOCO_GL=cgl，在其他平台使用支持的离屏后端。另装带 libx264 的 ffmpeg，CJK_FONT 指向本地中文字体。运行 `python film.py pair.mp4`。图表另需 matplotlib，运行 `python charts.py all`。如需调用控制器，可直接使用 `from rehearse import play`，传入作者定义的六维观测列表，得到前奏和循环。它不能直接驱动真实设备。

## 开源与署名

原创代码和配套文档采用 [MIT 许可](LICENSE)，署名 ArtificialZeng。上游程序、仿真模型和第三方素材的权利归属见 [来源与许可说明](NOTICE.md)。
