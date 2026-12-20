import datetime
L=[]
def w(s): L.append(s)
def q(s): return '"'+s.replace('\\','\\\\').replace('"','\\"')+'"'

# ---------- devices ----------
consts = [  # id, name, value, (x,y)
 (0,"Bench octet (10.32.82.x)",1,(170,90)),
 (2,"Mode: 0=Off 1=AM 2=FM",1,(170,220)),
 (3,"Carrier freq (Hz)",1000000,(170,290)),
 (4,"Amplitude (mVpp)",1000,(170,360)),
 (5,"Mod freq (Hz)",10000,(170,430)),
 (6,"AM depth (%)",50,(170,500)),
 (7,"FM deviation (Hz)",50000,(170,570)),
]
CW,CH=200,30
host_expr = '"10.32.82." + asText(A)'
scpi_expr = ('"SOUR1:FUNC SIN;:SOUR1:FREQ " + asText(fc) + ";:SOUR1:VOLT " + asText(mv/1000) + ";:" + '
 '(mode==1 ? "SOUR1:AM:SOUR INT;:SOUR1:AM:INT:FUNC SIN;:SOUR1:AM:INT:FREQ " + asText(fm) + ";:SOUR1:AM:DEPT " + asText(depth) + ";:SOUR1:AM:STAT ON" : '
 '(mode==2 ? "SOUR1:FM:SOUR INT;:SOUR1:FM:INT:FUNC SIN;:SOUR1:FM:INT:FREQ " + asText(fm) + ";:SOUR1:FM:DEV " + asText(dev) + ";:SOUR1:FM:STAT ON" : '
 '"SOUR1:AM:STAT OFF;:SOUR1:FM:STAT OFF")) + ";:OUTP1 ON;*IDN?;:SYST:ERR?"')
scpi_in = ["mode","fc","mv","fm","depth","dev"]

geom = {}  # id -> (cx,cy,w,h)
for i,n,v,p in consts: geom[i]=(p[0],p[1],CW,CH)
geom[1]=(520,90,260,50)
geom[8]=(560,400,300,220)
geom[9]=(1000,400,264,186)
geom[10]=(1000,620,500,90)   # SCPI sent
geom[11]=(1360,400,300,140)  # reply

