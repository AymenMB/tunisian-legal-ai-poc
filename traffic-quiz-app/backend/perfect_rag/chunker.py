"""
Perfect Chunker - Extract structured chunks from markdown files
Each violation/felony/case becomes a separate searchable chunk
"""
import re
from typing import List, Dict
from pathlib import Path


class PerfectChunker:
    """Extract violations from markdown with rich metadata"""
    
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
    
    def chunk_file(self, file_config: Dict) -> List[Dict]:
        """Extract all chunks from a file"""
        file_path = self.data_dir / file_config["path"]
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        content = file_path.read_text(encoding='utf-8')
        
        # Extract all violations/cases
        chunks = []
        pattern = r'## (المخالفة|الحالة) رقم (\d+)\s*\n\s*\*\*الوصف:\*\* (.+?)(?=\n\n##|\n\n---|\Z)'
        
        for match in re.finditer(pattern, content, re.DOTALL):
            violation_type = match.group(1)  # المخالفة or الحالة
            number = match.group(2)
            full_text = match.group(3).strip()
            
            # Parse the content
            chunk_data = self._parse_violation(
                full_text, 
                number, 
                file_config,
                violation_type
            )
            
            if chunk_data:
                chunks.append(chunk_data)
        
        print(f"✅ Extracted {len(chunks)} chunks from {file_config['path']}")
        return chunks
    
    def _parse_violation(self, text: str, number: str, file_config: Dict, violation_type: str) -> Dict:
        """Parse a single violation/case"""
        lines = text.split('\n')
        
        # Extract description (first line)
        description = lines[0].strip()
        
        # Extract penalty/procedures
        penalty_section = []
        procedures_section = []
        classification = None
        
        current_section = None
        for line in lines[1:]:
            line = line.strip()
            if not line:
                continue
            
            # Check for section headers
            if line.startswith('**العقوبة:**'):
                current_section = 'penalty'
                penalty_text = line.replace('**العقوبة:**', '').strip()
                if penalty_text:
                    penalty_section.append(penalty_text)
            elif line.startswith('**الإجراءات:**'):
                current_section = 'procedures'
            elif line.startswith('**الصنف:**'):
                classification = line.replace('**الصنف:**', '').strip()
            elif line.startswith('- '):
                # Bullet point
                if current_section == 'penalty':
                    penalty_section.append(line[2:])
                elif current_section == 'procedures':
                    procedures_section.append(line[2:])
            else:
                # Continuation of previous section
                if current_section == 'penalty':
                    penalty_section.append(line)
                elif current_section == 'procedures':
                    procedures_section.append(line)
        
        # Build the full text for search
        full_text_parts = [
            f"نوع الوثيقة: {file_config['type_ar']}",
            f"{violation_type} رقم {number}",
            f"الوصف: {description}"
        ]
        
        if penalty_section:
            full_text_parts.append(f"العقوبة: {' '.join(penalty_section)}")
        
        if procedures_section:
            full_text_parts.append(f"الإجراءات: {' '.join(procedures_section)}")
        
        if classification:
            full_text_parts.append(f"الصنف: {classification}")
        
        full_text = '\n'.join(full_text_parts)
        
        # Extract keywords from description
        keywords = self._extract_keywords(description)
        
        return {
            'id': f"{file_config['type']}_{number}",
            'number': int(number),
            'doc_type': file_config['type'],
            'doc_type_ar': file_config['type_ar'],
            'description': description,
            'penalty': ' '.join(penalty_section) if penalty_section else None,
            'procedures': procedures_section if procedures_section else None,
            'classification': classification,
            'text': full_text,
            'keywords': keywords,
            'source_file': file_config['path']
        }
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract important Arabic keywords from text"""
        # Split by spaces and common Arabic punctuation
        words = re.findall(r'[\u0600-\u06FF]+', text)
        
        # Remove very short words (< 3 chars) and duplicates
        keywords = list(set([w for w in words if len(w) >= 3]))
        
        return keywords[:20]  # Limit to 20 keywords
    
    def chunk_all_files(self, files_config: Dict) -> List[Dict]:
        """Chunk all configured files"""
        all_chunks = []
        
        for file_key, file_config in files_config.items():
            try:
                chunks = self.chunk_file(file_config)
                all_chunks.extend(chunks)
            except Exception as e:
                print(f"❌ Error processing {file_config['path']}: {e}")
        
        print(f"\n✅ Total chunks extracted: {len(all_chunks)}")
        return all_chunks
