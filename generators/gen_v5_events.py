"""AM/FM Explorer v5: event-driven panel (OK buttons + Until Break + Next, auto-execute sliders)."""
import datetime
L=[]; w=L.append
def q(s): return '"'+s.replace('\\','\\\\').replace('"','\\"')+'"'
def close(n=1): L[-1]+=')'*n

rtf=(r"{\rtf1\ansi\deff0{\fonttbl{\f0\fswiss Arial;}}{\colortbl ;\red0\green0\blue160;\red0\green0\blue0;\red200\green0\blue0;\red0\green120\blue0;}"
 r"\pard\fs18 Set a sine carrier with \cf1\b AM\cf2\b0  or \cf1\b FM\cf2\b0 , predict what you will see, then confirm it on the scope and signal analyzer.\par \par "
 r"\b 1.\b0  Enter your bench number when asked (10.32.82.\b x\b0 ). \cf4\b Select Station\cf2\b0  changes it.\par "
 r"\b 2.\b0  Pick the modulation and move the sliders - plots and predictions update live.\par "
 r"\b 3.\b0  Press \cf4\b Transfer\cf2\b0  to send the settings to the generator.\par "
 r"\b 4.\b0  Compare the instruments with the predictions. \cf3\b Quit\cf2\b0  when done.\par }")

# ---------- expressions (units: kHz, ms, Vpp, %) — only functions confirmed in Keysight examples ----------
T='ramp(2048,0,2/fm)'; FCD='(fc/fm > 25 ? 25*fm : fc)'
WAVE=(f'vpp/2*( (mode==0)*sin(2*PI*{FCD}*{T}) + (mode==1)*(1+depth/100*sin(2*PI*fm*{T}))*sin(2*PI*{FCD}*{T})/(1+depth/100) '
      f'+ (mode==2)*sin(2*PI*{FCD}*{T} - dev/fm*cos(2*PI*fm*{T})) )')
U='ramp(8192,0,16*8191/8192)'
SIG=(f'(mode==0)*sin(2*PI*100*{U}) + (mode==1)*(1+depth/100*sin(2*PI*{U}))*sin(2*PI*100*{U}) '
     f'+ (mode==2)*sin(2*PI*100*{U} - dev/fm*cos(2*PI*{U}))')
SPEC=f'20*log(mag(fft({SIG}))/4096 + 0.0001)/log(10)'
SLICE='A[1280:1920]'
def r1(x):  # round to 0.1, any sign, using intPart only
    return f'((({x}) >= 0 ? 1 : -1)*intPart(abs(10*({x}))+0.5)/10)'
DBM=r1('10*log(vpp*vpp/8/50*1000)/log(10)')
DBC=r1('20*log(depth/200)/log(10)')
BETA=f'(intPart(100*dev/fm+0.5)/100)'
INFO=('(mode==1 ? "m = " + asText(depth/100) + ",  sidebands " + (depth > 0 ? asText('+DBC+') + " dBc" : "none") + ",  BW = 2fm = " + asText(2*fm) + " kHz" : '
      '(mode==2 ? "beta = dev/fm = " + asText('+BETA+') + ",  Carson BW = 2(dev+fm) = " + asText(2*(dev+fm)) + " kHz" : '
      '"Unmodulated carrier,  power = " + asText('+DBM+') + " dBm into 50 ohm"))')
LOOK=('(mode==1 ? "Carrier " + asText(fc) + " kHz,  sidebands at " + asText(fc-fm) + " and " + asText(fc+fm) + " kHz" : '
      '(mode==2 ? "Lines every " + asText(fm) + " kHz around " + asText(fc) + " kHz,  constant envelope" : '
      '"One line at " + asText(fc) + " kHz,  about " + asText('+DBM+') + " dBm"))')
SCPI=('"SOUR1:FUNC SIN;:SOUR1:FREQ " + asText(fc*1000) + ";:SOUR1:VOLT " + asText(vpp) + ";:" + '
 '(mode==1 ? "SOUR1:AM:SOUR INT;:SOUR1:AM:INT:FUNC SIN;:SOUR1:AM:INT:FREQ " + asText(fm*1000) + ";:SOUR1:AM:DEPT " + asText(depth) + ";:SOUR1:AM:STAT ON" : '
 '(mode==2 ? "SOUR1:FM:SOUR INT;:SOUR1:FM:INT:FUNC SIN;:SOUR1:FM:INT:FREQ " + asText(fm*1000) + ";:SOUR1:FM:DEV " + asText(dev*1000) + ";:SOUR1:FM:STAT ON" : '
 '"SOUR1:AM:STAT OFF;:SOUR1:FM:STAT OFF")) + ";:OUTP1 ON;*IDN?;:SYST:ERR?"')
