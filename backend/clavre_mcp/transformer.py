"""Extract pinned historical scores offline. Never follow links from a PDF."""
from pathlib import Path
import hashlib
import json
import re

HASHES = {
    1:"0a9bff1be3575cf9fe26a4a3d3a9175bc791ecec90de8b9deba4cff75d2b9476",
    5:"bfaaec89262875f927cf1b38b2da2d775f3309b7bea3537f29b606ca67e79065",
    7:"bdfaa68d8984f0dc02beaca527b76f207d99b666d31d1da728ee0728182df697"}
CACHE = Path(__file__).resolve().parents[1]/"fixtures"/"transformer.json"


def one(pattern,text):
    matches=re.findall(pattern,text)
    if len(matches)!=1:
        raise ValueError("insufficient_evidence")
    return matches[0]


def extract(text):
    compact=re.sub(r"\s+","",text)
    abstract=one(r"Abstract(.*?)1Introduction",compact)
    table=one(r"Table2:(.*?newstest2014.*?BLEUTrainingCost\(FLOPs\).*?EN-DEEN-FREN-DEEN-FR.*?Transformer\(big\)\d+\.\d\d+\.\d)",compact)
    de,fr=one(r"Transformer\(big\)(\d{2}\.\d)(\d{2}\.\d)$",table)
    section=one(r"6\.1MachineTranslation(.*?)6\.2ModelVariations",compact)
    aft=one(r"WMT2014English-to-Frenchtranslationtask,.*?BLEUscoreof(\d+\.\d)",abstract)
    ade=one(r"achieves(\d+\.\d)BLEUontheWMT2014English-to-German",abstract)
    sft=one(r"WMT2014English-to-Frenchtranslationtask,ourbigmodelachievesaBLEUscoreof(\d+\.\d)",section)
    sde=one(r"WMT2014English-to-Germantranslationtask,.*?BLEUscoreof(\d+\.\d)",section)
    return {"EN-FR":[aft,fr,sft],"EN-DE":[ade,de,sde]}


def compare(start=1, reviewed=()):
    if start not in (1,5):
        raise ValueError("unsupported_baseline")
    try:
        data=json.loads(CACHE.read_text("utf8"))
        if any(data[str(v)]["sha256"]!=h for v,h in HASHES.items()):
            raise ValueError
        previous=data[str(start)]["scores"]
        current=data["7"]["scores"]
        findings=[]
        for pair in ("EN-DE","EN-FR"):
            scores=current[pair]
            if len(scores)!=3 or not all(re.fullmatch(r"\d{2}\.\d",s) for s in scores):
                raise ValueError
            if len(set(scores))>1:
                key="1706.03762:big:newstest2014:BLEU:"+pair+":"+":".join(scores)
                if key not in reviewed:
                    findings.append(dict(key=key,pair=pair,values=scores))
        return dict(status="conflict" if findings else "no_new_findings",findings=findings,
                    baseline=previous,version=start,target=7,model="big",split="newstest2014",
                    evidence_type="historical_replay",locations=["abstract","table 2","section 6.1"],
                    urls=[f"https://arxiv.org/pdf/1706.03762v{v}" for v in (start,7)])
    except (OSError,ValueError,KeyError,TypeError):
        return dict(status="insufficient_evidence",findings=[])


if __name__=="__main__":
    import pdfplumber,sys
    data={}
    for version,digest in HASHES.items():
        file=Path(sys.argv[1])/f"v{version}.pdf"
        if hashlib.sha256(file.read_bytes()).hexdigest()!=digest:
            raise ValueError("unrecognized_pdf")
        with pdfplumber.open(file) as pdf:
            text="\n".join(p.extract_text() for p in pdf.pages[:9])
        data[str(version)]={"sha256":digest,"scores":extract(text)}
    CACHE.write_text(json.dumps(data,indent=2)+"\n","utf8")
    print(compare())

