import os
import requests
import xml.etree.ElementTree as ET
from flask import Flask, jsonify, render_template

app = Flask(__name__)

FEED_URL = "https://docs.cloud.google.com/feeds/bigquery-release-notes.xml"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/releases")
def get_releases():
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(FEED_URL, headers=headers, timeout=15)
        response.raise_for_status()
        
        # Parse XML
        # Atom feeds use namespaces. Let's register it or handle it cleanly.
        # The namespace is "http://www.w3.org/2005/Atom"
        root = ET.fromstring(response.content)
        
        # Find entries
        entries = []
        # Atom namespace
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        
        for entry in root.findall("atom:entry", ns):
            title = entry.find("atom:title", ns)
            entry_id = entry.find("atom:id", ns)
            updated = entry.find("atom:updated", ns)
            link = entry.find("atom:link[@rel='alternate']", ns)
            if link is None:
                link = entry.find("atom:link", ns)
            content = entry.find("atom:content", ns)
            
            link_href = link.attrib.get("href", "") if link is not None else ""
            
            entries.append({
                "title": title.text if title is not None else "",
                "id": entry_id.text if entry_id is not None else "",
                "updated": updated.text if updated is not None else "",
                "link": link_href,
                "content": content.text if content is not None else ""
            })
            
        return jsonify({
            "status": "success",
            "feed_title": root.find("atom:title", ns).text if root.find("atom:title", ns) is not None else "BigQuery Release Notes",
            "updated": root.find("atom:updated", ns).text if root.find("atom:updated", ns) is not None else "",
            "entries": entries
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({
            "status": "error",
            "message": f"Failed to fetch feed: {str(e)}"
        }), 502
    except ET.ParseError as e:
        return jsonify({
            "status": "error",
            "message": f"Failed to parse XML feed: {str(e)}"
        }), 500
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"An unexpected error occurred: {str(e)}"
        }), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)
