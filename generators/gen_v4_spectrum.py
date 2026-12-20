import datetime
L=[]; w=L.append
def q(s): return '"'+s.replace('\\','\\\\').replace('"','\\"')+'"'
def close(n=1): L[-1]+=')'*n

rtf=(r"{\rtf1\ansi\deff0{\fonttbl{\f0\fswiss Arial;}}{\colortbl ;\red0\green0\blue160;\red0\green0\blue0;\red200\green0\blue0;\red0\green120\blue0;}"
 r"\pard\qc\cf1\b\fs30 33600B AM / FM Explorer\par \cf2\fs18 Seneca College - Communications Lab\b0\par \pard\fs18\par "
 r"Set a sine carrier with \cf1\b AM\cf2\b0  or \cf1\b FM\cf2\b0 , predict the result, then confirm it on the scope and signal analyzer.\par \par "
 r"\b 1.\b0  Enter your bench number when asked (10.32.82.\b x\b0 ).\par "
 r"\b 2.\b0  Pick the modulation and move the sliders - plots and predictions update live.\par "
 r"\b 3.\b0  Press \cf4\b Transfer\cf2\b0  to send the settings to the generator.\par "
 r"\b 4.\b0  Compare the analyzer and scope with the predictions.  \cf3\b Quit\cf2\b0  when done.\par }")

T='ramp(2048,0,2/fm)'; FCD='(fc/fm > 25 ? 25*fm : fc)'
WAVE=(f'vpp/2*( (mode==0)*sin(2*PI*{FCD}*{T}) + (mode==1)*(1+depth/100*sin(2*PI*fm*{T}))*sin(2*PI*{FCD}*{T})/(1+depth/100) '
      f'+ (mode==2)*sin(2*PI*{FCD}*{T} - dev/fm*cos(2*PI*fm*{T})) )')
INFO=('(mode==1 ? "AM:  sidebands at fc +/- " + asText(fm) + " kHz,  level " + (depth > 0 ? asText(floor(200*log10(depth/200)+0.5)/10) + " dBc" : "none") + ",  BW = " + asText(2*fm) + " kHz" : '
      '(mode==2 ? "FM:  beta = " + asText(floor(100*dev/fm+0.5)/100) + ",  Carson BW = 2(dev + fm) = " + asText(2*(dev+fm)) + " kHz" : '
      '"CW:  single spectral line at " + asText(fc) + " kHz"))')
SCPI=('"SOUR1:FUNC SIN;:SOUR1:FREQ " + asText(fc*1000) + ";:SOUR1:VOLT " + asText(vpp) + ";:" + '
 '(mode==1 ? "SOUR1:AM:SOUR INT;:SOUR1:AM:INT:FUNC SIN;:SOUR1:AM:INT:FREQ " + asText(fm*1000) + ";:SOUR1:AM:DEPT " + asText(depth) + ";:SOUR1:AM:STAT ON" : '
 '(mode==2 ? "SOUR1:FM:SOUR INT;:SOUR1:FM:INT:FUNC SIN;:SOUR1:FM:INT:FREQ " + asText(fm*1000) + ";:SOUR1:FM:DEV " + asText(dev*1000) + ";:SOUR1:FM:STAT ON" : '
 '"SOUR1:AM:STAT OFF;:SOUR1:FM:STAT OFF")) + ";:OUTP1 ON;*IDN?;:SYST:ERR?"')
U='ramp(8192,0,16*8191/8192)'
SIG=(f'(mode==0)*sin(2*PI*100*{U}) + (mode==1)*(1+depth/100*sin(2*PI*{U}))*sin(2*PI*100*{U}) + (mode==2)*sin(2*PI*100*{U} - dev/fm*cos(2*PI*{U}))')
SPEC=f'20*log10(mag(fft({SIG}))/4096 + 0.0001)'
SLICE='A[1280:1920]'
DBM='floor(10*10*log10((vpp/2/sqrt(2))^2/50*1000)+0.5)/10'
INFO=('(mode==1 ? "m = " + asText(depth/100) + ",  sidebands " + (depth > 0 ? asText(floor(200*log10(depth/200)+0.5)/10) + " dBc" : "none") + ",  BW = 2fm = " + asText(2*fm) + " kHz" : '
      '(mode==2 ? "beta = dev/fm = " + asText(floor(100*dev/fm+0.5)/100) + ",  Carson BW = 2(dev+fm) = " + asText(2*(dev+fm)) + " kHz" : '
      '"Unmodulated carrier,  power = " + asText('+DBM+') + " dBm into 50 ohm"))')
