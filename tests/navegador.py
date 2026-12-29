"""Abre as paginas em um navegador, em computador e celular, antes de publicar. Com --acessibilidade, roda tambem o axe-core (WCAG 2 A e AA)."""
import functools,http.server,pathlib,re,sys,threading
from playwright.sync_api import sync_playwright
S=pathlib.Path(__file__).resolve().parents[1]/"site"; AX="--acessibilidade" in sys.argv
PAG={"":("#lista li,.leit li",),"educacao/":("#lista li","#t-ser tbody tr","#g-ind svg","#tb tbody tr"),"inovacao/":("tbody tr",),"representatividade/":(".leit li",".mapa path","[data-draw=tmun] tbody tr","[data-draw=s3] svg","[data-draw=ficha] .ms-prop"),"portal/":(".cartao",)}
TELA=[(1280,900,"light"),(390,844,"light")]+([(320,640,"light"),(768,1024,"light"),(844,390,"light"),(390,844,"dark")] if AX else [])
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(H,directory=str(S))); threading.Thread(target=srv.serve_forever,daemon=True).start()
erros=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h,tema in TELA:
        for u,sel in PAG.items():
            c=b.new_context(viewport=dict(width=w,height=h),color_scheme=tema,has_touch=w<800,reduced_motion="reduce"); g=c.new_page(); n=f"/{u} {w}x{h} {tema}"
            g.on("pageerror",lambda e,n=n:erros.append(f"{n}: erro de script {e}")); g.on("response",lambda r,n=n:erros.append(f"{n}: {r.status} em {r.url}") if r.status>=400 and "favicon" not in r.url else None)
            g.goto(f"http://127.0.0.1:{srv.server_port}/{u}",wait_until="networkidle")
            for s in sel:
                try: g.wait_for_selector(s,timeout=15000,state="attached")
                except Exception: erros.append(f"{n}: nada apareceu em {s}")
            t=g.evaluate("document.body.innerText"); x=re.search(r".{0,40}\b(NaN|undefined|Infinity|null)\b.{0,20}",t)
            if x: erros.append(f"{n}: texto invalido, {x.group(0)!r}")
            if g.evaluate("document.documentElement.scrollWidth-innerWidth")>1: erros.append(f"{n}: a pagina passa da largura da tela")
            if AX:
                from axe_playwright_python.sync_playwright import Axe
                g.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
                for v in Axe().run(g,options={"runOnly":["wcag2a","wcag2aa","wcag21a","wcag21aa"]}).response["violations"]:
                    erros.append(f"{n}: [{v['impact']}] {v['id']}, {len(v['nodes'])}x, {v['nodes'][0]['target']} {v['nodes'][0]['html'][:110]} | {(v['nodes'][0].get('failureSummary') or '')[:230]!r}")
                if w<=390:
                    q=g.evaluate("[...document.querySelectorAll('a,button,select,input,summary')].filter(e=>e.offsetParent&&!e.closest('p,li,td')&&(e.getBoundingClientRect().height<24)).map(e=>e.outerHTML.slice(0,80)+' '+Math.round(e.getBoundingClientRect().height))")
                    if q: erros.append(f"{n}: alvo de toque menor que 24 px, {len(q)}x, {q[0]}")
            c.close()
    b.close()
print("\n".join(dict.fromkeys(erros)) or f"{len(PAG)*len(TELA)} aberturas sem erro"); sys.exit(bool(erros))
