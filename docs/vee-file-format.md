# VEE 9.32 `.vee` file format notes

Everything here was confirmed from files saved by VEE Pro 9.32.17704.1 (saveFormat "7.0", CRLF line endings), except items marked **guess**.

## Lab setup
- Programs talk only to the Keysight 33600B waveform generator, which feeds the scope and signal analyzer.
- LAN IP `10.32.82.x`; students enter the last octet.
- To/From Socket in connect mode, port 5025, timeout 5 s.
- Students get `.vxe` files made with File → Create RunTime Version.

## File structure
```
(saveFormat "7.0") (date ...) (veerev "9.32.17704.1") (platform "PC") (execMode v6) (prefExecMode v9)
(filterNAN 0) (workspaceStackingOrder M) (sysconfig) (SaveCF no)
(device 0 ROOTCONTEXT (properties ...)
  (deviceList
    (device <id> <KIND> (properties ...) (interface ...) (implementation ...))
    ...
    (configuration (connect Dsrc:pin Ddst:pin) ...)
    (ShowOnExecPanel))                         ; only if a panel exists
  (contextCarrier
    (active panel)
    (panel (extent w h) (drawGrid "off") (widget <id> detail ...) ...)
    (detail (extent) (anchorPt) (configuration (devCarrierFor <id> ...) ... (connect ... (points n x y ...)))
            (stackingOrder ...))
    (numberFormats ...)))
```
- **In `connect`, `Dn` is the device's position in the deviceList, not its id.** `devCarrierFor` and `widget` use the id. Emit devices in id order so the two match. (`v4_spectrum.vee` first failed with "input 2 is not present" because of this.)
- Pin 0 is the sequence pin (top = in, bottom = out). Data pins are numbered from 1. A data output may drive a sequence input.
- Wires are listed twice: in deviceList `configuration`, and in the detail carrier with `points`. VEE redraws the points.
- UserObject terminals appear as `I1:1` / `O1:1`.

## Objects
| Kind | Notes |
|---|---|
| `CONSTANT` | `(enableEditing 1)`; `(value Int32 (data N))` or `(value Real (data x))`; carrier `(showFormat int\|real)` |
| `FORMULA` | `(expr 1 "...")` with inner quotes escaped as `\"`; named inputs `(input k (name "x") (optional yes))`; output Result. `asText()` and triadic `a ? b : c` work. |
| `TEXTDISPLAY` | one input "Data" |
| `TOFROMSOCKET` | `(transactions 3 "WRITE TEXT a EOL" "READ TEXT x STR" "EXECUTE CLOSE")`; `(attr iopath socket "connect" "host" 5025 (readTerm "\n") (fs " ") (eol "\n") (multiField fullSyntax) (arrayFormat block) (timeout 5) (byteOrder 0))` |
| control pin | `(input k (type control) (name "Host Name") (tag "Host Name") (requires (datatype Text) (shape "Scalar")) (lock name constraints) (optional yes))` |
| `TOGGLE25` | outputs "Toggle"; carrier/widget `(scaled off) (format button\|check box\|hrocker\|hslide\|vpaddle)`. Reset control pin (confirmed in Keysight examples): `(input 1 (type control) (name "Reset") (lock name constraints) (optional yes))` |
| `ENUMCONSTANT` | radio buttons: `(value Enum (values ("A" 0) ("B" 1)) (data "A"))`, `(initValue Text ...)`; outputs Enum and Ordinal; `(format buttons)` |
| `SLIDER` | `(range lo hi) (detents d)`, `(value Real64 ...)`, `(initValue Real ...)`; widget `(layout vertical) (fastmode off) (extratics)` |
| `INPUTDLG` | `(prompt "...") (valueConstraint "strLen(value)>0") (vErrorMessage "...")`; outputs Value and Cancel; `(implementation (inputType "text"))` |
| `NOTE` | `(text2 1 "<rtf>")`, with backslashes doubled. Put a space after `\par` (`\par1` is read as a control word). |
| `LABEL` | `(labelValue "...")` |
| `YPLOT` | `(graphMode rectangular)` = XY Trace, `freqmag` = Magnitude Spectrum; input Trace1 |
| `POLARPLOT` | inputs Angle and RData1 |
| `IFTHENELSE` | `(cases 1 "A==1")`; input A; outputs Then and Else |
| `REPEATUNTILBREAK` | output "Continuous"; shown as an icon, `loop.icn` |
| `BREAK` | no interface |
| `DELAY` | `(delay s)`; output Done |
| `CONFIRM25` | OK button; the button label is `(name "...")`; output Go. Widget has no format; `(bg "Green")` and `(font "Arial" 12 bold)` style it |
| `NEXT` | `(device n NEXT (properties (variableScope cont)))`, sequence pins only; forces the enclosing loop to start its next iteration |
| `EXITPROCESS` | `(properties (variableScope cont) (code 0))`; ends the program (the Quit button); icon `stop.icn` |
| `JUNCTION` | inputs A, B, ...; output Data. Merges two wires into one input |
| `LITERALCONSTANT` | Text constant: `(value Text (data "..."))` |
| `MESSAGEBOX` | `(message "...") (symbol Information)`; input Message; output OK |
| `DECLVAR` | `(scope con) (globalName "x")`, `(value Text (data ""))` |
| exception pin | `(output k (type exception) (name "Error") (lock name constraints) (optional yes))`. Wire it to a Formula's sequence-in, with `errorInfo().Message` to read the error |
| `IODEVICE` | Direct I/O, configured via `(sysconfig (iodevice "Name" (type TCPIP) ... (VISAddr "TCPIP0::a.b.c.d::inst0::INSTR")))` and `(implementation (ioDevType 18) (iopath "Name"))`. Transactions can build commands: `"WRITE TEXT chCmd+\"FUNC?\" EOL"`. A formula can change the address: `io.instr.VisaAddress = Address;` |
| `TOGLOBAL` / `FROMGLOBAL` | Set / Get Variable, `(globalName "x")` |