IPX='(strLen(A) > 3 ? A : "10.32.82." + A)'
INS=["mode","fc","vpp","fm","depth","dev"]; GV="StationIP"

dev={}
def props(i,kind,name=None,extra=()):
    w(f'(device {i} {kind}'); w('(properties')
    if name is not None: w(f'(name {q(name)})')
    w('(variableScope cont)')
    for e in extra: w(e)
    close()
def simple(i,kind,k):  # NEXT / BREAK style: no interface
    dev[i]=k; w(f'(device {i} {kind}'); w('(properties'); w('(variableScope cont)))')
def label(i,text):
    dev[i]='label'; props(i,'LABEL',text,[f'(labelValue {q(text)})']); w('(implementation))')
def note(i):
    dev[i]='note'; w(f'(device {i} NOTE'); w('(properties'); w('(variableScope cont)'); w('(text2 1'); w(q(rtf)); w(')))')
def okbtn(i,name):
    dev[i]='ok'; props(i,'CONFIRM25',name,['(enterButton 0)','(escapeButton 0)','(isAssigned2FKey None)','(okDisabled 1)'])
    w('(interface'); w('(output 1'); w('(name "Go")'); w('(lock name constraints)))'); w('(implementation))')
def loop(i):
    dev[i]='loop'; props(i,'REPEATUNTILBREAK'); w('(interface'); w('(output 1'); w('(name "Continuous")'); w('(lock name constraints))))')
def exitp(i):
    dev[i]='exit'; w(f'(device {i} EXITPROCESS'); w('(properties'); w('(variableScope cont)'); w('(code 0)))')
def dlg(i):
    dev[i]='dlg'; props(i,'INPUTDLG',None,['(popupTitle "Select Station")','(prompt "Enter your bench number (10.32.82.x):")',
        '(initialValue "")','(valueConstraint "strLen(value)>0")','(vErrorMessage "Please enter your bench number.")'])
    w('(interface'); w('(output 1'); w('(name "Value")'); w('(lock name constraints)'); w('(optional yes))')
    w('(output 2'); w('(name "Cancel")'); w('(lock name constraints)))'); w('(implementation'); w('(inputType "text")))')
def formula(i,name,expr,ins):
    dev[i]='formula'; props(i,'FORMULA',name,[f'(expr 1 {q(expr)})']); w('(interface')
    for k,n in enumerate(ins,1): w(f'(input {k}'); w(f'(name {q(n)})'); w('(optional yes))')
    w('(output 1'); w('(name "Result")'); w('(tag "Result")'); w('(lock name constraints)'); w('(optional yes))))')
def junction(i):
    dev[i]='jct'; props(i,'JUNCTION','JCT'); w('(interface'); w('(input 1'); w('(name "A"))'); w('(input 2'); w('(name "B"))')
    w('(output 1'); w('(name "Data")'); w('(lock name constraints))))')
def setvar(i):
    dev[i]='setvar'; props(i,'TOGLOBAL',None,[f'(globalName "{GV}")']); w('(interface'); w('(input 1'); w('(name "Data")'); w('(tag "Data")'); w('(lock name))))')
def getvar(i):
    dev[i]='getvar'; props(i,'FROMGLOBAL',None,[f'(globalName "{GV}")']); w('(interface'); w('(output 1'); w('(name "Data")'); w('(tag "Data")'); w('(lock name constraints))))')
def tdisp(i,name):
    dev[i]='text'; props(i,'TEXTDISPLAY',name); w('(interface'); w('(input 1'); w('(name "Data"))))')
def enum(i,name,items,sel):
    dev[i]='enum'; props(i,'ENUMCONSTANT',name,['(autoTrigger 1)','(enableEditing 1)'])
    w('(interface'); w('(output 1'); w('(name "Enum")'); w('(lock name constraints))'); w('(output 2'); w('(name "Ordinal")'); w('(lock name constraints)))')
    w('(implementation'); w('(value Enum'); w('(values')
    for k,it in enumerate(items): w(f'({q(it)} {k})'+(')' if k==len(items)-1 else ''))
    w(f'(data  {q(sel)}))'); w('(initValue Text'); w(f'(data  {q(sel)}))))')
