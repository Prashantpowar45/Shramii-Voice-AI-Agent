from pathlib import Path
class FAQRetriever:
    def __init__(self, path: str | None = None):
        self.path=Path(path) if path else Path(__file__).with_name("faq.txt")
        self.entries=[x.strip() for x in self.path.read_text(encoding="utf-8").split("\n\n") if x.strip()]
    def answer(self, question: str) -> dict:
        q=question.lower()
        for entry in self.entries:
            keys, answer = entry.split("|",1)
            if any(k.strip().lower() in q for k in keys.split(",")):
                return {"found":True,"answer":answer.strip(),"source":"Shramii FAQ / price list"}
        return {"found":False,"answer":"I don't have a verified answer for that. I'll pass this question to our service team.","source":None}
