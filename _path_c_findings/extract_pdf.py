import PyPDF2
import sys

def extract_pdf():
    try:
        with open("problem-statement-latest-BSd0CSCk.pdf", "rb") as f, open("_path_c_findings/pdf_out.txt", "w", encoding="utf-8") as out:
            reader = PyPDF2.PdfReader(f)
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                for line in text.split('\n'):
                    lower = line.lower()
                    if any(kw in lower for kw in ["block", "bay", "instance", "problem", "track", "evaluation", "time limit", "timelimit"]):
                        out.write(f"Page {i+1}: {line.strip()[:200]}\n")
    except Exception as e:
        print(f"PDF read failed: {e}")

if __name__ == "__main__":
    extract_pdf()
