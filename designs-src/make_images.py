# make_images.py: the six Field guide illustrations (OpenRouter, paid). Usage: python3 make_images.py fg-hero ...
# Each call is logged in docs/spend.json before it is made. Reads OPEN_ROUTER_KEY from the environment; never prints it.
import json, os, sys, base64, datetime, urllib.request, io
from PIL import Image
CELL=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")
SPEND=CELL+"/docs/spend.json"; OUT=CELL+"/site/assets/img/"
MODEL="google/gemini-2.5-flash-image"
STYLE=" Flat, abstract vector illustration, soft muted palette of teal, warm sand, deep navy and coral, generous empty space, simple geometric shapes, no text, no letters, no numbers, no logos, no brand marks, no real people's likeness (any figures are faceless and simplified). Wide 16:9 composition."
JOBS={
 "fg-hero": "A small friendly office from above: three desks with laptops, a plant, a router on a shelf, all gently enclosed by a large translucent shield shape.",
 "fg-firewalls": "A small office building with a simple wall of bricks between it and a stormy abstract network of lines outside; one neat gate in the wall.",
 "fg-secure-configuration": "A laptop with a toolbox beside it; unused switches and plugs being neatly removed and set aside, a tidy checklist shape without writing.",
 "fg-security-update-management": "A laptop and a phone receiving small glowing puzzle-piece patches that slot into gaps, with a simple calendar shape behind.",
 "fg-user-access-control": "A row of simple doors, each with a key of a different colour; one faceless figure holding a single key, one door with a double lock.",
 "fg-malware-protection": "A laptop with a simple magnifying glass and a small net catching abstract bug-like shapes before they reach the screen.",
}
def load(): return json.load(open(SPEND))
def save(d): json.dump(d, open(SPEND,"w"), indent=2)
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
for name in sys.argv[1:]:
    d=load(); entry={"when":now(),"who":"designs sub-agent","provider":"openrouter","model":MODEL,
      "purpose":"Field guide design illustration '%s' (flat abstract, no text)"%name,"estimated_usd":0.05,"status":"logged-before-call"}
    d["calls"].append(entry); idx=len(d["calls"])-1; save(d)
    body=json.dumps({"model":MODEL,"modalities":["image","text"],"messages":[{"role":"user","content":JOBS[name]+STYLE}],"usage":{"include":True}}).encode()
    req=urllib.request.Request("https://openrouter.ai/api/v1/chat/completions",data=body,headers={"Authorization":"Bearer "+os.environ["OPEN_ROUTER_KEY"],"Content-Type":"application/json"})
    try:
        r=json.load(urllib.request.urlopen(req,timeout=180))
        usage=r.get("usage",{}); cost=usage.get("cost")
        imgs=r["choices"][0]["message"].get("images") or []
        url=imgs[0]["image_url"]["url"]; b=base64.b64decode(url.split(",",1)[1])
        im=Image.open(io.BytesIO(b)).convert("RGB")
        if im.width>1200: im=im.resize((1200,round(im.height*1200/im.width)))
        q=80
        while True:
            buf=io.BytesIO(); im.save(buf,"WEBP",quality=q); 
            if buf.tell()<190000 or q<40: break
            q-=10
        open(OUT+name+".webp","wb").write(buf.getvalue())
        d=load(); d["calls"][idx].update({"status":"done","actual_usd":cost,"file":"site/assets/img/%s.webp"%name,"bytes":buf.tell(),"size":"%dx%d"%im.size}); save(d)
        print(name,"ok",cost,im.size,buf.tell())
    except Exception as e:
        d=load(); d["calls"][idx].update({"status":"failed","error":str(e)[:200],"actual_usd":0}); save(d); print(name,"failed",str(e)[:200])
