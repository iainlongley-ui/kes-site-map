"""Build a single-file copy of the map (plan.jpg embedded) for uploading to the app's media library.
Usage: python3 tools/inline.py  ->  kes-site-plan-map-standalone.html"""
import base64,pathlib
r=pathlib.Path(__file__).resolve().parent.parent
s=(r/'index.html').read_text(encoding='utf-8')
b=base64.b64encode((r/'plan.jpg').read_bytes()).decode()
(r/'kes-site-plan-map-standalone.html').write_text(s.replace('href="plan.jpg"','href="data:image/jpeg;base64,'+b+'"'),encoding='utf-8')
