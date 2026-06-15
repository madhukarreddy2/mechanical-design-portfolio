# HMI operator-screen mockup for the conveyor (datasheet-style).
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch

fig, ax = plt.subplots(figsize=(11, 7)); ax.set_xlim(0,11); ax.set_ylim(0,7); ax.axis("off")
ax.add_patch(Rectangle((0,0),11,7,facecolor="#1c2733",edgecolor="k"))           # screen bezel
ax.add_patch(Rectangle((0.3,0.3),10.4,6.4,facecolor="#e9eef3",edgecolor="none"))# screen

# header
ax.add_patch(Rectangle((0.3,5.9),10.4,0.8,facecolor="#1f447a",edgecolor="none"))
ax.text(0.6,6.3,"CONVEYOR  C-01   |   PACKAGING LINE",color="white",fontsize=14,fontweight="bold",va="center")
ax.add_patch(Circle((9.7,6.3),0.22,facecolor="#2ecc71",edgecolor="k"))          # status lamp
ax.text(10.05,6.3,"RUN",color="white",fontsize=11,va="center",fontweight="bold")

# START / STOP buttons
ax.add_patch(FancyBboxPatch((0.7,3.6),2.2,1.4,boxstyle="round,pad=0.05",fc="#27ae60",ec="k"))
ax.text(1.8,4.3,"START",color="white",fontsize=18,fontweight="bold",ha="center",va="center")
ax.add_patch(FancyBboxPatch((0.7,1.9),2.2,1.4,boxstyle="round,pad=0.05",fc="#c0392b",ec="k"))
ax.text(1.8,2.6,"STOP",color="white",fontsize=18,fontweight="bold",ha="center",va="center")

# speed setpoint panel
ax.add_patch(FancyBboxPatch((3.4,2.4),3.6,2.6,boxstyle="round,pad=0.05",fc="white",ec="#888"))
ax.text(5.2,4.6,"BELT SPEED",fontsize=12,fontweight="bold",ha="center")
ax.text(5.2,3.7,"0.30",fontsize=34,fontweight="bold",ha="center",color="#1f447a")
ax.text(5.2,3.0,"m/s   (setpoint)",fontsize=11,ha="center",color="#555")
ax.add_patch(Rectangle((3.6,2.5),1.5,0.45,facecolor="#dfe6ee",edgecolor="#888")); ax.text(4.35,2.72,"-",ha="center",fontsize=16,fontweight="bold")
ax.add_patch(Rectangle((5.3,2.5),1.5,0.45,facecolor="#dfe6ee",edgecolor="#888")); ax.text(6.05,2.72,"+",ha="center",fontsize=16,fontweight="bold")

# readouts
ax.add_patch(FancyBboxPatch((7.4,2.4),3.0,2.6,boxstyle="round,pad=0.05",fc="white",ec="#888"))
ax.text(8.9,4.65,"PRODUCTION",fontsize=12,fontweight="bold",ha="center")
ax.text(7.6,4.0,"Throughput:",fontsize=11); ax.text(10.2,4.0,"34 /min",fontsize=11,ha="right",fontweight="bold")
ax.text(7.6,3.4,"Actual speed:",fontsize=11); ax.text(10.2,3.4,"0.30 m/s",fontsize=11,ha="right",fontweight="bold")
ax.text(7.6,2.8,"Total count:",fontsize=11); ax.text(10.2,2.8,"1,284",fontsize=11,ha="right",fontweight="bold")

# alarm banner
ax.add_patch(Rectangle((0.7,0.6),9.7,0.9,facecolor="#2ecc71",edgecolor="k"))
ax.text(5.55,1.05,"NO ACTIVE ALARMS   -   E-STOP: HEALTHY   -   GUARDS: CLOSED   -   VFD: READY",
        color="white",fontsize=11.5,fontweight="bold",ha="center",va="center")

ax.set_title("Conveyor HMI - Operator Main Screen (mockup)",fontsize=13,fontweight="bold")
out=r"C:\Users\madhu\Documents\conveyor_HMI.png"
plt.tight_layout(); plt.savefig(out,dpi=130,bbox_inches="tight"); print("SAVED",out)