LOOK=('(mode==1 ? "Carrier " + asText(fc) + " kHz,  sidebands at " + asText(fc-fm) + " and " + asText(fc+fm) + " kHz" : '
      '(mode==2 ? "Lines every " + asText(fm) + " kHz around " + asText(fc) + " kHz,  constant envelope" : '
      '"One line at " + asText(fc) + " kHz,  about " + asText('+DBM+') + " dBm"))')
IPX='(strLen(A) > 3 ? A : "10.32.82." + A)'
INS=["mode","fc","vpp","fm","depth","dev"]
GV="StationIP"

dev={}  # id -> kind
def props(i,kind,name=None,extra=()):
    w(f'(device {i} {kind}'); w('(properties')
    if name is not None: w(f'(name {q(name)})')
    w('(variableScope cont)')
    for e in extra: w(e)
    close()
def note(i):
    dev[i]='note'; w(f'(device {i} NOTE'); w('(properties'); w('(variableScope cont)'); w('(text2 1'); w(q(rtf)); w(')))')
def toggle(i,name):
    dev[i]='toggle'; props(i,'TOGGLE25',name,['(enableEditing 1)'])
    w('(interface'); w('(input 1'); w('(type control)'); w('(name "Reset")'); w('(tag "Reset")'); w('(lock name constraints)'); w('(optional yes))')
    w('(output 1'); w('(name "Toggle")'); w('(lock name constraints)))')
    w('(implementation'); w('(value Int32'); w('(data  0))'); w('(initValue Int32'); w('(data  0))))')
def ifte(i,cond):
    dev[i]='if'; props(i,'IFTHENELSE',None,[f'(cases 1 {q(cond)})'])
    w('(interface'); w('(input 1'); w('(name "A")'); w('(optional yes))')
    w('(output 1'); w('(name "Then")'); w('(lock name constraints))'); w('(output 2'); w('(name "Else")'); w('(lock name constraints))))')
def loop(i):
    dev[i]='loop'; props(i,'REPEATUNTILBREAK'); w('(interface'); w('(output 1'); w('(name "Continuous")'); w('(lock name constraints))))')
def brk(i):
    dev[i]='break'; w(f'(device {i} BREAK'); w('(properties'); w('(variableScope cont)))')
def delay(i,s):
    dev[i]='delay'; props(i,'DELAY',None,[f'(delay {s})']); w('(interface'); w('(output 1'); w('(name "Done"))))')
def dlg(i,prompt):
    dev[i]='dlg'; props(i,'INPUTDLG',None,[f'(prompt {q(prompt)})','(valueConstraint "strLen(value)>0")','(vErrorMessage "Please enter your bench number.")'])
    w('(interface'); w('(output 1'); w('(name "Value")'); w('(lock name constraints))'); w('(output 2'); w('(name "Cancel")'); w('(lock name constraints)))')
    w('(implementation'); w('(inputType "text")))')
def formula(i,name,expr,ins):
    dev[i]='formula'; props(i,'FORMULA',name,[f'(expr 1 {q(expr)})'])
    w('(interface')
    for k,n in enumerate(ins,1): w(f'(input {k}'); w(f'(name {q(n)})'); w('(optional yes))')
    w('(output 1'); w('(name "Result")'); w('(tag "Result")'); w('(lock name constraints)'); w('(optional yes))))')
def setvar(i):
    dev[i]='setvar'; props(i,'TOGLOBAL',None,[f'(globalName "{GV}")'])
    w('(interface'); w('(input 1'); w('(name "Data")'); w('(tag "Data")'); w('(lock name))))')
def getvar(i):
    dev[i]='getvar'; props(i,'FROMGLOBAL',None,[f'(globalName "{GV}")'])
    w('(interface'); w('(output 1'); w('(name "Data")'); w('(tag "Data")'); w('(lock name constraints))))')
def tdisp(i,name):
    dev[i]='text'; props(i,'TEXTDISPLAY',name); w('(interface'); w('(input 1'); w('(name "Data"))))')
