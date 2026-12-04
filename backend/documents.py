from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from docx import Document
from pypdf import PdfReader
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer




def extract(name, data):
    extension = Path(name).suffix.lower()
    if extension == ".pdf":
        reader = PdfReader(BytesIO(data))
        if reader.is_encrypted or len(reader.pages) > 30:
            raise ValueError("Use an unencrypted PDF with at most 30 pages.")
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if extension == ".docx":
        from zipfile import ZipFile

        with ZipFile(BytesIO(data)) as archive:
            if sum(item.file_size for item in archive.infolist()) > 25_000_000:
                raise ValueError("Expanded DOCX is too large.")
        document = Document(BytesIO(data))
        lines = [paragraph.text for paragraph in document.paragraphs]
        lines.extend(cell.text for table in document.tables for row in table.rows for cell in row.cells)
        return "\n".join(lines)
    if extension == ".txt":
        return data.decode("utf-8-sig")
    raise ValueError("Choose a PDF, DOCX or UTF-8 text resume.")


def resume(folder, profile, fact_ids):
    path = folder / "resume.pdf"
    styles = getSampleStyleSheet()
    facts = profile["facts"]
    ordered_ids = list(dict.fromkeys([*fact_ids, *range(len(facts))]))
    story = [Paragraph(escape(profile["name"]), styles["Title"]),
             Paragraph(escape(profile["email"]), styles["Normal"]), Spacer(1, 14),
             Paragraph("Experience, education and skills", styles["Heading2"])]
    story.extend(Paragraph(escape(facts[i]), styles["BodyText"]) for i in ordered_ids)
    return write_pdf(path, story, "Resume", profile["name"])


def cover_letter(folder, profile, analysis):
    path = folder / "cover-letter.pdf"
    styles = getSampleStyleSheet()
    heading = analysis.title[:160] + (f" at {analysis.company[:160]}" if analysis.company else "")
    story = [
        Paragraph(escape(profile["name"]), styles["Title"]),
        Paragraph(escape(profile["email"]), styles["Normal"]),
        Spacer(1, 14),
        Paragraph(escape(heading), styles["Heading2"]),
        Paragraph("Dear Hiring Team,", styles["BodyText"]),
        Paragraph("I am writing to apply for this position.", styles["BodyText"]),
    ]
    if analysis.relevant_fact_ids:
        story.append(Paragraph("Relevant experience from my application:", styles["BodyText"]))
        story.extend(Paragraph(escape(profile["facts"][i]), styles["BodyText"])
                     for i in analysis.relevant_fact_ids[:3])
    story.extend([
        Paragraph("Thank you for considering my application.", styles["BodyText"]),
        Paragraph(f"Sincerely,<br/>{escape(profile['name'])}", styles["BodyText"]),
    ])
    return write_pdf(path, story, "Cover Letter", profile["name"])


def write_pdf(path, story, title, author):
    temporary = path.with_suffix(".tmp")
    SimpleDocTemplate(str(temporary), title=title, author=author).build(story)
    temporary.replace(path)
    return path


def resume_docx(folder, profile, fact_ids):
    document = Document()
    document.add_heading(profile["name"], 0)
    document.add_paragraph(profile["email"])
    document.add_heading("Experience, education and skills", 1)
    for idx in fact_ids:
        document.add_paragraph(profile["facts"][idx], style="List Bullet")
    path = folder / "resume.docx"
    document.save(path)
    return path
