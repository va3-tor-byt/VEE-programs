import datetime
L=[]
def w(s): L.append(s)
def q(s): return '"'+s.replace('\\','\\\\').replace('"','\\"')+'"'

rtf=(r"{\rtf1\ansi\deff0{\fonttbl{\f0\fswiss Arial;}}{\colortbl ;\red0\green0\blue160;\red0\green0\blue0;\red200\green0\blue0;}"
 r"\pard\qc\cf1\b\fs32 33600B AM / FM Explorer\par\cf2\fs20 Seneca College - Communications Lab\b0\par\pard\par"
 r"\fs20 This program sets the Keysight 33600B waveform generator to a sine carrier with \cf1\b AM\cf2\b0  or \cf1\b FM\cf2\b0  modulation over the lab LAN. "
 r"View the result on the scope and signal analyzer. The plot on the right shows the expected time-domain waveform.\par\par"
 r"\b Instructions:\b0\par"
 r"1) Enter your bench number (last part of the IP address, 10.32.82.\b x\b0 ).\par"
 r"2) Choose the modulation and set the sliders.\par"
 r"3) Press \b Run\b0  to update the plot and send the settings to the generator.\par"
 r"4) Check the reply box: you should see the generator ID and +0, No error.\par\par"
 r"\cf3\i Note: if the carrier is much faster than the modulating signal, the plot uses a slower carrier so the envelope stays visible.\i0\cf2\par}")

# id: (type, name)
D={}
# ---- signal / scpi expressions (units: kHz, ms, Vpp, %) ----
T='ramp(2048,0,2/fm)'
FCD='(fc/fm > 25 ? 25*fm : fc)'
sig=(f'vpp/2*( (mode==0)*sin(2*PI*{FCD}*{T}) '
     f'+ (mode==1)*(1+depth/100*sin(2*PI*fm*{T}))*sin(2*PI*{FCD}*{T})/(1+depth/100) '
     f'+ (mode==2)*sin(2*PI*{FCD}*{T} - dev/fm*cos(2*PI*fm*{T})) )')
scpi=('"SOUR1:FUNC SIN;:SOUR1:FREQ " + asText(fc*1000) + ";:SOUR1:VOLT " + asText(vpp) + ";:" + '
 '(mode==1 ? "SOUR1:AM:SOUR INT;:SOUR1:AM:INT:FUNC SIN;:SOUR1:AM:INT:FREQ " + asText(fm*1000) + ";:SOUR1:AM:DEPT " + asText(depth) + ";:SOUR1:AM:STAT ON" : '
 '(mode==2 ? "SOUR1:FM:SOUR INT;:SOUR1:FM:INT:FUNC SIN;:SOUR1:FM:INT:FREQ " + asText(fm*1000) + ";:SOUR1:FM:DEV " + asText(dev*1000) + ";:SOUR1:FM:STAT ON" : '
 '"SOUR1:AM:STAT OFF;:SOUR1:FM:STAT OFF")) + ";:OUTP1 ON;*IDN?;:SYST:ERR?"')
INS=["mode","fc","vpp","fm","depth","dev"]

w('(saveFormat "7.0")')
w('(date "%s ")' % datetime.datetime.now().strftime("%a %d/%b/%Y %H:%M:%S"))
for s in ['(veerev "9.32.17704.1")','(platform "PC")','(execMode v6)','(prefExecMode v9)','(filterNAN 0)',
          '(workspaceStackingOrder M)','(sysconfig)','(SaveCF no)','(device 0 ROOTCONTEXT','(properties',
          '(variableName Main)','(variableScope glob)','(trigMode deg)','(nextID 15)',
          '(popupTitleText "33600B AM-FM Explorer")','(popupMoveable 1)','(deleteGlobals 0))','(deviceList']: w(s)

def note(i):
    w(f'(device {i} NOTE'); w('(properties'); w('(variableScope cont)'); w('(text2 1'); w(q(rtf)); w(')))')
def iconst(i,name,val):
    w(f'(device {i} CONSTANT'); w('(properties'); w(f'(name {q(name)})'); w('(variableScope cont)'); w('(enableEditing 1))')
    w('(interface'); w('(output 1'); w('(name "Int32")'); w('(lock name constraints)))')
    w('(implementation'); w('(value Int32'); w(f'(data  {val}))'); w('(initValue Int32'); w(f'(data  {val}))))')