def enum(i,name,items,sel):
    dev[i]='enum'; props(i,'ENUMCONSTANT',name,['(enableEditing 1)'])
    w('(interface'); w('(output 1'); w('(name "Enum")'); w('(lock name constraints))'); w('(output 2'); w('(name "Ordinal")'); w('(lock name constraints)))')
    w('(implementation'); w('(value Enum'); w('(values')
    for k,it in enumerate(items): w(f'({q(it)} {k})'+(')' if k==len(items)-1 else ''))
    w(f'(data  {q(sel)}))'); w('(initValue Text'); w(f'(data  {q(sel)}))))')
def slider(i,name,lo,hi,det,val):
    dev[i]='slider'; props(i,'SLIDER',name,['(enableEditing 1)',f'(range {lo} {hi})',f'(detents {det})'])
    w('(interface'); w('(output 1'); w('(name "Real64")'); w('(lock name constraints)))')
    w('(implementation'); w('(value Real64'); w(f'(data  {val}))'); w('(initValue Real'); w(f'(data  {val}))))')
def yplot(i,name):
    dev[i]='plot'; props(i,'YPLOT',name); w('(interface'); w('(input 1'); w('(name "Trace1")'); w('(lock constraints)))')
    w('(implementation'); w('(tracePin 1)'); w('(graphMode rectangular)'); w('(autoAutoX)'); w('(autoAutoY)))')
def socket(i):
    dev[i]='socket'; props(i,'TOFROMSOCKET','33600B (LAN socket 5025)',['(transactions 3 "WRITE TEXT a EOL" "READ TEXT x STR" "EXECUTE CLOSE")'])
    w('(interface'); w('(input 1'); w('(name "a")'); w('(optional yes))')
    w('(input 2'); w('(type control)'); w('(name "Host Name")'); w('(tag "Host Name")'); w('(requires'); w('(datatype Text)'); w('(shape "Scalar"))')
    w('(lock name constraints)'); w('(optional yes))'); w('(output 1'); w('(name "x")'); w('(optional yes)))')
    w('(implementation'); w('(attr iopath socket "connect" "10.32.82.1" 5025'); w('(readTerm "\\n")'); w('(fs " ")'); w('(eol "\\n")')
    w('(multiField fullSyntax)'); w('(arrayFormat block)'); w('(timeout 5)'); w('(byteOrder 0))))')

N=38
for s in ['(saveFormat "7.0")','(date "%s ")'%datetime.datetime.now().strftime("%a %d/%b/%Y %H:%M:%S"),'(veerev "9.32.17704.1")',
 '(platform "PC")','(execMode v6)','(prefExecMode v9)','(filterNAN 0)','(workspaceStackingOrder M)','(sysconfig)','(SaveCF no)',
 '(device 0 ROOTCONTEXT','(properties','(variableName Main)','(variableScope glob)','(trigMode deg)',f'(nextID {N})',
 '(popupTitleText "33600B AM-FM Explorer")','(popupMoveable 1)','(deleteGlobals 0))','(deviceList']: w(s)

note(0)
toggle(1,"Select Station"); toggle(2,"Transfer"); toggle(3,"Quit")
ifte(4,"A==1"); ifte(5,"A==1"); ifte(6,"A==1")
loop(7); brk(8); delay(9,0.25)
dlg(10,"Enter your bench number (10.32.82.x):"); formula(11,"Station IP (start)",IPX,["A"]); setvar(12)
dlg(13,"Enter your bench number (10.32.82.x):"); formula(14,"Station IP (select)",IPX,["A"]); setvar(15)
getvar(16); getvar(17); tdisp(18,"Station (generator IP)")
enum(19,"Modulation",["Off (CW)","AM","FM"],"AM")
slider(20,"Carrier kHz",10,2000,10,1000); slider(21,"Ampl. Vpp",0.1,5,0.1,1); slider(22,"Mod kHz",0.1,20,0.1,10)
slider(23,"AM depth %",0,100,1,50); slider(24,"FM dev kHz",0,200,1,50)
formula(25,"Expected waveform",WAVE,INS); yplot(26,"Expected time-domain waveform (2 modulation cycles)")
formula(27,"Theory",INFO,INS); tdisp(28,"Theory")
formula(29,"SCPI command string",SCPI,INS); socket(30); tdisp(31,"Generator reply (ID ; error)"); tdisp(32,"SCPI sent")
formula(33,"Spectrum (dB)",SPEC,INS); formula(34,"Around carrier",SLICE,["A"]); yplot(35,"Expected spectrum (dBc): carrier at centre, lines every fm")
formula(36,"What to look for",LOOK,INS); tdisp(37,"What to look for on the analyzer")

