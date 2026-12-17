import json
sc={s['name']:s['t'] for s in json.load(open('raw/scenes.json'))}
fr=json.load(open('raw/frames.json'))
TRIM=3.0; END=sc['end']
lines=[]
for i,f in enumerate(fr):
    t=f['t']; nxt=fr[i+1]['t'] if i+1<len(fr) else END
    if nxt<=TRIM: continue
    dur=nxt-max(t,TRIM)
    if dur<=0: continue
    lines.append(f"file 'frames/{f['idx']:06d}.jpg'\nduration {dur:.3f}")
lines.append(lines[-2])
open('raw/concat.txt','w').write("\n".join(lines))
def ts(x):
    x=max(0,x-TRIM); return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
subs=[
 ('overview','caps',"CHARTERGUARD — every DAO spend must answer to the sealed charter, verbatim."),
 ('caps','charter',"Caps, reservations, 10% bond, sealed proposer limits and expiry: spam cannot lock the cap."),
 ('charter','ledger',"The sealed charter, snapshot-hashed. Clauses are cited word for word."),
 ('ledger','negatives',"Verdict ledger: APPROVE pays exact and refunds the bond; REJECT forfeits half."),
 ('negatives','guardrails',"Negatives: no bond, short bond, proposer limits, early expiry — nothing changes."),
 ('guardrails','checker_block',"Guardrails: the same deterministic checks the contract enforces."),
 ('checker_block','checker_pass',"Over the cap? Blocked deterministically — consensus is never asked."),
 ('checker_pass','console',"Within cap, clause verbatim, exact bond shown: consensus judges compliance."),
 ('console','connect_hover',"Live console: connect your wallet, escrow the bond, sign on Studionet."),
 ('connect_hover','live_read',"Writes sign with your wallet. Reads are public."),
 ('live_read','final',"Reading the deployed treasury and stats live from Studionet."),
 ('final','end',"CHARTERGUARD — the charter decides, consensus enforces it."),
]
head="""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,25,&H00FFFFFF,&H000000FF,&H0010241C,&HCC10241C,-1,0,0,0,100,100,0,0,3,7,0,2,60,60,26,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev="\n".join(f"Dialogue: 0,{ts(sc[a])},{ts(sc[b])},Default,,0,0,0,,{t}" for a,b,t in subs if a in sc and b in sc)
open('subs.ass','w').write(head+ev+"\n")
print('duration',round(END-TRIM,1))