## Panel layout lessons
- The panel extent came back as 906x696, and widgets beyond it were clipped.
- A titled widget draws a ~22 px title bar **above** its `relativeOrigin`/extent.
- A vertical slider with entry boxes needs about 170 px of width.
- The lab PC runs at 125% DPI.
- `(titleBg "Light Blue Gray")` colours a title bar.

## Interactive pattern (from Keysight's own Ag335xxa_01.vee; preferred)
- Until Break's `Continuous` output pings the sequence-in of every OK button. Whichever is pressed runs its thread, which ends in a **Next** object, and Next re-arms all the buttons.
- Quit/Exit goes to EXITPROCESS.
- Controls that should update displays live get `(autoTrigger 1)` (Auto Execute). VEE keeps the last value on each formula input, so moving one slider re-runs the downstream formulas with the other inputs' previous values (see `complex.vee`).
- The older polling alternative (manual Fig 8-14): Until Break plus toggles reset by their own output, If/Then/Else, and a Delay.

## Other useful syntax
- Multi-line formula: `(expr 2 "x = ...;" "x + 1;")`. A formula can set object properties, e.g. `Result.Visible = FALSE;` (object `variableName Result`).
- LABEL header widget: `(bg "Blue Gray") (font "Arial" 16 bold) ... (borderStyle convex) ... (just c)`. Panel background: `(panelBg "Light Blue Gray")` as the last item in `(panel ...)`.
- Display graph modes: `rectangular` (XY), `time` (waveform), `freqmag`, `strip`, `complex`, `polar`, `phasemag` (Smith). XYPLOT has inputs XData and YData1 for true X/Y plots.
- Text array constant: `(value Text (numDims 1) (size n) (data [ "a" "b" ]))`.

## Formula functions
- Confirmed in examples: `ramp(n,from,thru)`, `fft(A)` (scale `fft(A)/totsize(A)`, ×2 for non-DC terms), `mag()`, `phase()`, `re()`, `abs()`, `log()`, `intPart()`, `fracPart()`, `totSize()`, `concat()`, `maxIndex()`, `minX()`, `rms()`, `strLen()`, `strFromLen()`, `charToInt()`, `asText()`, `errorInfo().Message`, `^`, slicing `A[a:b]`, `A[i]`, `PI`/`sin`/`cos`, triadic `c ? a : b` (scalar condition).
- Not confirmed, so avoid: `floor`, `round`, `sqrt`, `log10` (use `log(x)/log(10)`).
