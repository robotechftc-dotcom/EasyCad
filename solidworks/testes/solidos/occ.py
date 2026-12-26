# Refaz cada receita num núcleo CAD de verdade (OpenCascade) e confere os sólidos.
import json,sys,math,glob,os
from OCP.gp import *
from OCP.BRepBuilderAPI import *
from OCP.BRepPrimAPI import *
from OCP.BRepAlgoAPI import *
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.GC import GC_MakeArcOfCircle
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopTools import TopTools_ListOfShape
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
def vol(s):
    g=GProp_GProps(); BRepGProp.VolumeProperties_s(s,g); return g.Mass()
def solidos(s):
    e=TopExp_Explorer(s,TopAbs_SOLID); n=0
    while e.More(): n+=1; e.Next()
    return n
def refaz(j):
    corpo=None; erro=[]
    for p in j["passos"]:
        O,X,Y=p["O"],p["X"],p["Y"]; N=[X[1]*Y[2]-X[2]*Y[1],X[2]*Y[0]-X[0]*Y[2],X[0]*Y[1]-X[1]*Y[0]]
        def pt(x,y,h=0): return gp_Pnt(*[O[i]+x*X[i]+y*Y[i]+h*N[i] for i in range(3)])
        n=gp_Dir(*N)
        def fio(l,h=0):
            w=BRepBuilderAPI_MakeWire()
            for t,ax,ay,mx,my,bx,by,r in l:
                if t==2: e=BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(pt(mx,my,h),n),r)).Edge()
                elif t==0: e=BRepBuilderAPI_MakeEdge(pt(ax,ay,h),pt(bx,by,h)).Edge()
                else: e=BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(pt(ax,ay,h),pt(mx,my,h),pt(bx,by,h)).Value()).Edge()
                w.Add(e)
            assert w.IsDone(); return w.Wire()
        def prisma(ls,h0,h):
            # contornos par/ímpar: subtrai os de dentro
            sol=None; v=gp_Vec(*[c*h for c in N]); area=[]
            fs=[BRepBuilderAPI_MakeFace(gp_Pln(pt(0,0,h0),n),fio(l,h0),True).Face() for l in ls]
            ss=[BRepPrimAPI_MakePrism(f,v).Shape() for f in fs]
            return ss
        une=lambda a,b: b if a is None else BRepAlgoAPI_Fuse(a,b).Shape()
        t=p["tipo"]
        if t=="Extruda":
            ss=prisma(p["lacos"],0,p["h"]); s=ss[0]
            for k in ss[1:]: s=BRepAlgoAPI_Cut(s,k).Shape()
            corpo=une(corpo,s)
        elif t=="Gira":
            f=BRepBuilderAPI_MakeFace(gp_Pln(gp_Pnt(*O),n),fio(p["lacos"][0]),True).Face()
            corpo=une(corpo,BRepPrimAPI_MakeRevol(f,gp_Ax1(gp_Pnt(*O),gp_Dir(*Y))).Shape())
        elif t in("Fura","Recorta"):
            A=TopTools_ListOfShape(); A.Append(corpo) if corpo else None
            if corpo is None: 
                corpo=BRepPrimAPI_MakeBox(gp_Pnt(-5,-5,-3),gp_Pnt(130,90,0)).Shape(); A.Append(corpo)
            B=TopTools_ListOfShape()
            for k in (prisma(p["lacos"],-500,1000) if t=="Fura" else prisma(p["lacos"],1,-5)): B.Append(k)
            c=BRepAlgoAPI_Cut(); c.SetArguments(A); c.SetTools(B); c.Build(); corpo=c.Shape()
        elif t=="CortaVaos":
            B=TopTools_ListOfShape()
            for tr in p["trechos"]:
                lo=BRepOffsetAPI_ThruSections(True,len(tr)==2,1e-4)
                for h,l in tr: lo.AddWire(fio(l,h))
                lo.Build(); s=lo.Shape()
                for k in range(p["n"]):
                    m=gp_Trsf(); m.SetRotation(gp_Ax1(gp_Pnt(*O),n),2*math.pi*k/p["n"]); B.Append(BRepBuilderAPI_Transform(s,m,True).Shape())
            A=TopTools_ListOfShape(); A.Append(corpo); c=BRepAlgoAPI_Cut(); c.SetArguments(A); c.SetTools(B); c.Build(); corpo=c.Shape()
    return corpo
S={}; ruins=0
for f in sorted(glob.glob(sys.argv[1]+"/*.json")):
    j=json.load(open(f)); 
    try: s=refaz(j)
    except Exception as e: print("ERRO",f,j["nome"],repr(e)); ruins+=1; continue
    v=vol(s); ok=BRepCheck_Analyzer(s).IsValid() and solidos(s)==1 and (not j["volume"] or abs(v/j["volume"]-1)<0.004)
    ruins+=not ok; S.setdefault(j["nome"],s)
    print("ok " if ok else "RUIM",os.path.basename(f),j["nome"],"solidos",solidos(s),"volume %.1f esperado %.1f"%(v,j["volume"]),flush=True)
def inter(a,b): return vol(BRepAlgoAPI_Common(a,b).Shape())
P=[(a,b) for a in S for b in S if a.startswith("Pinhao") and b.startswith("Coroa") and a.split()[-1]==b.split()[-1]]
for a,b in P:
    i=inter(S[a],S[b]); print("par conico",a,"x",b,"interferencia mm3 %.4f"%i); ruins+=i>0.5
a=[k for k in S if k.startswith("Espinha de peixe 40d")]
def move(s,ang,x):
    m=gp_Trsf(); m.SetTranslation(gp_Vec(x,0,0)); r=gp_Trsf(); r.SetRotation(gp_Ax1(gp_Pnt(0,0,0),gp_Dir(0,0,1)),ang); return BRepBuilderAPI_Transform(s,m.Multiplied(r),True).Shape()
i=min((inter(S[a[0]],move(S[a[1]],f*2*math.pi/40,32)),f) for f in (0,.25,.5,.75)); print("par espinha",a,"interferencia mm3 %.4f fase %.2f"%i); ruins+=i[0]>0.5
print("falhas:",ruins)
