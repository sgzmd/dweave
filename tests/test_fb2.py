import pytest
from lxml import etree
from app.core.fb2 import process_fb2
from app.core.processor import TextProcessor, ProcessorPipeline
from pathlib import Path

class MockProcessor(TextProcessor):
    def process(self, text: str) -> str:
        return text.upper()

@pytest.fixture
def mock_pipeline():
    p = ProcessorPipeline()
    p.add_processor(MockProcessor())
    return p

def test_process_fb2_structure(tmp_path, mock_pipeline):
    # distinct tags: p (process), strong (child of p, process), image (no process), title/p (process)
    # The requirement: "iterate only over readable content nodes (specifically text inside <p>, <v>, <subtitle>, and <text-author> tags within the <body>)."
    
    xml_content = """<?xml version="1.0" encoding="utf-8"?>
<FictionBook xmlns="http://www.gribuser.ru/xml/fictionbook/2.0" xmlns:l="http://www.w3.org/1999/xlink">
  <body>
    <title>
      <p>Title Paragraph</p>
    </title>
    <section>
      <title>
        <p>Section Title</p>
      </title>
      <subtitle>Subtitle</subtitle>
      <p>Paragraph text <strong>Bold text</strong> end.</p>
      <v>Verse line</v>
      <text-author>Author</text-author>
      <image l:href="#image.jpg"/>
    </section>
  </body>
  <binary id="image.jpg" content-type="image/jpeg">BASE64</binary>
</FictionBook>
"""
    input_file = tmp_path / "test.fb2"
    input_file.write_text(xml_content, encoding="utf-8")
    output_file = tmp_path / "processed.fb2"
    
    process_fb2(input_file, output_file, mock_pipeline)
    
    tree = etree.parse(str(output_file))
    root = tree.getroot()
    # Namespace map for easy xpath
    ns = {"fb": "http://www.gribuser.ru/xml/fictionbook/2.0"}
    
    # Check processed tags
    # <p>Title Paragraph</p> -> TITLE PARAGRAPH
    # NOTE: <title><p>...</p></title>: The <p> is inside <title> inside <body>. Is it targeted?
    # Logic in fb2.py: iterates all descendants of body. If tag is 'p', process.
    # So yes, title/p should be processed.
    
    # XPath to find nodes
    # Using local-name() to be namespace agnostic in check if needed, 
    # but `lxml` with correct expected namespace is cleaner.
    
    def get_text(xpath):
        # find text of the first match
        return root.xpath(xpath, namespaces=ns)[0].text

    # Title p
    assert get_text("//fb:body/fb:title/fb:p") == "TITLE PARAGRAPH"
    
    # Section title p
    assert get_text("//fb:body/fb:section/fb:title/fb:p") == "SECTION TITLE"
    
    # Subtitle
    assert get_text("//fb:body/fb:section/fb:subtitle") == "SUBTITLE"
    
    # Paragraph
    # "Paragraph text " -> "PARAGRAPH TEXT "
    assert get_text("//fb:body/fb:section/fb:p") == "PARAGRAPH TEXT "
    
    # Nested Strong
    # <strong>Bold text</strong>
    strong = root.xpath("//fb:body/fb:section/fb:p/fb:strong", namespaces=ns)[0]
    # Strong itself is NOT a target tag, but it is inside a target tag <p>.
    # Did my logic cover descendants?
    # Logic: "for child in elem.iter(): ... if child.text: process"
    # Yes, it processed children of target tags.
    assert strong.text == "BOLD TEXT"
    # Tail " end." -> " END."
    assert strong.tail == " END."
    
    # Verse
    assert get_text("//fb:body/fb:section/fb:v") == "VERSE LINE"
    
    # Author
    assert get_text("//fb:body/fb:section/fb:text-author") == "AUTHOR"
    
    # Image - binary should be untouched? binary is outside body.
    # Image tag inside body? specific attributes?
    # Checking binary content
    binary = root.xpath("//fb:binary", namespaces=ns)[0]
    assert binary.text == "BASE64" # pipeline only applied to tags in body with specific names

