from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import docx
from io import BytesIO

app = Flask(__name__)
CORS(app)

@app.route("/upload", methods=["POST"])
def upload_resume():
    if "resume" not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files["resume"]
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400
    if file and file.filename.endswith(".docx"):
        try:
            document = docx.Document(file)

            sections = {}
            current_section = "summary"
            sections[current_section] = []

            # A simple list of section headers
            SECTION_HEADERS = ["experience", "education", "skills", "projects", "summary", "objective"]

            for para in document.paragraphs:
                text = para.text.strip()
                if text.lower() in SECTION_HEADERS:
                    current_section = text.lower()
                    sections[current_section] = []
                elif text:
                    sections[current_section].append(text)

            analysis = analyze_resume(sections)
            resume_data = {"sections": sections, "analysis": analysis}
            return jsonify(resume_data)
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    else:
        return jsonify({"error": "Invalid file type, please upload a .docx file"}), 400

from io import BytesIO
from flask import send_file

@app.route("/download", methods=["POST"])
def download_resume():
    data = request.get_json()
    text = data.get("text", "")

    document = docx.Document()
    lines = text.split('\n')

    for line in lines:
        # A simple heuristic to identify section headers
        if line.isupper() and not line.isspace() and len(line.split()) < 4:
             document.add_heading(line, level=1)
        elif line.strip():
            document.add_paragraph(line)

    # Save the document to a memory stream
    file_stream = BytesIO()
    document.save(file_stream)
    file_stream.seek(0)

    return send_file(
        file_stream,
        as_attachment=True,
        download_name="resume.docx",
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )

ACTION_VERBS = [
    'achieved', 'administered', 'advised', 'advocated', 'aided', 'arranged', 'assessed', 'assisted', 'audited',
    'balanced', 'budgeted', 'built', 'calculated', 'centralized', 'chaired', 'channeled', 'clarified', 'collaborated',
    'collected', 'communicated', 'composed', 'computed', 'conceptualized', 'conducted', 'consolidated', 'constructed',
    'consulted', 'controlled', 'coordinated', 'counseled', 'created', 'critiqued', 'cut', 'decreased', 'defined',
    'delegated', 'delivered', 'demonstrated', 'designed', 'developed', 'directed', 'documented', 'doubled', 'drove',
    'edited', 'eliminated', 'enabled', 'encouraged', 'engineered', 'enhanced', 'ensured', 'established', 'estimated',
    'evaluated', 'examined', 'expanded', 'expedited', 'facilitated', 'financed', 'focused', 'forecasted', 'formed',
    'formulated', 'fostered', 'founded', 'generated', 'guided', 'halved', 'headed', 'identified', 'implemented',
    'improved', 'increased', 'influenced', 'initiated', 'inspected', 'inspired', 'installed', 'instituted',
    'instructed', 'integrated', 'interpreted', 'interviewed', 'introduced', 'invented', 'launched', 'led',
    'lectured', 'licensed', 'lobbied', 'maintained', 'managed', 'marketed', 'mastered', 'mediated', 'mentored',
    'modernized', 'motivated', 'navigated', 'negotiated', 'operated', 'orchestrated', 'organized', 'overhauled',
    'oversaw', 'perfected', 'performed', 'pioneered', 'planned', 'prepared', 'presented', 'presided', 'prioritized',
    'processed', 'produced', 'programmed', 'projected', 'promoted', 'proposed', 'proved', 'provided', 'publicized',
    'published', 'purchased', 'raised', 'ranked', 'rated', 'received', 'recommended', 'reconciled', 'recruited',
    'redesigned', 'reduced', 'refined', 'rehabilitated', 'remodeled', 'reorganized', 'repaired', 'replaced',
    'reported', 'represented', 'researched', 'resolved', 'restored', 'restructured', 'retrieved', 'revamped',
    'reviewed', 'revised', 'revitalized', 'saved', 'scheduled', 'secured', 'selected', 'served', 'serviced',
    'shaped', 'simplified', 'sold', 'solidified', 'solved', 'sought', 'sparked', 'spoke', 'spearheaded',
    'staffed', 'standardized', 'steered', 'stimulated', 'streamlined', 'strengthened', 'structured', 'studied',
    'succeeded', 'suggested', 'summarized', 'supervised', 'supported', 'surpassed', 'surveyed', 'synthesized',
    'systematized', 'tabulated', 'taught', 'tested', 'trained', 'translated', 'traveled', 'treated', 'trimmed',
    'tripled', 'troubleshot', 'tutored', 'unified', 'united', 'unraveled', 'updated', 'upgraded', 'utilized',
    'validated', 'valued', 'verbalized', 'visualized', 'won', 'wrote'
]

def analyze_resume(sections):
    analysis = {
        "experience_analysis": {
            "action_verbs_found": 0,
            "quantifiable_achievements": 0,
            "suggestions": []
        }
    }

    if "experience" in sections:
        experience_text = " ".join(sections["experience"])

        # Count action verbs
        for verb in ACTION_VERBS:
            if verb in experience_text.lower():
                analysis["experience_analysis"]["action_verbs_found"] += 1

        # Count quantifiable achievements (simple check for digits)
        for word in experience_text.split():
            if any(char.isdigit() for char in word):
                analysis["experience_analysis"]["quantifiable_achievements"] += 1

        if analysis["experience_analysis"]["action_verbs_found"] < 3:
            analysis["experience_analysis"]["suggestions"].append("Try to use more action verbs to describe your accomplishments.")
        if analysis["experience_analysis"]["quantifiable_achievements"] < 1:
            analysis["experience_analysis"]["suggestions"].append("Consider adding more quantifiable achievements to show your impact.")

    return analysis

if __name__ == "__main__":
    app.run(debug=True, port=5000)