assert list(dev)==sorted(dev), 'devices must be emitted in id order (connects use position)'
C=[("D10:1","D11:1"),("D11:1","D12:1"),("D12:0","D7:0")]
for t in [1,2,3,19,20,21,22,23,24,17,9]: C.append(("D7:1",f"D{t}:0"))
for t,f in [(1,4),(2,5),(3,6)]: C+= [(f"D{t}:1",f"D{f}:1"),(f"D{t}:1",f"D{t}:1")]
C+=[("D4:1","D13:0"),("D13:1","D14:1"),("D14:1","D15:1"),("D6:1","D8:0"),
    ("D5:1","D16:0"),("D16:1","D30:2"),("D16:0","D29:0"),("D17:1","D18:1")]
for k,src in enumerate(["D19:2","D20:1","D21:1","D22:1","D23:1","D24:1"],1):
    for f in (25,27,29,33,36): C.append((src,f"D{f}:{k}"))
C+=[("D25:1","D26:1"),("D27:1","D28:1"),("D29:1","D30:1"),("D29:1","D32:1"),("D30:1","D31:1"),("D33:1","D34:1"),("D34:1","D35:1"),("D36:1","D37:1")]
w('(configuration')
for s,d in C: w(f'(connect {s} {d})')
close(); w('(ShowOnExecPanel))')

PLOT2=['(displayMode 47)','(graphType cartesian)','(gridType grid)','(scale 0','(name "dBc")','(domainName "fc - 20fm  ...  fc  ...  fc + 20fm")',
 '(Yspacing 1)','(Xspacing 2)','(scaleColor "Dark Gray")','(show 1)','(range -80 5 4 linear))','(domain 0 640 4 linear)',
 '(trace 0 onScale 0','(name "Trace1")','(traceColor "Yellow")','(lineType 12)','(pointType 0))','(markerColor "White")']
PLOT=['(displayMode 47)','(graphType cartesian)','(gridType grid)','(scale 0','(name "Volts")','(domainName "Sample")',
 '(Yspacing 1)','(Xspacing 2)','(scaleColor "Dark Gray")','(show 1)','(range -2.5 2.5 4 linear))','(domain 0 2048 4 linear)',
 '(trace 0 onScale 0','(name "Trace1")','(traceColor "Yellow")','(lineType 12)','(pointType 0))','(markerColor "White")']
SL=['(layout vertical)','(fastmode off)','(extratics)']
TG=['(scaled off)','(format button)']
HB='(titleBg "Light Blue Gray")'
# panel: id -> x,y,w,h,title?,extra
P={0:(10,10,420,190,False,['(editing disabled)']),
   1:(10,208,135,32,False,TG),2:(152,208,135,32,False,TG),3:(295,208,135,32,False,TG),
   18:(10,272,200,32,True,[HB]),19:(220,272,210,78,True,[HB,'(format buttons)']),
   37:(10,382,420,30,True,[HB]),28:(10,448,420,30,True,[HB]),
   26:(440,32,456,150,True,[HB]+PLOT),35:(440,212,456,170,True,[HB]+PLOT2),
   31:(440,414,456,28,True,[HB]),32:(440,470,456,28,True,[HB])}
for k,i in enumerate([20,21,22,23,24]): P[i]=(10+k*179,525,172,165,True,[HB]+SL)
order=[0,1,2,3,18,19,37,28,20,21,22,23,24,26,35,31,32]
w('(contextCarrier'); w('(wndOrigin 0 0)'); w('(wndState res)'); w('(active panel)')
w('(panel'); w('(extent 906 696)'); w('(drawGrid "off")')
for pid,i in enumerate(order,1):
    x,y,ww,hh,tt,ex=P[i]
    w(f'(widget {i} detail'); w(f'(relativeOrigin {x} {y})'); w(f'(PID {pid})'); w('(title on)' if tt else '(title off)')
    for e in ex:
        if e.startswith('(titleBg'): w(e)
    w(f'(tabIndex {pid-1})'); w('(borderStyle flat)' if dev[i]!='toggle' else '(borderStyle none)'); w(f'(extent {ww} {hh})')
    for e in ex:
        if not e.startswith('(titleBg'): w(e)
    close()
