"""
Biologija Pretraga — Portable phone version.
No Google Drive, no AI, no external APIs.
Just Flask + SQLite + Pillow for image cropping.

Run:  python app.py
Open: http://localhost:5000
"""
import os
import io
import json
import sqlite3

from flask import Flask, render_template, request, jsonify, send_file

try:
    from PIL import Image as PILImage
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False

app = Flask(__name__)
app.secret_key = "biology-search-secret-key-2026"

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "biology.db")


# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------

def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            drive_id TEXT UNIQUE, name TEXT, mime_type TEXT,
            text_content TEXT, page_count INTEGER DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS document_pages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER, page_number INTEGER, text_content TEXT,
            FOREIGN KEY (document_id) REFERENCES documents(id)
        );
        CREATE TABLE IF NOT EXISTS images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            drive_id TEXT UNIQUE, name TEXT, mime_type TEXT,
            image_data BLOB, image_text TEXT DEFAULT '', description TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS definitions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            term TEXT, term_lower TEXT, definition TEXT, explanation TEXT,
            document_id INTEGER, page_numbers TEXT,
            FOREIGN KEY (document_id) REFERENCES documents(id)
        );
        CREATE TABLE IF NOT EXISTS definition_images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            definition_id INTEGER, image_id INTEGER,
            FOREIGN KEY (definition_id) REFERENCES definitions(id),
            FOREIGN KEY (image_id) REFERENCES images(id)
        );
        CREATE TABLE IF NOT EXISTS related_terms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            definition_id INTEGER, related_term TEXT,
            FOREIGN KEY (definition_id) REFERENCES definitions(id)
        );
        CREATE INDEX IF NOT EXISTS idx_term_lower ON definitions(term_lower);
        CREATE TABLE IF NOT EXISTS knowledge_base (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_id INTEGER UNIQUE, title TEXT, extracted_text TEXT,
            description TEXT, bold_terms TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (image_id) REFERENCES images(id)
        );
        CREATE TABLE IF NOT EXISTS sections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_id INTEGER, section_type TEXT DEFAULT 'info',
            title TEXT, content TEXT, keywords TEXT DEFAULT '[]',
            order_num INTEGER DEFAULT 0,
            FOREIGN KEY (image_id) REFERENCES images(id)
        );
        CREATE TABLE IF NOT EXISTS illustrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_id INTEGER, title TEXT, description TEXT,
            keywords TEXT DEFAULT '[]', illustration_type TEXT DEFAULT 'diagram',
            crop_x REAL DEFAULT 0, crop_y REAL DEFAULT 0,
            crop_w REAL DEFAULT 100, crop_h REAL DEFAULT 100,
            FOREIGN KEY (image_id) REFERENCES images(id)
        );
        CREATE TABLE IF NOT EXISTS synonyms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            term TEXT, synonym TEXT, context TEXT DEFAULT ''
        );
        CREATE INDEX IF NOT EXISTS idx_synonyms_term ON synonyms(term);
        CREATE INDEX IF NOT EXISTS idx_synonyms_synonym ON synonyms(synonym);
        CREATE INDEX IF NOT EXISTS idx_sections_image ON sections(image_id);
        CREATE INDEX IF NOT EXISTS idx_illustrations_image ON illustrations(image_id);
        CREATE INDEX IF NOT EXISTS idx_image_text ON images(image_text);
    """)
    db.commit()
    db.close()


# ---------------------------------------------------------------------------
# Transliteration: Serbian Cyrillic <-> Latin
# ---------------------------------------------------------------------------

_CYR_TO_LAT_MAP = [
    ('\u0409', 'Lj'), ('\u040a', 'Nj'), ('\u040f', 'D\u017e'),
    ('\u0459', 'lj'), ('\u045a', 'nj'), ('\u045f', 'd\u017e'),
    ('\u0410', 'A'), ('\u0411', 'B'), ('\u0412', 'V'), ('\u0413', 'G'),
    ('\u0414', 'D'), ('\u0402', '\u0110'), ('\u0415', 'E'), ('\u0416', '\u017d'),
    ('\u0417', 'Z'), ('\u0418', 'I'), ('\u0408', 'J'), ('\u041a', 'K'),
    ('\u041b', 'L'), ('\u041c', 'M'), ('\u041d', 'N'), ('\u041e', 'O'),
    ('\u041f', 'P'), ('\u0420', 'R'), ('\u0421', 'S'), ('\u0422', 'T'),
    ('\u040b', '\u0106'), ('\u0423', 'U'), ('\u0424', 'F'), ('\u0425', 'H'),
    ('\u0426', 'C'), ('\u0427', '\u010c'), ('\u0428', '\u0160'),
    ('\u0430', 'a'), ('\u0431', 'b'), ('\u0432', 'v'), ('\u0433', 'g'),
    ('\u0434', 'd'), ('\u0452', '\u0111'), ('\u0435', 'e'), ('\u0436', '\u017e'),
    ('\u0437', 'z'), ('\u0438', 'i'), ('\u0458', 'j'), ('\u043a', 'k'),
    ('\u043b', 'l'), ('\u043c', 'm'), ('\u043d', 'n'), ('\u043e', 'o'),
    ('\u043f', 'p'), ('\u0440', 'r'), ('\u0441', 's'), ('\u0442', 't'),
    ('\u045b', '\u0107'), ('\u0443', 'u'), ('\u0444', 'f'), ('\u0445', 'h'),
    ('\u0446', 'c'), ('\u0447', '\u010d'), ('\u0448', '\u0161'),
]

_LAT_TO_CYR_MAP = [
    ('Lj', '\u0409'), ('LJ', '\u0409'), ('Nj', '\u040a'), ('NJ', '\u040a'),
    ('D\u017e', '\u040f'), ('D\u017d', '\u040f'),
    ('lj', '\u0459'), ('nj', '\u045a'), ('d\u017e', '\u045f'),
    ('A', '\u0410'), ('B', '\u0411'), ('V', '\u0412'), ('G', '\u0413'),
    ('D', '\u0414'), ('\u0110', '\u0402'), ('E', '\u0415'), ('\u017d', '\u0416'),
    ('Z', '\u0417'), ('I', '\u0418'), ('J', '\u0408'), ('K', '\u041a'),
    ('L', '\u041b'), ('M', '\u041c'), ('N', '\u041d'), ('O', '\u041e'),
    ('P', '\u041f'), ('R', '\u0420'), ('S', '\u0421'), ('T', '\u0422'),
    ('\u0106', '\u040b'), ('U', '\u0423'), ('F', '\u0424'), ('H', '\u0425'),
    ('C', '\u0426'), ('\u010c', '\u0427'), ('\u0160', '\u0428'),
    ('a', '\u0430'), ('b', '\u0431'), ('v', '\u0432'), ('g', '\u0433'),
    ('d', '\u0434'), ('\u0111', '\u0452'), ('e', '\u0435'), ('\u017e', '\u0436'),
    ('z', '\u0437'), ('i', '\u0438'), ('j', '\u0458'), ('k', '\u043a'),
    ('l', '\u043b'), ('m', '\u043c'), ('n', '\u043d'), ('o', '\u043e'),
    ('p', '\u043f'), ('r', '\u0440'), ('s', '\u0441'), ('t', '\u0442'),
    ('\u0107', '\u045b'), ('u', '\u0443'), ('f', '\u0444'), ('h', '\u0445'),
    ('c', '\u0446'), ('\u010d', '\u0447'), ('\u0161', '\u0448'),
]


def cyr_to_lat(text):
    for cyr, lat in _CYR_TO_LAT_MAP:
        text = text.replace(cyr, lat)
    return text


def lat_to_cyr(text):
    for lat, cyr in _LAT_TO_CYR_MAP:
        text = text.replace(lat, cyr)
    return text


def normalize_query(query):
    latin = cyr_to_lat(query).lower()
    cyrillic = lat_to_cyr(query).lower()
    plain = latin.replace('\u0161', 's').replace('\u010d', 'c').replace('\u0107', 'c').replace('\u017e', 'z').replace('\u0111', 'dj')
    return latin, cyrillic, plain


def expand_query_with_synonyms(db, query_lower):
    expanded = {}
    rows = db.execute("SELECT synonym FROM synonyms WHERE term = ?", (query_lower,)).fetchall()
    for r in rows:
        expanded[r["synonym"]] = 0
    rows = db.execute("SELECT synonym FROM synonyms WHERE term LIKE ? AND term != ?",
                       (f"%{query_lower}%", query_lower)).fetchall()
    for r in rows:
        if r["synonym"] not in expanded:
            expanded[r["synonym"]] = 1
    rows2 = db.execute("SELECT term FROM synonyms WHERE synonym LIKE ?",
                        (f"%{query_lower}%",)).fetchall()
    for r in rows2:
        if r["term"] not in expanded:
            expanded[r["term"]] = 2
    words = query_lower.split()
    if len(words) > 1:
        for w in words:
            if len(w) < 4:
                continue
            rows3 = db.execute("SELECT synonym FROM synonyms WHERE term LIKE ?",
                               (f"%{w}%",)).fetchall()
            for r in rows3:
                if r["synonym"] not in expanded:
                    expanded[r["synonym"]] = 3
    sorted_syns = sorted(expanded.items(), key=lambda x: x[1])
    return [s[0] for s in sorted_syns]


def _levenshtein(s1, s2):
    if len(s1) < len(s2):
        return _levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = prev_row[j + 1] + 1
            deletions = curr_row[j] + 1
            substitutions = prev_row[j] + (c1 != c2)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row
    return prev_row[-1]


init_db()


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    db = get_db()
    doc_count = db.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
    img_count = db.execute("SELECT COUNT(*) FROM images").fetchone()[0]
    def_count = db.execute("SELECT COUNT(*) FROM definitions").fetchone()[0]
    db.close()
    return render_template("index.html",
                           authenticated=True,
                           has_google_config=False,
                           doc_count=doc_count, img_count=img_count, def_count=def_count)


@app.route("/search")
def search():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"results": []})
    return _search_resources_mode(query)


def _search_resources_mode(query):
    db = get_db()
    latin_q, cyrillic_q, plain_q = normalize_query(query)
    search_variants = list(set([latin_q, cyrillic_q, plain_q]))

    # 1. Synonym expansion FIRST
    synonym_defs = []
    synonyms = expand_query_with_synonyms(db, latin_q)
    for syn in synonyms:
        rows = db.execute(
            """SELECT * FROM definitions WHERE (term_lower = ? OR term_lower LIKE ?)
               AND (document_id IS NOT NULL OR id IN (SELECT definition_id FROM definition_images))""",
            (syn.lower(), f"%{syn.lower()}%")
        ).fetchall()
        synonym_defs.extend(rows)

    # 2. Direct definition match
    defs = list(synonym_defs)
    for q in search_variants:
        rows = db.execute(
            """SELECT * FROM definitions WHERE (term_lower = ? OR term_lower LIKE ?)
               AND (document_id IS NOT NULL OR id IN (SELECT definition_id FROM definition_images))""",
            (q, f"%{q}%")
        ).fetchall()
        defs.extend(rows)

    # 3. Fuzzy word search
    if not defs:
        words = latin_q.split()
        fuzzy = set(words)
        for w in words:
            if len(w) > 4:
                fuzzy.add(w[:-1])
                fuzzy.add(w[:-2])
        for fw in fuzzy:
            if len(fw) < 3:
                continue
            more = db.execute(
                """SELECT * FROM definitions WHERE (term_lower LIKE ? OR LOWER(definition) LIKE ?)
                   AND (document_id IS NOT NULL OR id IN (SELECT definition_id FROM definition_images))""",
                (f"%{fw}%", f"%{fw}%")
            ).fetchall()
            defs.extend(more)
            img_defs = db.execute("""
                SELECT DISTINCT d.* FROM definitions d
                JOIN definition_images di ON di.definition_id = d.id
                JOIN images i ON i.id = di.image_id
                WHERE LOWER(i.image_text) LIKE ? OR LOWER(i.description) LIKE ?
            """, (f"%{fw}%", f"%{fw}%")).fetchall()
            defs.extend(img_defs)

    # 4. Levenshtein fuzzy
    if not defs:
        drive_terms = db.execute(
            """SELECT id, term_lower FROM definitions
               WHERE document_id IS NOT NULL OR id IN (SELECT definition_id FROM definition_images)"""
        ).fetchall()
        scored = []
        for t in drive_terms:
            for q in search_variants:
                dist = _levenshtein(q, t["term_lower"])
                max_dist = 2 if len(q) <= 6 else 3
                if dist <= max_dist:
                    scored.append((dist, t["id"]))
                    break
        scored.sort(key=lambda x: x[0])
        if scored:
            best_ids = [s[1] for s in scored[:5]]
            placeholders = ",".join("?" for _ in best_ids)
            defs = db.execute(f"SELECT * FROM definitions WHERE id IN ({placeholders})", best_ids).fetchall()

    # Deduplicate
    seen = set()
    unique = []
    for d in defs:
        if d["id"] not in seen:
            seen.add(d["id"])
            unique.append(d)
    defs = unique

    # 5. Search SECTIONS
    matched_sections = []
    for q in search_variants:
        sec_rows = db.execute(
            """SELECT s.*, i.name as image_name FROM sections s
               JOIN images i ON i.id = s.image_id
               WHERE LOWER(s.title) LIKE ? OR LOWER(s.content) LIKE ?""",
            (f"%{q}%", f"%{q}%")
        ).fetchall()
        matched_sections.extend(sec_rows)
    sec_seen = set()
    unique_sections = []
    for s in matched_sections:
        if s["id"] not in sec_seen:
            sec_seen.add(s["id"])
            unique_sections.append(s)
    matched_sections = unique_sections[:10]

    # 6. Search ILLUSTRATIONS
    matched_illustrations = []
    for q in search_variants:
        ill_rows = db.execute(
            """SELECT il.*, i.name as image_name FROM illustrations il
               JOIN images i ON i.id = il.image_id
               WHERE LOWER(il.title) LIKE ? OR LOWER(il.description) LIKE ? OR il.keywords LIKE ?""",
            (f"%{q}%", f"%{q}%", f"%{q}%")
        ).fetchall()
        matched_illustrations.extend(ill_rows)
    ill_seen = set()
    unique_ills = []
    for il in matched_illustrations:
        if il["id"] not in ill_seen:
            ill_seen.add(il["id"])
            unique_ills.append(il)
    matched_illustrations = unique_ills[:10]

    # Build response
    results = []
    all_image_ids = set()
    for d in defs:
        related = db.execute("SELECT related_term FROM related_terms WHERE definition_id=?", (d["id"],)).fetchall()
        def_imgs = db.execute("""
            SELECT i.id, i.drive_id, i.name, i.description FROM images i
            JOIN definition_images di ON di.image_id = i.id WHERE di.definition_id = ?
        """, (d["id"],)).fetchall()
        for img in def_imgs:
            all_image_ids.add(img["id"])
        source_type = "image" if def_imgs else "drive"
        source_name = def_imgs[0]["name"] if def_imgs else "Drive resurs"
        results.append({
            "id": d["id"], "term": d["term"], "definition": d["definition"],
            "explanation": d["explanation"], "document_name": source_name,
            "source_type": source_type, "document_drive_id": "",
            "page_numbers": [], "pages_text": [],
            "related_terms": [r["related_term"] for r in related],
            "keywords": [r["related_term"] for r in related],
            "images": [{"id": img["id"], "drive_id": img["drive_id"], "name": img["name"],
                        "description": img["description"] or ""} for img in def_imgs],
        })

    # Extra images
    name_matched_imgs = []
    for q in search_variants:
        for w in q.split():
            if len(w) > 2:
                imgs = db.execute(
                    "SELECT id, drive_id, name, description FROM images WHERE LOWER(image_text) LIKE ? OR LOWER(description) LIKE ?",
                    (f"%{w}%", f"%{w}%")
                ).fetchall()
                for img in imgs:
                    if img["id"] not in all_image_ids:
                        name_matched_imgs.append({
                            "id": img["id"], "drive_id": img["drive_id"],
                            "name": img["name"], "description": img["description"] or "",
                        })
                        all_image_ids.add(img["id"])

    sections_resp = [
        {"id": s["id"], "title": s["title"], "content": s["content"],
         "type": s["section_type"], "keywords": json.loads(s["keywords"]) if s["keywords"] else [],
         "image_id": s["image_id"], "image_name": s["image_name"]}
        for s in matched_sections
    ]

    illustrations_resp = []
    for il in matched_illustrations:
        has_crop = (il["crop_x"] != 0 or il["crop_y"] != 0 or il["crop_w"] < 100 or il["crop_h"] < 100) if "crop_x" in il.keys() else False
        illustrations_resp.append({
            "id": il["id"], "title": il["title"], "description": il["description"],
            "type": il["illustration_type"], "keywords": json.loads(il["keywords"]) if il["keywords"] else [],
            "image_id": il["image_id"], "image_name": il["image_name"],
            "has_crop": has_crop,
        })

    db.close()
    return jsonify({
        "query": query, "mode": "resources", "ai_powered": False,
        "results": results, "sections": sections_resp,
        "illustrations": illustrations_resp,
        "extra_images": name_matched_imgs, "custom_answer": None,
        "total_results": len(results), "total_images": len(all_image_ids),
    })


@app.route("/definition/<int:def_id>", methods=["PUT"])
def update_definition(def_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "Nema podataka"}), 400
    db = get_db()
    existing = db.execute("SELECT * FROM definitions WHERE id=?", (def_id,)).fetchone()
    if not existing:
        db.close()
        return jsonify({"error": "Definicija nije pronadjena"}), 404
    term = data.get("term", existing["term"])
    definition = data.get("definition", existing["definition"])
    explanation = data.get("explanation", existing["explanation"])
    db.execute("UPDATE definitions SET term=?, term_lower=?, definition=?, explanation=? WHERE id=?",
               (term, term.lower(), definition, explanation, def_id))
    if "related_terms" in data:
        db.execute("DELETE FROM related_terms WHERE definition_id=?", (def_id,))
        for rt in data["related_terms"]:
            if rt and isinstance(rt, str):
                db.execute("INSERT INTO related_terms (definition_id, related_term) VALUES (?,?)", (def_id, rt.strip()))
    db.commit()
    db.close()
    return jsonify({"status": "ok", "message": f"Definicija '{term}' azurirana."})


@app.route("/definition/<int:def_id>", methods=["DELETE"])
def delete_definition(def_id):
    db = get_db()
    existing = db.execute("SELECT term FROM definitions WHERE id=?", (def_id,)).fetchone()
    if not existing:
        db.close()
        return jsonify({"error": "Definicija nije pronadjena"}), 404
    db.execute("DELETE FROM related_terms WHERE definition_id=?", (def_id,))
    db.execute("DELETE FROM definition_images WHERE definition_id=?", (def_id,))
    db.execute("DELETE FROM definitions WHERE id=?", (def_id,))
    db.commit()
    db.close()
    return jsonify({"status": "ok", "message": f"Obrisano: {existing['term']}"})


@app.route("/image/<int:image_id>")
def get_image(image_id):
    db = get_db()
    img = db.execute("SELECT image_data, mime_type FROM images WHERE id=?", (image_id,)).fetchone()
    db.close()
    if not img:
        return jsonify({"error": "Slika nije pronadjena"}), 404
    return send_file(io.BytesIO(img["image_data"]), mimetype=img["mime_type"])


@app.route("/image/drive/<drive_id>")
def get_image_by_drive_id(drive_id):
    db = get_db()
    img = db.execute("SELECT image_data, mime_type FROM images WHERE drive_id=?", (drive_id,)).fetchone()
    db.close()
    if not img:
        return jsonify({"error": "Slika nije pronadjena"}), 404
    return send_file(io.BytesIO(img["image_data"]), mimetype=img["mime_type"])


@app.route("/illustration-image/<int:ill_id>")
def get_illustration_image(ill_id):
    db = get_db()
    ill = db.execute(
        "SELECT il.image_id, il.crop_x, il.crop_y, il.crop_w, il.crop_h, i.image_data, i.mime_type "
        "FROM illustrations il JOIN images i ON i.id = il.image_id WHERE il.id=?",
        (ill_id,)
    ).fetchone()
    db.close()
    if not ill or not ill["image_data"]:
        return jsonify({"error": "Ilustracija nije pronadjena"}), 404
    if ill["crop_x"] == 0 and ill["crop_y"] == 0 and ill["crop_w"] >= 100 and ill["crop_h"] >= 100:
        return send_file(io.BytesIO(ill["image_data"]), mimetype=ill["mime_type"])
    if not HAS_PILLOW:
        return send_file(io.BytesIO(ill["image_data"]), mimetype=ill["mime_type"])
    try:
        img = PILImage.open(io.BytesIO(ill["image_data"]))
        w, h = img.size
        left = max(0, min(int(w * ill["crop_x"] / 100), w))
        top = max(0, min(int(h * ill["crop_y"] / 100), h))
        right = max(left + 1, min(int(w * (ill["crop_x"] + ill["crop_w"]) / 100), w))
        bottom = max(top + 1, min(int(h * (ill["crop_y"] + ill["crop_h"]) / 100), h))
        cropped = img.crop((left, top, right, bottom))
        buf = io.BytesIO()
        fmt = "JPEG" if ill["mime_type"] == "image/jpeg" else "PNG"
        cropped.save(buf, format=fmt, quality=92)
        buf.seek(0)
        return send_file(buf, mimetype=ill["mime_type"])
    except Exception:
        return send_file(io.BytesIO(ill["image_data"]), mimetype=ill["mime_type"])


@app.route("/database")
def database_page():
    return render_template("database.html")


@app.route("/database/api")
def database_api():
    db = get_db()
    defs = db.execute("""
        SELECT d.id, d.term, d.definition, d.explanation, d.document_id, doc.name as doc_name
        FROM definitions d LEFT JOIN documents doc ON d.document_id = doc.id ORDER BY d.term
    """).fetchall()
    definitions = []
    for d in defs:
        has_img = db.execute("SELECT 1 FROM definition_images WHERE definition_id=?", (d["id"],)).fetchone()
        source = d["doc_name"] if d["doc_name"] else ("Iz slike" if has_img else "Baza")
        definitions.append({
            "id": d["id"], "term": d["term"], "definition": d["definition"],
            "explanation": d["explanation"] or "", "source": source,
            "has_image": bool(has_img),
        })
    imgs = db.execute("SELECT id, name, description, image_text FROM images ORDER BY name").fetchall()
    images = [{"id": i["id"], "name": i["name"], "description": i["description"] or "",
               "has_text": bool(i["image_text"])} for i in imgs]
    stats = {
        "definitions": db.execute("SELECT COUNT(*) FROM definitions").fetchone()[0],
        "images": db.execute("SELECT COUNT(*) FROM images").fetchone()[0],
        "documents": db.execute("SELECT COUNT(*) FROM documents").fetchone()[0],
    }
    db.close()
    return jsonify({"definitions": definitions, "images": images, "stats": stats})


@app.route("/stats")
def stats():
    db = get_db()
    docs = db.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
    imgs = db.execute("SELECT COUNT(*) FROM images").fetchone()[0]
    defs = db.execute("SELECT COUNT(*) FROM definitions").fetchone()[0]
    terms = db.execute("SELECT term FROM definitions ORDER BY term").fetchall()
    db.close()
    return jsonify({"documents": docs, "images": imgs, "definitions": defs,
                    "terms": [t["term"] for t in terms]})


@app.route("/knowledge-base")
def knowledge_base_page():
    return render_template("knowledge_base.html")


@app.route("/knowledge-base/api")
def knowledge_base_api():
    db = get_db()
    entries = db.execute("""
        SELECT kb.id, kb.title, kb.extracted_text, kb.description, kb.bold_terms, kb.created_at,
               i.id as image_id, i.name as image_name
        FROM knowledge_base kb JOIN images i ON i.id = kb.image_id ORDER BY kb.title
    """).fetchall()
    result = []
    for e in entries:
        bold_terms = json.loads(e["bold_terms"]) if e["bold_terms"] else []
        linked_defs = db.execute("""
            SELECT d.term, d.definition FROM definitions d
            JOIN definition_images di ON di.definition_id = d.id WHERE di.image_id = ?
        """, (e["image_id"],)).fetchall()
        result.append({
            "id": e["id"], "title": e["title"],
            "image_id": e["image_id"], "image_name": e["image_name"],
            "extracted_text": e["extracted_text"] or "",
            "description": e["description"] or "",
            "bold_terms": bold_terms,
            "linked_definitions": [{"term": d["term"], "definition": d["definition"][:150]} for d in linked_defs],
            "created_at": e["created_at"],
        })
    total_text = sum(len(e["extracted_text"]) for e in result)
    total_terms = sum(len(e["bold_terms"]) for e in result)
    total_defs = sum(len(e["linked_definitions"]) for e in result)
    db.close()
    return jsonify({
        "entries": result,
        "stats": {"total_images": len(result), "total_characters": total_text,
                  "total_bold_terms": total_terms, "total_linked_definitions": total_defs}
    })


if __name__ == "__main__":
    print("=" * 50)
    print("  Biologija Pretraga")
    print("  http://localhost:5000")
    print("=" * 50)
    app.run(debug=False, host="0.0.0.0", port=5000)
