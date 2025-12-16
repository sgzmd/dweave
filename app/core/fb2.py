from pathlib import Path
from lxml import etree
from app.core.processor import ProcessorPipeline

from typing import Optional

def process_fb2(input_path: Path, output_path: Optional[Path], pipeline: ProcessorPipeline) -> None:
    """
    Parses an FB2 file, applies the processor pipeline to specific tags, and saves the result.
    
    Args:
        input_path: Path to the input FB2 file.
        output_path: Path to save the processed file. If None, file is not saved.
        pipeline: The ProcessorPipeline to apply to text content.
    """
    parser = etree.XMLParser(remove_blank_text=False)
    try:
        tree = etree.parse(str(input_path), parser)
    except OSError as e:
        raise OSError(f"Error reading file {input_path}: {e}")
    except etree.XMLSyntaxError as e:
        raise ValueError(f"Invalid XML file {input_path}: {e}")

    root = tree.getroot()
    target_tags = {'p', 'v', 'subtitle', 'text-author'}
    
    bodies = root.findall(f".//{{*}}body")
    
    for body in bodies:
        for elem in body.iter():
            # Check logic for elem.text
            # It should be processed if elem is a target tag OR is strictly inside a target tag.
            
            # Optimization: check elem itself first
            tag = etree.QName(elem).localname
            is_target = tag in target_tags
            
            has_target_ancestor = False
            if not is_target:
                for anc in elem.iterancestors():
                    if anc == body: # Don't go past body
                        break
                    if etree.QName(anc).localname in target_tags:
                        has_target_ancestor = True
                        break
            
            should_process_text = is_target or has_target_ancestor
            
            if should_process_text and elem.text:
                 elem.text = pipeline.apply(elem.text)
                 
            # Check logic for elem.tail
            # tail belongs to parent. So check parent context.
            # Parent context is: parent is target OR parent has target ancestor.
            # Which is exactly 'should_process_text' of the parent!
            # Since 'elem' is inside 'parent', if 'parent' is target/descendant, then 'elem' is descendant/descendant-of-descendant.
            # So 'has_target_ancestor' for 'elem' represents 'parent context' roughly.
            # Exception: if elem is child of body, parent is body (not target).
            
            # Logic:
            # If parent is target tag -> process tail.
            # If parent has target ancestor -> process tail.
            
            parent = elem.getparent()
            should_process_tail = False
            if parent is not None and parent != body: # Optimization
                parent_tag = etree.QName(parent).localname
                parent_is_target = parent_tag in target_tags
                if parent_is_target:
                    should_process_tail = True
                else:
                    # Check parent's ancestors (which are elem's ancestors!)
                    # We already checked elem's ancestors for 'has_target_ancestor'.
                    # If 'has_target_ancestor' is True, then 'parent' is either the target (handled above) or inside target.
                    if has_target_ancestor:
                         should_process_tail = True
            
            if should_process_tail and elem.tail:
                elem.tail = pipeline.apply(elem.tail)

    if output_path:
        tree.write(str(output_path), encoding='UTF-8', xml_declaration=True, pretty_print=False)