def slider(i,name,lo,hi,det,val):
    dev[i]='slider'; props(i,'SLIDER',name,['(autoTrigger 1)','(enableEditing 1)',f'(range {lo} {hi})',f'(detents {det})'])
    w('(interface'); w('(output 1'); w('(name "Real")'); w('(lock name constraints)))')
    w('(implementation'); w('(value Real64'); w(f'(data  {val}))'); w('(initValue Real'); w(f'(data  {val}))))')
def yplot(i,name):
    dev[i]='plot'; props(i,'YPLOT',name); w('(interface'); w('(input 1'); w('(name "Trace1")'); w('(lock constraints)))')
    w('(implementation'); w('(tracePin 1)'); w('(graphMode rectangular)'); w('(autoAutoX)'); w('(autoAutoY)))')
def socket(i):
    dev[i]='socket'; props(i,'TOFROMSOCKET','33600B (LAN socket 5025)',['(transactions 3 "WRITE TEXT a EOL" "READ TEXT x STR" "EXECUTE CLOSE")'])
    w('(interface'); w('(input 1'); w('(name "a")'); w('(optional yes))')
    w('(input 2'); w('(type control)'); w('(name "Host Name")'); w('(tag "Host Name")'); w('(requires'); w('(datatype Text)'); w('(shape "Scalar"))')
    w('(lock name constraints)'); w('(optional yes))'); w('(output 1'); w('(name "x")'); w('(optional yes))')
    w('(output 2'); w('(type exception)'); w('(name "Error")'); w('(lock name constraints)'); w('(optional yes)))')
    w('(implementation'); w('(attr iopath socket "connect" "10.32.82.1" 5025'); w('(readTerm "\\n")'); w('(fs " ")'); w('(eol "\\n")')
    w('(multiField fullSyntax)'); w('(arrayFormat block)'); w('(timeout 5)'); w('(byteOrder 0))))')

N=41
for s in ['(saveFormat "7.0")','(date "%s ")'%datetime.datetime.now().strftime("%a %d/%b/%Y %H:%M:%S"),'(veerev "9.32.17704.1")',
 '(platform "PC")','(execMode v6)','(prefExecMode v9)','(filterNAN 0)','(workspaceStackingOrder M)','(sysconfig)','(SaveCF no)',
 '(device 0 ROOTCONTEXT','(properties','(variableName Main)','(variableScope glob)','(trigMode deg)',f'(nextID {N})',
 '(popupTitleText "33600B AM / FM Explorer")','(popupMoveable 1)','(deleteGlobals 0))','(deviceList']: w(s)

label(0,"33600B AM / FM Explorer  -  Seneca College Communications Lab")
note(1)
dlg(2); formula(3,"Station IP (start)",IPX,["A"]); setvar(4)
loop(5)
okbtn(6,"Select Station"); okbtn(7,"Transfer"); okbtn(8,"Quit")
dlg(9); formula(10,"Station IP (select)",IPX,["A"]); setvar(11); simple(12,'NEXT','next'); simple(13,'NEXT','next')
junction(14); tdisp(15,"Station (generator IP)")
getvar(16); formula(17,"SCPI command string",SCPI,INS); socket(18); tdisp(19,"SCPI sent")
formula(20,"Error text",'"No reply: " + errorInfo().Message',[]); junction(21); tdisp(22,"Generator reply (ID ; error)"); simple(23,'NEXT','next'); simple(24,'NEXT','next')
exitp(25)
enum(26,"Modulation",["Off (CW)","AM","FM"],"AM")
slider(27,"Carrier kHz",10,2000,10,1000); slider(28,"Ampl. Vpp",0.1,5,0.1,1); slider(29,"Mod kHz",0.1,20,0.1,10)
slider(30,"AM depth %",0,100,1,50); slider(31,"FM dev kHz",0,200,1,50)
formula(32,"Expected waveform",WAVE,INS); yplot(33,"Expected waveform (2 modulation cycles)")
formula(34,"Spectrum (dB)",SPEC,INS); formula(35,"Around carrier",SLICE,["A"]); yplot(36,"Expected spectrum (dBc): carrier at centre, lines every fm")
formula(37,"What to look for",LOOK,INS); tdisp(38,"What to look for on the analyzer")
formula(39,"Theory",INFO,INS); tdisp(40,"Theory")
assert list(dev)==list(range(N)), 'devices must be emitted in id order'