def formula(i,name,expr,ins):
    w(f'(device {i} FORMULA'); w('(properties'); w(f'(name {q(name)})'); w('(variableScope cont)'); w(f'(expr 1 {q(expr)}))')
    w('(interface')
    for k,n in enumerate(ins,1): w(f'(input {k}'); w(f'(name {q(n)})'); w('(optional yes))')
    w('(output 1'); w('(name "Result")'); w('(tag "Result")'); w('(lock name constraints)'); w('(optional yes))))')
def enum(i,name,items,sel):
    w(f'(device {i} ENUMCONSTANT'); w('(properties'); w(f'(name {q(name)})'); w('(variableScope cont)'); w('(enableEditing 1))')
    w('(interface'); w('(output 1'); w('(name "Enum")'); w('(lock name constraints))')
    w('(output 2'); w('(name "Ordinal")'); w('(lock name constraints)))')
    w('(implementation'); w('(value Enum'); w('(values')
    for k,it in enumerate(items): w(f'({q(it)} {k})' + (')' if k==len(items)-1 else ''))
    w(f'(data  {q(sel)}))'); w('(initValue Text'); w(f'(data  {q(sel)}))))')
def slider(i,name,lo,hi,det,val):
    w(f'(device {i} SLIDER'); w('(properties'); w(f'(name {q(name)})'); w('(variableScope cont)'); w('(enableEditing 1)')
    w(f'(range {lo} {hi})'); w(f'(detents {det}))'); w('(interface'); w('(output 1'); w('(name "Real64")'); w('(lock name constraints)))')
    w('(implementation'); w('(value Real64'); w(f'(data  {val}))'); w('(initValue Real'); w(f'(data  {val}))))')
def yplot(i,name):
    w(f'(device {i} YPLOT'); w('(properties'); w(f'(name {q(name)})'); w('(variableScope cont))')
    w('(interface'); w('(input 1'); w('(name "Trace1")'); w('(lock constraints)))')
    w('(implementation'); w('(tracePin 1)'); w('(graphMode rectangular)'); w('(autoAutoX)'); w('(autoAutoY)))')
def tdisp(i,name):
    w(f'(device {i} TEXTDISPLAY'); w('(properties'); w(f'(name {q(name)})'); w('(variableScope cont))')
    w('(interface'); w('(input 1'); w('(name "Data"))))')

note(0)
iconst(1,"Bench # (10.32.82.x)",1)
formula(2,"Instrument IP",'"10.32.82." + asText(A)',["A"])
enum(3,"Modulation",["Off (CW)","AM","FM"],"AM")
slider(4,"Carrier (kHz)",10,2000,10,1000)
slider(5,"Amplitude (Vpp)",0.1,5,0.1,1)
slider(6,"Mod freq (kHz)",0.1,20,0.1,10)
slider(7,"AM depth (%)",0,100,1,50)
slider(8,"FM dev (kHz)",0,200,1,50)
formula(9,"Expected waveform",sig,INS)
yplot(10,"Expected time-domain waveform (2 modulation cycles)")
formula(11,"SCPI command string",scpi,INS)
w('(device 12 TOFROMSOCKET'); w('(properties'); w('(name "33600B (LAN socket 5025)")'); w('(variableScope cont)')
w('(transactions 3 "WRITE TEXT a EOL" "READ TEXT x STR" "EXECUTE CLOSE"))')
w('(interface'); w('(input 1'); w('(name "a")'); w('(optional yes))')
w('(input 2'); w('(type control)'); w('(name "Host Name")'); w('(tag "Host Name")'); w('(requires'); w('(datatype Text)'); w('(shape "Scalar"))')
w('(lock name constraints)'); w('(optional yes))'); w('(output 1'); w('(name "x")'); w('(optional yes)))')
w('(implementation'); w('(attr iopath socket "connect" "10.32.82.1" 5025'); w('(readTerm "\\n")'); w('(fs " ")'); w('(eol "\\n")')
w('(multiField fullSyntax)'); w('(arrayFormat block)'); w('(timeout 5)'); w('(byteOrder 0))))')
tdisp(13,"Generator reply (ID ; error)")
tdisp(14,"SCPI sent")

conns=[("D1:1","D2:1"),("D2:1","D12:2"),("D2:0","D9:0"),("D10:0","D11:0")]
for k,src in enumerate(["D3:2","D4:1","D5:1","D6:1","D7:1","D8:1"],1):
    conns+= [(src,f"D9:{k}"),(src,f"D11:{k}")]
conns+=[("D9:1","D10:1"),("D11:1","D12:1"),("D11:1","D14:1"),("D12:1","D13:1")]
w('(configuration')
for s,d in conns: w(f'(connect {s} {d})')
L[-1]+=')'
w('(ShowOnExecPanel))')

