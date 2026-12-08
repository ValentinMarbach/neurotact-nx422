from make3 import *
OR="#E08A1E"; GR="#9AA3B2"; BL="#2F6DB5"; RD="#c0392b"

def wrapw(text, width, size):
    words=text.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if len(t)*size*0.5>width and cur: lines.append(cur); cur=w
        else: cur=t
    if cur: lines.append(cur)
    return lines

def masks():
    PW=370; X0=[20,410,800,1190]; W_=1580; H=900
    s=W(W_,H)
    heads=["M1  Ti / Pt / Ti metal","M2  Openings in polyimide 2","M3  SIROF","M4  Outline"]
    notes=[["Site pad 20 × 54 µm","(about 1000 µm²)","","Passing tracks:","4 µm lines, 4 µm gaps"],
           ["Window 14 × 48 µm,","inside the pad"],
           ["SIROF fills the window","and laps the rim by 1 µm"],
           ["Everything outside this","line is etched away"]]
    for k in range(4):
        x0=X0[k]
        s.rect(x0,10,PW,H-20,"none","#bbbbbb",1.5,rx=10)
        s.t(x0+PW/2,44,heads[k],21,INK,"700","middle")
        cx0=x0+55; px=36; top=80; slen=130; bb=18
        oc=BL if k==3 else GR; osw=3 if k==3 else 1.5
        for j in range(8):
            xx=cx0+j*px
            s.rect(xx-3,top,6,slen,"none",oc,osw,rx=3)
        s.rect(cx0-12,top+slen,7*px+24,bb,"none",oc,osw,rx=4)
        rx0=cx0+3.5*px
        s.rect(rx0-30,top+slen+bb,60,60,"none",oc,osw)
        s.t(rx0+38,top+slen+bb+34,"ribbon",14,SUB)
        tail=top+slen+bb+52
        if k==0:
            for j in range(8):
                xx=cx0+j*px; tx=rx0-24+j*6.9
                s.line(xx,top+8,xx,top+slen,OR,2)
                s.a(f'<path d="M{xx},{top+slen} L{xx},{top+slen+bb/2} L{tx},{top+slen+bb/2} L{tx},{top+slen+bb+50}" fill="none" stroke="{OR}" stroke-width="1.6"/>')
                s.rect(tx-2.5,top+slen+bb+46,5,8,OR,OR,0)
        if k in(1,2):
            for j in range(8):
                xx=cx0+j*px
                for q in range(4): s.rect(xx-2,top+14+q*28,4,11,OR,OR,0,rx=2)
            if k==1:
                for j in range(8):
                    tx=rx0-24+j*6.9; s.rect(tx-2.5,top+slen+bb+46,5,8,OR,OR,0)
        s.t(x0+PW/2,tail+28,"One comb of 8 shanks, 400 µm pitch (not to scale)",13.5,SUB,anchor="middle")
        # shank detail
        sc=1.5; sx=x0+40; sw_=50*sc; tipy=tail+62; sp=86
        site_w,site_l=20*sc,54*sc; tw,tg=4*sc,4*sc
        site_x=sx+3*sc
        ys=[tipy+30+i*sp for i in range(4)]
        syb=ys[3]+site_l+40
        s.a(f'<path d="M{sx},{syb} L{sx},{tipy+25} Q{sx},{tipy} {sx+sw_/2},{tipy-6} Q{sx+sw_},{tipy} {sx+sw_},{tipy+25} L{sx+sw_},{syb}" fill="none" stroke="{oc}" stroke-width="{osw}"/>')
        lane={2:site_x+site_w+4*sc,1:site_x+site_w+4*sc+(tw+tg),0:site_x+site_w+4*sc+2*(tw+tg)}
        for i in range(4):
            yy=ys[i]; cy=yy+site_l/2
            if k==0:
                s.rect(site_x,yy,site_w,site_l,OR,OR,0,rx=site_w/2)
                if i==3: s.rect(site_x+site_w/2-tw/2,cy,tw,syb-cy,OR,OR,0)
                else:
                    lx=lane[i]
                    s.rect(site_x+site_w/2,cy-tw/2,lx+tw-(site_x+site_w/2),tw,OR,OR,0)
                    s.rect(lx,cy-tw/2,tw,syb-cy+tw/2,OR,OR,0)
            elif k==1: s.rect(site_x+3,yy+3,site_w-6,site_l-6,OR,OR,0,rx=(site_w-6)/2)
            elif k==2: s.rect(site_x+1,yy+1,site_w-2,site_l-2,OR,OR,0,rx=(site_w-2)/2)
        if k!=0:
            for j in range(3):
                cy=ys[j]+site_l/2; s.rect(lane[j],cy,tw,syb-cy,GR,GR,0,op=0.4)
            s.rect(site_x+site_w/2-tw/2,ys[3]+site_l/2,tw,syb-ys[3]-site_l/2,GR,GR,0,op=0.4)
        for i in range(3): s.t(sx+sw_+14,ys[i]+site_l+28,"≈ 500 µm",13,SUB)
        s.line(sx,syb+12,sx+sw_,syb+12,GR,1.5)
        s.t(sx+sw_/2,syb+30,"50 µm",13,SUB,anchor="middle")
        yy=ys[0]+14
        for t_ in (notes[k][:2] if k==0 else notes[k]):
            s.t(sx+sw_+14,yy,t_,14,INK); yy+=19
        if k==0:
            yy=ys[3]+site_l+8
            for t_ in notes[0][3:]:
                s.t(sx+sw_+70,yy,t_,14,INK); yy+=19
        if k==0:
            pass
        H=max(H,0)
        last=syb+44
    s.h=int(last+20)
    # fix frames to final height
    s.p=[p.replace(f'height="{880.0:.1f}"',f'height="{s.h-20:.1f}"') for p in s.p]
    return s.save("9a_masks_report")

