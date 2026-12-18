import os
from pathlib import Path
from urllib.parse import urljoin
import xml.etree.ElementTree as ET

import yaml


ROOT = Path(__file__).parent
SITE_URL = os.environ.get("SITE_URL", "https://raybo.org/tfit-feed").rstrip("/")
ITUNES_NS = "http://www.itunes.com/dtds/podcast-1.0.dtd"
ET.register_namespace("itunes", ITUNES_NS)


def add_text(parent, tag, text):
    ET.SubElement(parent, tag).text = str(text)


def media_url(path):
    return urljoin(f"{SITE_URL}/", path.lstrip("/"))


def main():
    with (ROOT / "feed.yaml").open(encoding="utf-8") as source:
        metadata = yaml.safe_load(source)

    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    add_text(channel, "title", metadata["title"])
    add_text(channel, "link", SITE_URL)
    add_text(channel, "description", metadata["description"])
    add_text(channel, "language", metadata["language"])
    add_text(channel, f"{{{ITUNES_NS}}}author", metadata["author"])
    add_text(channel, f"{{{ITUNES_NS}}}summary", metadata["description"])

    image = ET.SubElement(channel, "image")
    add_text(image, "url", media_url(metadata["image"]))
    add_text(image, "title", metadata["title"])
    add_text(image, "link", SITE_URL)

    for episode in metadata["item"]:
        item = ET.SubElement(channel, "item")
        add_text(item, "title", episode["title"])
        add_text(item, "description", episode["description"].strip())
        add_text(item, "pubDate", episode["published"])
        file_url = media_url(episode["file"])
        ET.SubElement(
            item,
            "enclosure",
            url=file_url,
            length=str(int(str(episode["length"]).replace(",", ""))),
            type=metadata["format"],
        )
        add_text(item, "guid", file_url)
        add_text(item, f"{{{ITUNES_NS}}}duration", episode["duration"])

    ET.indent(rss, space="  ")
    tree = ET.ElementTree(rss)
    tree.write(ROOT / "feed.xml", encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