# ---- panel layout: id -> (x,y,w,h, extra lines, titled)
SL=['(layout vertical)','(fastmode off)','(extratics)']
PLOT=['(displayMode 47)','(graphType cartesian)','(gridType grid)','(scale 0','(name "Volts")','(domainName "Sample")',
      '(Yspacing 1)','(Xspacing 2)','(scaleColor "Dark Gray")','(show 1)','(range -2.5 2.5 4 linear))',
      '(domain 0 2048 4 linear)','(trace 0 onScale 0','(name "Trace1")','(traceColor "Yellow")','(lineType 12)',
      '(pointType 0))','(markerColor "White")']
P={0:(10,10,600,330,['(editing disabled)'],False),
   1:(10,350,170,50,['(showFormat int)'],True),
   3:(10,410,170,100,['(format buttons)'],True),
   13:(200,350,410,70,[],True),
   14:(200,430,410,140,[],True),
   10:(630,10,660,380,PLOT,True),
   4:(630,400,125,250,SL,True),
   5:(762,400,125,250,SL,True),
   6:(894,400,125,250,SL,True),
   7:(1026,400,125,250,SL,True),
   8:(1158,400,125,250,SL,True)}
order=[0,1,3,4,5,6,7,8,13,14,10]
w('(contextCarrier'); w('(wndOrigin 2 2)'); w('(wndState max)'); w('(active panel)')
w('(panel'); w('(extent 1300 670)'); w('(drawGrid "off")')
for pid,i in enumerate(order,1):
    x,y,ww,hh,extra,titled=P[i]
    w(f'(widget {i} detail'); w(f'(relativeOrigin {x} {y})'); w(f'(PID {pid})')
    if not titled: w('(title off)')
    w(f'(tabIndex {pid-1})'); w('(borderStyle flat)'); w(f'(extent {ww} {hh})')
    for e in extra: w(e)
    L[-1]+=')'
L[-1]+=')'
# ---- detail view ----
G={0:(330,180,600,330),1:(110,420,170,50),2:(380,420,220,50),3:(110,520,170,100),
   4:(110,640,140,60),5:(110,710,140,60),6:(110,780,140,60),7:(110,850,140,60),8:(110,920,140,60),
   9:(600,620,300,120),10:(1000,620,300,250),11:(600,820,300,160),12:(1000,960,264,186),
   13:(1380,960,300,80),14:(1000,1150,500,90)}
def opn(i):
    x,y,ww,hh=G[i]
    ex={0:['(editing disabled)'],1:['(showFormat int)'],3:['(format buttons)'],10:PLOT}.get(i,SL if i in (4,5,6,7,8) else [])
    if i in (4,5,6,7,8): ex=[]  # sliders shown compact in detail
    return ex
w('(detail'); w('(extent 1700 1250)'); w('(anchorPt 0 0)'); w('(configuration')
for i in range(15):
    x,y,ww,hh=G[i]
    w(f'(devCarrierFor {i}'); w('(active open)'); w('(icon)'); w('(open'); w(f'(extent {ww} {hh})')
    for e in opn(i): w(e)
    L[-1]+=')'
    if i in (2,9,11,12): w('(terminals on)')
    w(f'(pinCenter {x} {y}))')
def outp(i): x,y,ww,hh=G[i]; return (x+ww//2+3,y)
def inp(i,k,n): x,y,ww,hh=G[i]; return (x-ww//2-3,y+int((k-(n+1)/2)*20))
def sq(i,o): x,y,ww,hh=G[i]; return (x,y+hh//2+3) if o else (x,y-hh//2-3)
for s,d in conns:
    si,sp=int(s[1:].split(':')[0]),int(s.split(':')[1]); di,dp=int(d[1:].split(':')[0]),int(d.split(':')[1])
    if sp==0: a,b=sq(si,1),sq(di,0); m=(a[1]+b[1])//2; pts=[a,(a[0],m),(b[0],m),b]
    else:
        n={9:6,11:6,12:2}.get(di,1); a=outp(si); b=inp(di,dp,n); xm=a[0]+15; pts=[a,(xm,a[1]),(xm,b[1]),b]
    w(f'(connect {s} {d}'); w('(points %d %s))'%(len(pts),' '.join(f'{p[0]} {p[1]}' for p in pts)))
L[-1]+=')'
w('(stackingOrder '+' '.join(map(str,range(15)))+'))')
w('(numberFormats'); w('(realFormat standard)'); w('(realSigDigits 8)'); w('(realRadixSpec 4)'); w('(integerBase decimal))))')
open("../programs/am-fm-explorer/v2_panel.vee","w",newline="\r\n").write("\n".join(L)+"\n")
