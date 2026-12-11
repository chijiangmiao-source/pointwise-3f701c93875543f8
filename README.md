# 桥梁冲击试验站库

一个目录保存一个试验在一座站的工作。站号 0、1、2 对应甲、乙、丙。每站由一个活动的 Station 实例服务，可以从不同线程调用。试验号使用 UUID。关闭所在进程后，可用相同身份重新打开原目录。

`Station(root, trial, site)` 打开站库。`confirm(stage, raw)` 按初测 1、复测 2 的次序收样，返回已确认的测次。已确认的同次同样重送可取回原确认号。`point()` 取得当时的读点，`point().packet()` 交一次完整包。`compact()` 整理本站。`assess(left, right)` 接收两个 bytes 包，成功返回带有 `stage`、`wave`、`peak` 的判读结果。配对无效抛出 `InvalidPair`，波形不全抛出 `WaveUnavailable`。峰位的单位为样点。

从仓库根运行 `python3 -B -m bridge_trial.demo`，可看整理暂停期间的交包结果，以及在两个确认窗口终止站进程后从原目录读回的结果。`python3 -B -m bridge_trial.incident` 单独重放甲初乙复事故。`python3 -B -m unittest discover -s tests -v` 运行完整业务检查。运行清单中的 setup、verify、demo 使用参数数组，setup 是命令列表。演示和测试只在各自的临时目录内工作。
