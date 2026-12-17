# 圖示產生函式庫：垂直堆疊、寬 820 的 SVG（panel/box/bar/line/circ/poly、Plot 座標軸）。
# 用法：在產生腳本裡 from figlib import *；需要 numpy。輸出到 docs/figures/。
import numpy as np, math, json
BLUE="#2a78d6";ORANGE="#eb6834";AQUA="#1baf7a";PURPLE="#7c56c8";RED="#d94040";INK="#0b0b0b";MUTED="#6f6d68";GRN="#12805a";GRID="#e6e6e6"
import os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','docs','figures')+os.sep
class F:
    def __init__(s,name,H):
        s.name=name;s.H=H;s.L=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 {H}" width="820" height="{H}" font-family="system-ui,sans-serif">',f'<rect width="820" height="{H}" fill="#fcfcfb" rx="10"/>']
    def T(s,x,y,t,size=12,col=INK,anchor="start",w="400"):s.L.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{w}" fill="{col}">{t}</text>')
    def panel(s,y,h,title):
        s.L.append(f'<rect x="10" y="{y}" width="800" height="{h}" fill="white" rx="8" stroke="#e0e0e0"/>');s.T(410,y+24,title,15,INK,"middle","700")
    def box(s,x,y,w,h,col,op=0.07):s.L.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{col}" opacity="{op}" stroke="{col}" stroke-width="1"/>')
    def bar(s,x,y,w,h,col):s.L.append(f'<rect x="{x}" y="{y}" width="{max(w,2):.1f}" height="{h}" fill="{col}" opacity="0.88"/>')
    def line(s,x1,y1,x2,y2,col=MUTED,sw=1,dash=None):
        d=f' stroke-dasharray="{dash}"' if dash else ''
        s.L.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{sw}"{d}/>')
    def circ(s,x,y,r,col,fill="none",sw=1.5,op=1):s.L.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{col}" stroke-width="{sw}" opacity="{op}"/>')
    def poly(s,pts,col,sw=1.6,op=1):
        if len(pts)>1:s.L.append('<polyline fill="none" stroke="%s" stroke-width="%s" opacity="%s" points="%s"/>'%(col,sw,op," ".join("%.1f,%.1f"%p for p in pts)))
    def save(s):
        s.L.append('</svg>');open(OUT+s.name,'w').write('\n'.join(s.L));print('wrote',s.name)
class Plot:
    def __init__(s,f,x,y,w,h,xr,yr):
        s.f=f;s.x=x;s.y=y;s.w=w;s.h=h;s.xr=xr;s.yr=yr
    def X(s,v):return s.x+(v-s.xr[0])/(s.xr[1]-s.xr[0])*s.w
    def Y(s,v):return s.y+s.h-(v-s.yr[0])/(s.yr[1]-s.yr[0])*s.h
    def frame(s,xt=None,yt=None):
        s.f.L.append(f'<rect x="{s.x}" y="{s.y}" width="{s.w}" height="{s.h}" fill="white" stroke="#d0d0d0"/>')
        for v in (xt or []):
            s.f.line(s.X(v),s.y,s.X(v),s.y+s.h,GRID,0.8);s.f.T(s.X(v),s.y+s.h+13,"%g"%v,10,MUTED,"middle")
        for v in (yt or []):
            s.f.line(s.x,s.Y(v),s.x+s.w,s.Y(v),GRID,0.8);s.f.T(s.x-5,s.Y(v)+3,"%g"%v,10,MUTED,"end")
        if s.xr[0]<0<s.xr[1]:s.f.line(s.X(0),s.y,s.X(0),s.y+s.h,"#999",1)
        if s.yr[0]<0<s.yr[1]:s.f.line(s.x,s.Y(0),s.x+s.w,s.Y(0),"#999",1)
    def curve(s,xs,ys,col,sw=1.8):
        seg=[]
        for a,b in zip(xs,ys):
            if s.yr[0]<=b<=s.yr[1] and s.xr[0]<=a<=s.xr[1]:seg.append((s.X(a),s.Y(b)))
            else:
                s.f.poly(seg,col,sw);seg=[]
        s.f.poly(seg,col,sw)
    def dot(s,a,b,col,r=3.5,op=1):s.f.circ(s.X(a),s.Y(b),r,col,col,1,op)
