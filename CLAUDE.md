# Notes for Claude

- `.vee` files are VEE 9.32 save files (saveFormat "7.0"). Treat them as an s-expression format and write them with CRLF line endings (`newline="\r\n"`).
- Read `docs/vee-file-format.md` before writing a generator. Only use object syntax confirmed in `reference/`. If you have to guess, say so and list the guess in the doc.
- In `(connect Dn:p Dm:q)`, n and m are POSITIONS in the deviceList, not device ids. Emit devices in id order so the two match.
- Pin 0 is the sequence pin; data pins are numbered from 1.
- Run `python tools/check_vee.py` on every generated file before handing it over.
- Panels: about 906x696 logical px. Titled widgets draw a ~22 px title bar above their extent. In RTF text, put a space after `\par`.
- The lab PC runs at 125% DPI. Harry can't bench-test over the break, so programs must also run their display side offline.
- Use the event pattern in docs (Until Break → OK buttons → Next; autoTrigger sliders), and only formula functions listed as confirmed.
- Keysight example .vee files are copyrighted: never commit them while this repo is public.
- Keep the college's name (and colleagues' names) out of the repo: it's public. Use generic wording like "Communications Lab".