def box(s,x,y,w,h,title,body,col=BL,dash=None,tcol=INK):
    s.rect(x,y,w,h,"none",col,2,dash=dash,rx=8)
    s.t(x+14,y+27,title,19,tcol,"700")
    for i,l in enumerate(wrapw(body,w-28,16)): s.t(x+14,y+53+i*20,l,16,INK if col==BL else INK)

def surgery():
    BW,BH,GAP=385,108,28
    XS=[20+i*(BW+GAP) for i in range(4)]
    s=W(XS[3]+BW+20,0)
    steps=[("1 · Plan","Pre-operative imaging locates the hand area (assumed). Slot planned along the posterior bank of the central sulcus."),
    ("2 · Craniotomy","Opening of about 15 × 15 mm (layout estimate, still open); it has to take the two M1 Utah arrays and the S1 probe."),
    ("3 · Durotomy","The dura (0.4–1.2 MPa) is opened: it is too tough for a 50 µm shank to cross."),
    ("4 · Inspect","Under the microscope, pick avascular gaps. A shank that would hit a vessel stays disabled."),
    ("5 · Insert a comb","Stiffener carries the comb, 400 µm bare tip, 18–36 steps of 100–200 µm, angled toward area 3b."),
    ("6 · Check sites","Read each site's access resistance (voltage step at pulse onset ÷ current). Opens and shorts show now."),
    ("7 · Release","PEG dissolves in tissue fluid, the stiffener is withdrawn, the flexible shanks stay."),
    ("8 · Repeat","Eight combs in turn, then the M1 Utah arrays (pneumatic insertion, assumed)."),
    ("9 · Route and fix","Slack loop on each ribbon absorbs brain motion; ribbons fixed at a notch in the skull edge."),
    ("10 · Seat the package","Titanium package in the skull recess, coil flat on the skull beside it."),
    ("11 · Close","Dura, skull and scalp are closed over the backbones and the ribbon notch.")]
    ys=[20,20+BH+40,20+BH+40+BH+18+108+28]
    pos={}
    for i,(t,b) in enumerate(steps):
        r=0 if i<4 else (1 if i<8 else 2)
        c=i if r==0 else ((7-i) if r==1 else (i-8))
        pos[i]=(XS[c],ys[r])
        box(s,XS[c],ys[r],BW,BH,t,b,GR if i==7 else BL,dash="7 5" if i==7 else None)
    for i in range(10):
        x,y=pos[i];nx,ny=pos[i+1]
        if y==ny:
            if nx>x: s.line(x+BW+3,y+BH/2,nx-3,y+BH/2,LINE,1.8,arrow=True)
            else: s.line(x-3,y+BH/2,nx+BW+3,y+BH/2,LINE,1.8,arrow=True)
        else: s.line(x+BW/2,y+BH+3,nx+BW/2,ny-3,LINE,1.8,arrow=True)
    RH=108
    x5,y5=pos[4];x6,y6=pos[5]
    box(s,x5,y5+BH+18,BW,RH,"If a comb bleeds","Stop, retract the stiffener, wait. Stepwise insertion allows a stop at any step.",RD,"7 5",RD)
    box(s,x6,y6+BH+18,BW,RH,"If a comb fails","Cut at the backbone and leave it: 12.5 % of sites lost (32 of 256), about 0.06 % of the tissue block displaced.",RD,"7 5",RD)
    box(s,XS[3],ys[2],BW,BH,"No connector","Replacing the package means replacing the probe. To be decided with the electronics team.",RD,"7 5",RD)
    s.h=ys[2]+BH+20
    return s.save("9b_surgery_report")

masks(); surgery()
