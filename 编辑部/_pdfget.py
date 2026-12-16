import sys, urllib.request, tempfile, os
import pdfplumber
def get(url, maxpages=3):
    req=urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
    data=urllib.request.urlopen(req, timeout=40).read()
    p=os.path.join(tempfile.gettempdir(),"t.pdf")
    open(p,"wb").write(data)
    out=[]
    with pdfplumber.open(p) as pdf:
        for i,pg in enumerate(pdf.pages[:maxpages]):
            out.append("--- p%d ---"%(i+1))
            out.append(pg.extract_text() or "")
    return "\n".join(out)
if __name__=="__main__":
    print(get(sys.argv[1], int(sys.argv[2]) if len(sys.argv)>2 else 3))