C=[("D2:1","D3:1"),("D3:1","D4:1"),("D3:1","D14:1"),("D2:0","D5:0"),
   ("D5:1","D6:0"),("D5:1","D7:0"),("D5:1","D8:0"),
   ("D6:1","D9:0"),("D9:1","D10:1"),("D10:1","D11:1"),("D10:1","D14:2"),("D11:0","D12:0"),("D9:2","D13:0"),
   ("D14:1","D15:1"),
   ("D7:1","D16:0"),("D16:1","D18:2"),("D16:0","D17:0"),("D17:1","D18:1"),("D17:1","D19:1"),
   ("D18:1","D21:1"),("D18:2","D20:0"),("D20:1","D21:2"),("D21:1","D22:1"),("D18:0","D23:0"),("D20:0","D24:0"),
   ("D8:1","D25:0")]
for k,src in enumerate(["D26:2","D27:1","D28:1","D29:1","D30:1","D31:1"],1):
    for f in (17,32,34,37,39): C.append((src,f"D{f}:{k}"))
C+=[("D32:1","D33:1"),("D34:1","D35:1"),("D35:1","D36:1"),("D37:1","D38:1"),("D39:1","D40:1")]
w('(configuration')
for s,d in C: w(f'(connect {s} {d})')
close(); w('(ShowOnExecPanel))')

PLOT_T=['(displayMode 47)','(graphType cartesian)','(gridType grid)','(scale 0','(name "Volts")','(domainName "Sample")',
 '(Yspacing 1)','(Xspacing 2)','(scaleColor "Dark Gray")','(show 1)','(range -2.5 2.5 4 linear))','(domain 0 2048 4 linear)',
 '(trace 0 onScale 0','(name "Trace1")','(traceColor "Yellow")','(lineType 12)','(pointType 0))','(markerColor "White")']
PLOT_S=['(displayMode 47)','(graphType cartesian)','(gridType grid)','(scale 0','(name "dBc")','(domainName "fc - 20fm  ...  fc  ...  fc + 20fm")',
 '(Yspacing 1)','(Xspacing 2)','(scaleColor "Dark Gray")','(show 1)','(range -80 5 4 linear))','(domain 0 640 4 linear)',
 '(trace 0 onScale 0','(name "Trace1")','(traceColor "Yellow")','(lineType 12)','(pointType 0))','(markerColor "White")']
SL=['(layout vertical)','(fastmode off)','(extratics)']
HB='(titleBg "Light Blue Gray")'
BTN=lambda col: [f'(bg "{col}")','(font "Arial" 12 bold)']
# panel widgets: id -> (x, y, w, h, title_on, pre-props, post-props, border)
P={0:(10,8,886,34,False,['(bg "Blue Gray")','(font "Arial" 16 bold)'],['(just c)'],'convex'),
   1:(10,50,420,150,False,[],['(editing disabled)'],'flat'),
   6:(10,210,135,34,False,BTN("Green"),[],'none'),
   7:(152,210,135,34,False,BTN("Green"),[],'none'),
   8:(295,210,135,34,False,BTN("Red"),[],'none'),
   15:(10,290,200,30,True,[HB],[],'flat'),
   26:(220,290,210,78,True,[HB],['(format buttons)'],'flat'),
   38:(10,400,420,30,True,[HB],[],'flat'),
   40:(10,462,420,30,True,[HB],[],'flat'),
   33:(440,74,456,130,True,[HB],PLOT_T,'flat'),
   36:(440,236,456,150,True,[HB],PLOT_S,'flat'),
   22:(440,418,456,28,True,[HB],[],'flat'),
   19:(440,476,456,28,True,[HB],[],'flat')}
