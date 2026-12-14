#!/usr/bin/env python3
"""
CLI Utility: Parse a Zotero RDF export ("zotero_export.rdf") into Somnus JSON format.
Usage:
    python scripts/import_zotero_rdf.py "path/to/zotero_export.rdf" --out data/imported_zotero.json
"""
import argparse
import html
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

NS = {
    "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    "z": "http://www.zotero.org/namespaces/export#",
    "dc": "http://purl.org/dc/elements/1.1/",
    "dcterms": "http://purl.org/dc/terms/",
    "bib": "http://purl.org/net/biblio#",
    "foaf": "http://xmlns.com/foaf/0.1/",
}


def parse_rdf(rdf_file: Path) -> dict:
    tree = ET.parse(rdf_file)
    root = tree.getroot()
    collections = {}
    for elem in root:
        if elem.tag.split("}")[-1] == "Collection":
            cid = elem.attrib.get(f"{{{NS['rdf']}}}about", "")
            t_el = elem.find("dc:title", NS)
            title = t_el.text.strip() if (t_el is not None and t_el.text) else cid
            parts = [hp.attrib.get(f"{{{NS['rdf']}}}resource", "") for hp in elem.findall("dcterms:hasPart", NS)]
            collections[cid] = {"id": cid, "name": title, "parent": None, "parts": [p for p in parts if p]}

    for cid, c in collections.items():
        for p in c["parts"]:
            if p in collections:
                collections[p]["parent"] = cid

    items = []
    valid_tags = {"Article", "Document", "Book", "BookSection", "Preprint", "Report", "Thesis", "ConferencePaper"}
    for elem in root:
        if elem.tag.split("}")[-1] not in valid_tags:
            continue
        t_el = elem.find("dc:title", NS)
        title = t_el.text.strip() if (t_el is not None and t_el.text) else ""
        if not title or title.lower() in {"addon item", "reading history records", "untitled"}:
            continue
        about = elem.attrib.get(f"{{{NS['rdf']}}}about", "")
        surnames = [p.text.strip() for p in elem.findall(".//foaf:surname", NS) if p.text]
        authors = f"{surnames[0]}, {surnames[1]} et al." if len(surnames) > 2 else (" & ".join(surnames) or "Authors")
        abs_el = elem.find("dcterms:abstract", NS)
        items.append({
            "title": title,
            "authors": authors,
            "url": about if about.startswith("http") else "",
            "abstract": html.unescape(re.sub(r"<[^>]+>", "", abs_el.text)).strip() if (abs_el is not None and abs_el.text) else "",
        })
    return {"collectionsCount": len(collections), "itemsCount": len(items), "collections": collections, "items": items}


def main():
    ap = argparse.ArgumentParser(description="Convert Zotero RDF export into Somnus JSON")
    ap.add_argument("rdf_path", type=Path, help="Path to Zotero zotero_export.rdf")
    ap.add_argument("--out", type=Path, default=Path("data/imported_zotero.json"), help="Output JSON file path")
    args = ap.parse_args()

    result = parse_rdf(args.rdf_path)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Imported {result['itemsCount']} items across {result['collectionsCount']} collections -> {args.out}")


if __name__ == "__main__":
    main()
