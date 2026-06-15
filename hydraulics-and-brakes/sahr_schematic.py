# Labeled cross-section schematic of the SAHR brake actuator (datasheet-style).
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrow
import os

fig, ax = plt.subplots(figsize=(11, 8))
ax.set_xlim(0, 11); ax.set_ylim(0, 9); ax.axis("off")
GREY="#9aa3ad"; DK="#5d646c"; COP="#c08457"; SPR="#3f5b88"; CH="#bcd0ee"

# housing outer walls (cross-section, two side walls + top cap)
ax.add_patch(Rectangle((3.0,1.6),0.55,6.0,facecolor=GREY,edgecolor="k"))      # left wall
ax.add_patch(Rectangle((7.45,1.6),0.55,6.0,facecolor=GREY,edgecolor="k"))     # right wall
ax.add_patch(Rectangle((3.0,7.0),5.0,0.6,facecolor=GREY,edgecolor="k"))       # top cap
# mounting flange (bottom)
ax.add_patch(Rectangle((2.3,1.0),6.4,0.7,facecolor=DK,edgecolor="k"))
# bottom wall with rod gland
ax.add_patch(Rectangle((3.0,1.6),1.7,0.7,facecolor=GREY,edgecolor="k"))
ax.add_patch(Rectangle((6.3,1.6),1.7,0.7,facecolor=GREY,edgecolor="k"))
# hydraulic release chamber (below piston)
ax.add_patch(Rectangle((3.55,2.3),3.9,0.9,facecolor=CH,edgecolor="none"))
# piston
ax.add_patch(Rectangle((3.55,3.2),3.9,0.9,facecolor=DK,edgecolor="k"))
# output rod (down through gland, out the bottom)
ax.add_patch(Rectangle((5.25,0.2),0.5,3.2,facecolor=COP,edgecolor="k"))
# spring (zig-zag) between piston top and top cap
import numpy as np
ys=np.linspace(4.1,7.0,16); xs=[5.5+(0.9 if i%2 else -0.9) for i in range(len(ys))]
ax.plot(xs,ys,color=SPR,lw=3)
# hydraulic port (into chamber)
ax.add_patch(Rectangle((8.0,2.55),0.9,0.4,facecolor=CH,edgecolor="k"))

# labels
def lbl(x,y,tx,ta="left"):
    ax.annotate(tx,(x,y),fontsize=11,ha=ta,va="center",
                bbox=dict(boxstyle="round,pad=0.25",fc="white",ec="#888"))
lbl(8.6,7.3,"Top cap")
lbl(9.0,5.6,"SPRING\n(applies brake)")
lbl(9.0,3.65,"Piston")
lbl(9.4,2.75,"Hydraulic\nrelease port")
lbl(0.5,2.75,"Release chamber\n(pressurize = RELEASE)")
lbl(0.6,1.35,"Mounting flange")
lbl(5.5,0.45,"Output rod -> brake",ta="center")

# operating arrows
ax.annotate("", xy=(5.5,3.3), xytext=(5.5,4.6), arrowprops=dict(arrowstyle="-|>",color="#b00",lw=2.5))
ax.text(4.0,4.0,"spring force\n(APPLY)",color="#b00",fontsize=10,ha="center")
ax.annotate("", xy=(6.8,3.6), xytext=(6.8,2.6), arrowprops=dict(arrowstyle="-|>",color="#06c",lw=2.5))
ax.text(7.9,3.5,"pressure\n(RELEASE)",color="#06c",fontsize=10,ha="left")

ax.set_title("SAHR Brake Actuator - Cross-Section (Spring-Applied, Hydraulically-Released)\n"
             "Fail-safe: lose hydraulic pressure -> springs apply the brake automatically",
             fontsize=12.5, fontweight="bold")
out=r"C:\Users\madhu\Documents\sahr_cross_section.png"
plt.tight_layout(); plt.savefig(out,dpi=130,bbox_inches="tight"); print("SAVED",out)