close()
# detail view grid
G={}
cols={ 0:[0], 1:[1,2,3,19,20,21,22,23,24], 2:[4,5,6,17,10], 3:[13,16,8,11,9], 4:[14,12,7,15,18],
       5:[25,27,29,33,36], 6:[26,28,30,32,34], 7:[31,35,37]}
SZ={'note':(430,255),'toggle':(110,30),'if':(116,51),'loop':(68,51),'break':(36,15),'delay':(71,31),'dlg':(252,107),
    'formula':(300,110),'setvar':(73,51),'getvar':(73,51),'text':(300,70),'enum':(150,100),'slider':(140,60),'plot':(320,250),'socket':(264,186)}
xs=[250,250,600,950,1300,1700,2150,2550]
for c,ids in cols.items():
    y=40 if c else 160
    for i in ids:
        ww,hh=SZ[dev[i]]; x=xs[c] if c else 240
        if c==1: x=650
        G[i]=(x,y+hh//2,ww,hh); y+=hh+45
# move column1 (controls) to x=650? keep note at left; shift columns right of note
for i in cols[1]: G[i]=(560,G[i][1],*G[i][2:])
for c in range(2,8):
    for i in cols[c]: G[i]=(xs[c]+300,G[i][1],*G[i][2:])
w('(detail'); w('(extent 2900 1300)'); w('(anchorPt 0 0)'); w('(configuration')
ICON={'loop':'loop.icn'}
for i in range(N):
    x,y,ww,hh=G[i]; k=dev[i]
    w(f'(devCarrierFor {i}')
    if k in ('loop','break'):
        w('(active icon)'); w('(icon'); w(f'(extent {ww} {hh})'+('' if k!='loop' else '')); 
        if k=='loop': w('(iconImage "loop.icn"))')
        else: close()
        w('(open)'); w('(terminals on)')
    else:
        w('(active open)'); w('(icon)'); w('(open'); w(f'(extent {ww} {hh})')
        ex={'note':['(editing disabled)'],'toggle':TG,'enum':['(format buttons)'],'slider':['(layout vertical)','(fastmode off)'],'plot':(PLOT2 if i==35 else PLOT)}.get(k,[])
        for e in ex: w(e)
        close()
        if k=='toggle': w('(title off)')
        if k in ('formula','if','dlg','setvar','getvar','socket','toggle'): w('(terminals on)')
    w(f'(pinCenter {x} {y}))')
NIN={'formula':6,'socket':2,'toggle':1}
def pin(i,p,out):
    x,y,ww,hh=G[i]
    if p==0: return (x,y+hh//2+3) if out else (x,y-hh//2-3)
    if out:
        n=2 if dev[i] in ('if','enum','dlg') else 1; return (x+ww//2+3,y+int((p-(n+1)/2)*20))
    n=NIN.get(dev[i],1)
    if dev[i]=='formula' and i in (11,14,34): n=1
    return (x-ww//2-3,y+int((p-(n+1)/2)*20))
for s,d in C:
    si,sp=map(int,s[1:].split(':')); di,dp=map(int,d[1:].split(':'))
    a=pin(si,sp,True); b=pin(di,dp,False)
    if si==di: pts=[a,(a[0]+15,a[1]),(a[0]+15,a[1]-hh),(b[0]-15,a[1]-hh),(b[0]-15,b[1]),b]; hh=G[si][3]; pts=[a,(a[0]+15,a[1]),(a[0]+15,a[1]-G[si][3]),(b[0]-15,a[1]-G[si][3]),(b[0]-15,b[1]),b]
    else:
        xm=a[0]+15; pts=[a,(xm,a[1]),(xm,b[1]),b]
    w(f'(connect {s} {d}'); w('(points %d %s))'%(len(pts),' '.join(f'{p[0]} {p[1]}' for p in pts)))
close()
w('(stackingOrder '+' '.join(map(str,range(N)))+'))')
w('(numberFormats'); w('(realFormat standard)'); w('(realSigDigits 8)'); w('(realRadixSpec 4)'); w('(integerBase decimal))))')
open("../programs/am-fm-explorer/v4_spectrum.vee","w",newline="\r\n").write("\n".join(L)+"\n")
