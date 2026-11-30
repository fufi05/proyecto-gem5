"""arm_se.py - gem5 ARM, modo SE, multinucleo O3 parametrizable.
Uso: gem5.opt -d <outdir> configs/arm_se.py --bin bin/gemm_pthreads --args 128 4 -n 4 --width 2
"""
import argparse
from gem5.components.boards.simple_board import SimpleBoard
from gem5.components.cachehierarchies.classic.private_l1_private_l2_cache_hierarchy import PrivateL1PrivateL2CacheHierarchy
from gem5.components.cachehierarchies.classic.private_l1_shared_l2_cache_hierarchy import PrivateL1SharedL2CacheHierarchy
from gem5.components.cachehierarchies.classic.private_l1_shared_l2_cache_hierarchy import PrivateL1SharedL2CacheHierarchy
from gem5.components.memory import SingleChannelDDR4_2400
from gem5.components.processors.simple_processor import SimpleProcessor
from gem5.components.processors.cpu_types import CPUTypes
from gem5.isas import ISA
from gem5.resources.resource import BinaryResource
from gem5.simulate.simulator import Simulator

CPUS = {"timing": CPUTypes.TIMING, "minor": CPUTypes.MINOR, "o3": CPUTypes.O3}

p = argparse.ArgumentParser()
p.add_argument("--bin", required=True)
p.add_argument("--args", nargs="*", default=[])
p.add_argument("-n", "--cores", type=int, default=1)
p.add_argument("-n", "--cores", type=int, default=1)
p.add_argument("--cpu", choices=list(CPUS), default="o3")
p.add_argument("--width", type=int, default=8)
p.add_argument("--rob", type=int, default=192)
p.add_argument("--vl", type=int, default=4)
p.add_argument("--l1", default="32KiB")
p.add_argument("--l2", default="512KiB")
p.add_argument("--comsize", type=int, default=0, help=">0: fija forwardComSize y backComSize")
p.add_argument("--wb", type=int, default=8, help="wbWidth fijo (con wbWidth=ancho el O3 de v26 da panic de TimeBuffer)")
a = p.parse_args()

proc = SimpleProcessor(cpu_type=CPUS[a.cpu], isa=ISA.ARM, num_cores=a.cores, clk_freq="2GHz")
proc = SimpleProcessor(cpu_type=CPUS[a.cpu], isa=ISA.ARM, num_cores=a.cores, clk_freq="2GHz")
for c in proc.get_cores():
    cpu = c.core
    if a.cpu == "o3":
        for attr in ("fetchWidth", "decodeWidth", "renameWidth", "dispatchWidth",
                     "issueWidth", "commitWidth", "squashWidth"):
            if hasattr(cpu, attr):
                setattr(cpu, attr, a.width)
        cpu.numROBEntries = a.rob
        if a.comsize:
            for attr in ("forwardComSize", "backComSize"):
                if hasattr(cpu, attr):
                    setattr(cpu, attr, a.comsize)
        if a.wb:
            cpu.wbWidth = a.wb
    cpu.isa[0].sve_vl_se = a.vl
cache_hierarchy = (
    PrivateL1SharedL2CacheHierarchy(l1d_size=a.l1, l1i_size=a.l1, l2_size=a.l2)
    if a.cores > 1
    else PrivateL1PrivateL2CacheHierarchy(
        l1d_size=a.l1, l1i_size=a.l1, l2_size=a.l2
    )
)

board = SimpleBoard(
    clk_freq="2GHz",
    processor=proc,
    memory=SingleChannelDDR4_2400("2GiB"),
    cache_hierarchy=cache_hierarchy,
)
board.set_se_binary_workload(BinaryResource(a.bin), arguments=a.args)

sim = Simulator(board=board)
sim.run()
print("exit:", sim.get_last_exit_event_cause())
