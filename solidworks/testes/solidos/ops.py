# Refaz no OpenCascade as chamadas que o suplemento fez ao SolidWorks simulado, com as coordenadas de cada esboço.
import json,sys,math,re,os
sys.path.insert(0,os.path.dirname(__file__))
src=open(os.path.join(os.path.dirname(__file__),'occ.py')).read().split('S={}; ruins=0')[0]; exec(src)
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
def faz(f):
    j=json.load(open(f)); corpo=None; loft=[]
    for o in j["ops"]:
        def esb(e):
            T=e["T"]; P=lambda x,y,h=0: gp_Pnt(*[1000*(T[9+i]+x*T[i]+y*T[3+i]+h*T[6+i]) for i in range(3)]); n=gp_Dir(*T[6:9]); laco=[];ls=[];cons=None
            for t,ax,ay,mx,my,bx,by,r in e["segs"]:
                if t==9: continue
                if t==8: cons=(P(ax,ay),P(bx,by)); continue
                if t==2: ls.append(BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(P(mx,my),n),1000*r)).Edge()).Wire()); continue
                if not laco: ini=(ax,ay); w=BRepBuilderAPI_MakeWire()
                a,b=P(ax,ay),P(bx,by)
                w.Add((BRepBuilderAPI_MakeEdge(a,b) if t==0 else BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(a,P(mx,my),b).Value())).Edge()); laco.append(1)
                if len(laco)>1 and abs(bx-ini[0])+abs(by-ini[1])<2e-8: ls.append(w.Wire()); laco=[]
            assert not laco,"contorno aberto"
            return ls,P,n,cons,T
        def pris(e,h0,h):
            ls,P,n,_,T=esb(e); v=gp_Vec(*[1000*h*c for c in T[6:9]])
            tr=gp_Trsf(); tr.SetTranslation(gp_Vec(*[1000*h0*c for c in T[6:9]]))
            return [BRepBuilderAPI_Transform(BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(gp_Pln(P(0,0),n),w,True).Face(),v).Shape(),tr,True).Shape() for w in ls]
        une=lambda a,b: b if a is None else BRepAlgoAPI_Fuse(a,b).Shape()
        def tira(c,ks):
            A=TopTools_ListOfShape(); A.Append(c); B=TopTools_ListOfShape(); [B.Append(k) for k in ks]; q=BRepAlgoAPI_Cut(); q.SetArguments(A); q.SetTools(B); q.Build(); return q.Shape()
        t=o["tipo"]
        if t=="Extruda":
            s=pris(o["e"],0,o["h"]); s=s[0] if len(s)==1 else tira(s[0],s[1:]); corpo=une(corpo,s)
        elif t=="Gira":
            ls,P,n,(a,b),T=esb(o["e"]); corpo=une(corpo,BRepPrimAPI_MakeRevol(BRepBuilderAPI_MakeFace(gp_Pln(P(0,0),n),ls[0],True).Face(),gp_Ax1(a,gp_Dir(gp_Vec(a,b)))).Shape())
        elif t=="Loft":
            lo=BRepOffsetAPI_ThruSections(True,len(o["p"])==2,1e-4)
            for e in o["p"]: lo.AddWire(esb(e)[0][0])
            lo.Build(); loft.append(lo.Shape())
        elif t=="Padrao":
            ks=[]
            for s in loft:
                for k in range(o["n"]):
                    m=gp_Trsf(); m.SetRotation(gp_Ax1(gp_Pnt(0,0,0),gp_Dir(*o["eixo"])),2*math.pi*k/o["n"]); ks.append(BRepBuilderAPI_Transform(s,m,True).Shape())
            assert o["cortes"]==len(loft); corpo=tira(corpo,ks)
        elif t=="Corta":
            if corpo is None: # bloco com a face inclinada do teste, 6 mm de espessura para dentro
                T=o["e"]["T"]; ls,P,n,_,_=esb({"T":T,"segs":[]}); tr=gp_Trsf(); corpo=BRepPrimAPI_MakeBox(gp_Ax2(P(-.02,-.02,-.006),n,gp_Dir(*T[:3])),130,90,6).Shape(); bloco=vol(corpo)
            l=o["lado"]; corpo=tira(corpo,pris(o["e"],-1,2) if l==0 else pris(o["e"],0,-(o["fundo"] or 1)))
    if corpo is None: print("     ",j["nome"],"só referência"); return 0
    v=vol(corpo); esp=j["volume"]; b=Bnd_Box(); BRepBndLib.AddOptimal_s(corpo,b,False,False); c=b.Get()
    ok=BRepCheck_Analyzer(corpo).IsValid() and solidos(corpo)==1 and (not esp or abs(v/esp-1)<0.004)
    print("ok   " if ok else "RUIM ",j["nome"],"volume %.1f esperado %.1f caixa"%(v,esp),[round(x,2) for x in c],("cortou %.0f"%(bloco-v) if "treliça" in j["nome"] else "")); return not ok
sys.exit(sum(faz(f) for f in sys.argv[1:]))