for k,i in enumerate([27,28,29,30,31]): P[i]=(10+k*179,534,172,155,True,[HB],SL,'flat')
order=[0,1,6,7,8,15,26,38,40,27,28,29,30,31,33,36,22,19]
w('(contextCarrier'); w('(wndOrigin 0 0)'); w('(wndState res)'); w('(active panel)')
w('(panel'); w('(extent 906 696)'); w('(drawGrid "off")')
for pid,i in enumerate(order):
    x,y,ww,hh,tt,pre,post,border=P[i]
    w(f'(widget {i} detail'); w(f'(relativeOrigin {x} {y})')
    for e in pre:
        if not e.startswith('(titleBg'): w(e)
    w(f'(PID {pid})'); w('(title on)' if tt else '(title off)')
    for e in pre:
        if e.startswith('(titleBg'): w(e)
    if dev[i]=='label': w('(tabStop off)')
    w(f'(tabIndex {pid})'); w(f'(borderStyle {border})'); w(f'(extent {ww} {hh})')
    for e in post: w(e)
    close()
w('(panelBg "Light Blue Gray"))')
# ---------- detail view ----------
SZ={'label':(500,34),'note':(420,150),'ok':(110,30),'loop':(68,51),'exit':(68,51),'next':(36,15),'dlg':(252,107),
    'formula':(300,90),'setvar':(73,51),'getvar':(73,51),'text':(300,60),'enum':(150,100),'slider':(150,60),
    'plot':(320,220),'socket':(264,186),'jct':(26,34)}
cols=[[0,1],[2,5,6,7,8,26,27,28,29,30,31],[3,9,16,25,12,13],[4,10,14,17,20,23,24],[11,15,18,21,32,34,37,39],
      [19,22,33,35,38,40],[36]]
xs=[300,750,1100,1450,1850,2300,2750]
G={}
for c,ids in enumerate(cols):
    y=40
    for i in ids:
        ww,hh=SZ[dev[i]]; G[i]=(xs[c],y+hh//2,ww,hh); y+=hh+50
w('(detail'); w('(extent 3000 1400)'); w('(anchorPt 0 0)'); w('(configuration')
for i in range(N):
    x,y,ww,hh=G[i]; k=dev[i]
    w(f'(devCarrierFor {i}')
    if k in ('loop','next','exit'):
        w('(active icon)'); w('(icon'); w(f'(extent {ww} {hh})')
        if k=='loop': w('(iconImage "loop.icn"))')
        elif k=='exit': w('(iconImage "stop.icn"))')
        else: close()
        w('(open)'); w('(terminals on)')
    else:
        w('(active open)'); w('(icon)'); w('(open'); w(f'(extent {ww} {hh})')
        ex={'note':['(editing disabled)'],'enum':['(format buttons)'],'slider':['(layout vertical)','(fastmode off)'],
            'plot':(PLOT_S if i==36 else PLOT_T),'label':['(just c)']}.get(k,[])
        for e in ex: w(e)
        close()
        if k in ('ok','label'): w('(title off)')
        if k in ('formula','dlg','setvar','getvar','socket','jct'): w('(terminals on)')
    w(f'(pinCenter {x} {y}))')
NIN={'socket':2,'jct':2}
NOUT={'dlg':2,'enum':2,'socket':2}
def pin(i,p,out):
    x,y,ww,hh=G[i]
    if p==0: return (x,y+hh//2+3) if out else (x,y-hh//2-3)
    n=(NOUT.get(dev[i],1) if out else (6 if dev[i]=='formula' and i not in (3,10,35) else NIN.get(dev[i],1)))
    if dev[i]=='formula' and i==20: n=1
    return ((x+ww//2+3) if out else (x-ww//2-3), y+int((p-(n+1)/2)*20))
for s_,d_ in C:
    si,sp=map(int,s_[1:].split(':')); di,dp=map(int,d_[1:].split(':'))
    a=pin(si,sp,True); b=pin(di,dp,False)
    if dp==0: pts=[a,(a[0],a[1]+10),(b[0],a[1]+10),b] if sp==0 else [a,(a[0]+15,a[1]),(a[0]+15,b[1]-10),(b[0],b[1]-10),b]
    else: pts=[a,(a[0]+15,a[1]),(a[0]+15,b[1]),b]
    w(f'(connect {s_} {d_}'); w('(points %d %s))'%(len(pts),' '.join(f'{p[0]} {p[1]}' for p in pts)))
close()
w('(stackingOrder '+' '.join(map(str,range(N)))+'))')
w('(numberFormats'); w('(realFormat standard)'); w('(realSigDigits 6)'); w('(realRadixSpec 4)'); w('(integerBase decimal))))')
open("../programs/am-fm-explorer/v5_events.vee","w",newline="\r\n").write("\n".join(L)+"\n")
