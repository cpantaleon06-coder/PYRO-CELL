import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,
  "axes.titlesize":10,"axes.titleweight":"bold","figure.dpi":200})
C1,C2,C3,C4,GR="#1f5f8b","#d98c1f","#3f8f5a","#b8463a","#9aa3ab"
out="/tmp/paper/fig/"
def save(f,n): f.tight_layout(); f.savefig(out+n,dpi=200); plt.close(f)

# 1 balance de masa
f,ax=plt.subplots(figsize=(6.2,2.6))
et=["Sargazo fresco\n(80 % agua)","Torta prensada\n(72 % agua)","Paca seca\n(15 % agua)"]
ms=[200,200,200]; ag=[800,514.3,35.3]
ax.barh(et,ms,color=C3,label="Materia seca")
ax.barh(et,ag,left=ms,color=C1,alpha=.75,label="Agua")
for i,t in enumerate([1000,714.3,235.3]): ax.text(t+15,i,f"{t:,.1f} kg".replace(",", " "),va="center")
ax.invert_yaxis(); ax.set_xlim(0,1180); ax.set_xlabel("kg por cada tonelada de sargazo fresco")
ax.legend(frameon=False,loc="lower right"); ax.set_title("Masa en cada paso (Estimado)")
save(f,"g1_masa.png")

# 2 productos por tonelada
f,ax=plt.subplots(figsize=(6.2,2.6))
n=["Alginato","Fucoidano crudo","Residuo sólido\n(materia seca)","Biochar\n(del residuo)"]
v=[29,8.6,81.4,24.4]
b=ax.bar(n,v,color=[C3,C3,GR,"#333"])
ax.bar([3],[44.8-24.4],bottom=[24.4],color="#333",alpha=.35)
for i,x in enumerate(v[:3]): ax.text(i,x+2,f"{x} kg",ha="center")
ax.text(3,47,"24 a 45 kg",ha="center")
ax.set_ylim(0,95); ax.set_ylabel("kg por t fresca"); ax.set_title("Productos de 1 t de sargazo fresco (200 kg de materia seca)")
save(f,"g2_productos.png")

# 3 area de secado
f,ax=plt.subplots(figsize=(6.2,2.6))
n=["B: secar todo\n3 kg/m²/d","B: secar todo\n5 kg/m²/d","C: secar residuo\n3 kg/m²/d","C: secar residuo\n5 kg/m²/d"]
v=[(479+194.9)/3,(479+194.9)/5,194.9/3,194.9/5]
ax.bar(n,v,color=[C2,C2,C1,C1]); [ax.text(i,x+4,f"{x:.0f} m²",ha="center") for i,x in enumerate(v)]
ax.set_ylabel("m² de cama por cada t/día"); ax.set_ylim(0,260); ax.set_title("Superficie de secado necesaria (Estimado, tasas Supuestas)")
save(f,"g3_area.png")

# 4 capacidad 200 vs 400
import numpy as np
f,ax=plt.subplots(figsize=(6.2,2.6))
lab=["Capacidad de\nla maquinaria","Capacidad del\nsecadero","Caudal de\noperación"]
a=[1.20,1.25,1.20]; c=[7.31,4.10,4.10]; x=np.arange(3); w=.36
ax.bar(x-w/2,a,w,color=C1,label="200 m²"); ax.bar(x+w/2,c,w,color=C2,label="400 m²")
for i in range(3): ax.text(i-w/2,a[i]+.12,f"{a[i]:.2f}",ha="center"); ax.text(i+w/2,c[i]+.12,f"{c[i]:.2f}",ha="center")
ax.set_xticks(x,lab); ax.set_ylabel("t de sargazo fresco por día"); ax.set_ylim(0,8.3); ax.legend(frameon=False)
ax.set_title("El secadero limita el caudal (Estimado)")
save(f,"g4_capacidad.png")

# 5 productos por dia
f,ax=plt.subplots(figsize=(6.2,2.6))
lab=["Alginato\n(kg/d)","Fucoidano crudo\n(kg/d)","Biochar mín.\n(kg/d)","Biochar máx.\n(kg/d)","Agua condensada\n(L/d, máx.)"]
a=[1.2*29,1.2*8.6,29,54,600]; c=[4.10*29,4.10*8.6,100,184,2000]
x=np.arange(5)
ax.bar(x-w/2,a,w,color=C1,label="200 m² (1.20 t/d)"); ax.bar(x+w/2,c,w,color=C2,label="400 m² (4.10 t/d)")
for i in range(5): ax.text(i-w/2,a[i]*1.12,f"{a[i]:.0f}",ha="center",fontsize=8); ax.text(i+w/2,c[i]*1.12,f"{c[i]:.0f}",ha="center",fontsize=8)
ax.set_yscale("log"); ax.set_ylim(5,5000); ax.set_xticks(x,lab,fontsize=8); ax.legend(frameon=False,loc="upper left")
ax.set_title("Productos por día de operación (Estimado, escala logarítmica)")
save(f,"g5_productos_dia.png")

# 6 energia de secado 200 m2
f,ax=plt.subplots(figsize=(6.2,2.6))
n=["Calor que pide\nel secado","Escape del motor\nde vapor (26 %)","Metano sobrante\nen la caldera (12 %)","Calor que falta"]
v=[584,152,70,584-152-70]
ax.bar(n,v,color=[C4,C2,C3,GR]); [ax.text(i,x+10,f"{x:.0f}",ha="center") for i,x in enumerate(v)]
ax.set_ylabel("kWh térmicos por día"); ax.set_ylim(0,660); ax.set_title("Calor de secado en la planta de 200 m² a 1.2 t/d (Estimado)")
save(f,"g6_energia.png")

# 7 equilibrio
f,ax=plt.subplots(figsize=(6.2,2.6))
p=["8.00","8.15","13.35","20.00"]; e=[39.8,37.0,8.0,3.2]; pr=[379.6,331.3,27.2,7.3]; x=np.arange(4)
ax.bar(x-w/2,e,w,color=C3,label="Costos del estudio"); ax.bar(x+w/2,pr,w,color=C4,label="Costos ×1.5 (prudentes)")
for i in range(4): ax.text(i-w/2,e[i]*1.12,f"{e[i]}",ha="center",fontsize=8); ax.text(i+w/2,pr[i]*1.12,f"{pr[i]}",ha="center",fontsize=8)
ax.axhline(1.2,color=C1,ls="--",lw=1); ax.text(-0.6,1.3,"200 m²",color=C1,fontsize=8,ha="left")
ax.axhline(4.1,color=C2,ls="--",lw=1); ax.text(-0.6,4.4,"400 m²",color=C2,fontsize=8,ha="left")
ax.set_yscale("log"); ax.set_ylim(1,900); ax.set_xticks(x,[s+" USD/kg" for s in p]); ax.set_ylabel("t frescas/día para no perder")
ax.legend(frameon=False,loc="upper right",fontsize=8); ax.set_title("Punto de equilibrio según el precio del alginato (Estimado)")
save(f,"g7_equilibrio.png")
print("ok")