def outpt(i):
    cx,cy,ww,hh=geom[i]; return (cx+ww//2+3, cy)
def inpt(i,k,n):
    cx,cy,ww,hh=geom[i]; y=cy+int((k-(n+1)/2)*20); return (cx-ww//2-3, y)
def seqout(i):
    cx,cy,ww,hh=geom[i]; return (cx, cy+hh//2+3)
def seqin(i):
    cx,cy,ww,hh=geom[i]; return (cx, cy-hh//2-3)

conns=[]  # (src, sp, dst, dp, p0, p1)
conns.append(("D0:1","D1:1",outpt(0),inpt(1,1,1)))
for k,(cid) in enumerate([2,3,4,5,6,7],start=1):
    conns.append((f"D{cid}:1",f"D8:{k}",outpt(cid),inpt(8,k,6)))
conns.append(("D8:1","D9:1",outpt(8),inpt(9,1,1)))
conns.append(("D8:1","D10:1",outpt(8),inpt(10,1,1)))
conns.append(("D9:1","D11:1",outpt(9),inpt(11,1,1)))
conns.append(("D1:0","D8:0",seqout(1),seqin(8)))

def route(a,b,src):
    (x0,y0),(x1,y1)=a,b
    if src.endswith(":0"):  # sequence: down then across then down
        ym=(y0+y1)//2
        return [(x0,y0),(x0,ym),(x1,ym),(x1,y1)]
    if y0==y1: return [(x0,y0),(x1,y1)]
    xm=x0+15 if x1>x0+30 else x0+15
    return [(x0,y0),(xm,y0),(xm,y1),(x1,y1)]

# ---------- header ----------
w('(saveFormat "7.0")')
w('(date "%s ")' % datetime.datetime.now().strftime("%a %d/%b/%Y %H:%M:%S"))
w('(veerev "9.32.17704.1")'); w('(platform "PC")'); w('(execMode v6)'); w('(prefExecMode v9)')
w('(filterNAN 0)'); w('(workspaceStackingOrder M)'); w('(sysconfig)'); w('(SaveCF no)')
w('(device 0 ROOTCONTEXT'); w('(properties'); w('(variableName Main)'); w('(variableScope glob)')
w('(trigMode deg)'); w('(nextID 12)'); w('(popupTitleText "33600B AM-FM Explorer")'); w('(popupMoveable 1))')
w('(deviceList')

def constant(i,name,val):
    w(f'(device {i} CONSTANT'); w('(properties'); w(f'(name {q(name)})'); w('(variableScope cont)')
    w('(enableEditing 1))'); w('(interface'); w('(output 1'); w('(name "Int32")'); w('(lock name constraints)))')
    w('(implementation'); w('(value Int32'); w(f'(data  {val}))'); w('(initValue Int32'); w(f'(data  {val}))))')

def formula(i,name,expr,ins):
    w(f'(device {i} FORMULA'); w('(properties'); w(f'(name {q(name)})'); w('(variableScope cont)')
    w(f'(expr 1 {q(expr)}))'); w('(interface')
    for k,n in enumerate(ins,1):
        w(f'(input {k}'); w(f'(name {q(n)})'); w('(optional yes))')
    w('(output 1'); w('(name "Result")'); w('(tag "Result")'); w('(lock name constraints)'); w('(optional yes))))')

def textdisp(i,name):
    w(f'(device {i} TEXTDISPLAY'); w('(properties'); w(f'(name {q(name)})'); w('(variableScope cont))')
    w('(interface'); w('(input 1'); w('(name "Data"))))')

for i,n,v,p in consts:
    if i==0: constant(0,n,v); formula(1,"Instrument IP",host_expr,["A"])
    else: constant(i,n,v)
formula(8,"SCPI command string",scpi_expr,scpi_in)
w('(device 9 TOFROMSOCKET'); w('(properties'); w('(name "33600B (LAN socket 5025)")'); w('(variableScope cont)')
w('(transactions 3 "WRITE TEXT a EOL" "READ TEXT x STR" "EXECUTE CLOSE"))')
w('(interface'); w('(input 1'); w('(name "a")'); w('(optional yes))'); w('(output 1'); w('(name "x")'); w('(optional yes)))')
w('(implementation'); w('(attr iopath socket "connect" "10.32.82.1" 5025')
w('(readTerm "\\n")'); w('(fs " ")'); w('(eol "\\n")'); w('(multiField fullSyntax)'); w('(arrayFormat block)')
w('(timeout 5)'); w('(byteOrder 0))))')
textdisp(10,"SCPI sent to generator")
textdisp(11,"Generator reply (*IDN? ; error)")
w('(configuration')
for s,d,a,b in conns: w(f'(connect {s} {d})')
L[-1]+='))'
# ---------- carrier ----------
w('(contextCarrier'); w('(wndRestoredOrigin 2 2)'); w('(wndRestoredExtent 1452 633)'); w('(wndState max)')
w('(active detail)'); w('(detail'); w('(extent 1680 861)'); w('(anchorPt 0 0)'); w('(configuration')
for i in range(12):
    cx,cy,ww,hh=geom[i]
    w(f'(devCarrierFor {i}'); w('(active open)'); w('(icon)'); w('(open')
    if i in [c[0] for c in consts]: w(f'(extent {ww} {hh})'); w('(showFormat int))')
    else: w(f'(extent {ww} {hh}))')
    w(f'(pinCenter {cx} {cy}))')
for s,d,a,b in conns:
    pts=route(a,b,s)
    w(f'(connect {s} {d}'); w('(points %d %s))' % (len(pts)," ".join(f"{x} {y}" for x,y in pts)))
L[-1]+=')'
w('(stackingOrder 0 1 2 3 4 5 6 7 8 9 10 11))')
w('(numberFormats'); w('(realFormat standard)'); w('(realSigDigits 6)'); w('(realRadixSpec 4)'); w('(integerBase decimal))))')
open("../programs/am-fm-explorer/v1_basic.vee","w",newline="\r\n").write("\n".join(L)+"\n")
