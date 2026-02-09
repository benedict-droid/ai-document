from typing import Dict, Any, List
from trp import Document
from app.core.types import IngestedDocument, DocumentPage

class TextractParser:
    def parse(self, textract_json: Dict[str, Any]) -> IngestedDocument:
        # Load into TRP Document
        doc = Document(textract_json)
        
        pages = []
        full_text_list = []
        
        for i, page in enumerate(doc.pages):
            page_text_lines = []
            
            # Extract lines
            for line in page.lines:
                page_text_lines.append(line.text)
                full_text_list.append(line.text)
            
            # Extract tables to Markdown
            tables_md = []
            for table in page.tables:
                md_rows = []
                for row in table.rows:
                    cells = [cell.text.strip() for cell in row.cells]
                    md_rows.append("| " + " | ".join(cells) + " |")
                
                if md_rows:
                    tables_md.append("\n".join(md_rows))
            
            pages.append(DocumentPage(
                page_num=i + 1,
                text_lines=page_text_lines,
                tables=tables_md,
                raw_text="\n".join(page_text_lines)
            ))
            
        return IngestedDocument(
            pages=pages,
            full_text="\n".join(full_text_list),
            metadata={}
        )
