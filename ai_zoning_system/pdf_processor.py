"""
PDF Document Processing System for Zoning Chatbot
Processes municipal documents and enables document-based Q&A
"""

import os
import re
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
import json
from dataclasses import dataclass

# PDF processing imports
try:
    import PyPDF2
    import pdfplumber
    PDF_PROCESSING_AVAILABLE = True
except ImportError:
    PDF_PROCESSING_AVAILABLE = False
    
# Text processing imports
try:
    from sentence_transformers import SentenceTransformer
    import chromadb
    TEXT_PROCESSING_AVAILABLE = True
except ImportError:
    TEXT_PROCESSING_AVAILABLE = False

import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

@dataclass
class DocumentChunk:
    """Represents a chunk of processed document"""
    id: str
    document_name: str
    page_number: int
    content: str
    section_title: str
    chunk_type: str  # 'text', 'table', 'header', 'regulation'
    metadata: Dict[str, Any]
    embedding: Optional[List[float]] = None

@dataclass
class ProcessedDocument:
    """Represents a fully processed document"""
    filename: str
    title: str
    total_pages: int
    chunks: List[DocumentChunk]
    metadata: Dict[str, Any]
    processing_timestamp: str

class PDFTextExtractor:
    """Extracts and cleans text from PDF documents"""
    
    def __init__(self):
        self.supported_formats = ['.pdf']
    
    def extract_text_pypdf2(self, file_path: str) -> Dict[str, Any]:
        """Extract text using PyPDF2"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                pages_text = []
                metadata = {
                    "num_pages": len(pdf_reader.pages),
                    "title": pdf_reader.metadata.title if pdf_reader.metadata else "",
                    "author": pdf_reader.metadata.author if pdf_reader.metadata else "",
                    "subject": pdf_reader.metadata.subject if pdf_reader.metadata else ""
                }
                
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        text = page.extract_text()
                        pages_text.append({
                            "page_number": page_num + 1,
                            "text": text,
                            "word_count": len(text.split())
                        })
                    except Exception as e:
                        logger.warning(f"Failed to extract text from page {page_num + 1}: {e}")
                        pages_text.append({
                            "page_number": page_num + 1,
                            "text": "",
                            "word_count": 0
                        })
                
                return {
                    "pages": pages_text,
                    "metadata": metadata,
                    "extraction_method": "pypdf2"
                }
        
        except Exception as e:
            logger.error(f"PyPDF2 extraction failed for {file_path}: {e}")
            return None
    
    def extract_text_pdfplumber(self, file_path: str) -> Dict[str, Any]:
        """Extract text using pdfplumber (better for complex layouts)"""
        try:
            with pdfplumber.open(file_path) as pdf:
                pages_text = []
                
                for page_num, page in enumerate(pdf.pages):
                    try:
                        # Extract text
                        text = page.extract_text() or ""
                        
                        # Extract tables
                        tables = page.extract_tables()
                        table_text = ""
                        if tables:
                            for table in tables:
                                table_text += self._format_table_text(table)
                        
                        pages_text.append({
                            "page_number": page_num + 1,
                            "text": text,
                            "tables": table_text,
                            "word_count": len(text.split()),
                            "has_tables": len(tables) > 0
                        })
                        
                    except Exception as e:
                        logger.warning(f"Failed to extract from page {page_num + 1}: {e}")
                        pages_text.append({
                            "page_number": page_num + 1,
                            "text": "",
                            "tables": "",
                            "word_count": 0,
                            "has_tables": False
                        })
                
                metadata = {
                    "num_pages": len(pdf.pages),
                    "title": pdf.metadata.get('Title', '') if pdf.metadata else '',
                    "author": pdf.metadata.get('Author', '') if pdf.metadata else '',
                    "subject": pdf.metadata.get('Subject', '') if pdf.metadata else ''
                }
                
                return {
                    "pages": pages_text,
                    "metadata": metadata,
                    "extraction_method": "pdfplumber"
                }
        
        except Exception as e:
            logger.error(f"pdfplumber extraction failed for {file_path}: {e}")
            return None
    
    def _format_table_text(self, table: List[List[str]]) -> str:
        """Format extracted table into readable text"""
        if not table:
            return ""
        
        formatted_text = "\n\nTable:\n"
        for row in table:
            if row:  # Skip empty rows
                row_text = " | ".join(str(cell) if cell else "" for cell in row)
                formatted_text += f"{row_text}\n"
        
        return formatted_text + "\n"
    
    def extract_text(self, file_path: str, method: str = "auto") -> Optional[Dict[str, Any]]:
        """Extract text using specified method"""
        if not PDF_PROCESSING_AVAILABLE:
            logger.error("PDF processing libraries not available")
            return None
        
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return None
        
        # Try pdfplumber first (better quality), fallback to PyPDF2
        if method == "auto" or method == "pdfplumber":
            result = self.extract_text_pdfplumber(file_path)
            if result:
                return result
        
        if method == "auto" or method == "pypdf2":
            result = self.extract_text_pypdf2(file_path)
            if result:
                return result
        
        logger.error(f"Failed to extract text from {file_path} using any method")
        return None

class DocumentChunker:
    """Chunks documents into manageable pieces for processing"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.zoning_patterns = [
            r"(?i)(section \d+[\.\d]*)",
            r"(?i)(part \d+[\.\d]*)",
            r"(?i)(subsection \d+[\.\d]*)",
            r"(?i)(RL\d+|RM\d+|RUC|RH)\s*(zone|zoning)",
            r"(?i)(setback|coverage|height|frontage)\s*(requirement|regulation)"
        ]
    
    def chunk_document(self, extracted_data: Dict[str, Any], document_name: str) -> List[DocumentChunk]:
        """Chunk document into smaller pieces"""
        chunks = []
        pages = extracted_data.get("pages", [])
        
        for page_data in pages:
            page_num = page_data.get("page_number", 1)
            text = page_data.get("text", "")
            tables = page_data.get("tables", "")
            
            # Combine text and tables
            full_text = text + tables
            
            if not full_text.strip():
                continue
            
            # Try intelligent chunking first (by sections/regulations)
            smart_chunks = self._smart_chunk_by_sections(full_text, document_name, page_num)
            
            if smart_chunks:
                chunks.extend(smart_chunks)
            else:
                # Fallback to fixed-size chunking
                fixed_chunks = self._fixed_size_chunking(full_text, document_name, page_num)
                chunks.extend(fixed_chunks)
        
        return chunks
    
    def _smart_chunk_by_sections(self, text: str, doc_name: str, page_num: int) -> List[DocumentChunk]:
        """Intelligently chunk by detecting sections and regulations"""
        chunks = []
        
        # Split by paragraphs first
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        
        current_chunk = ""
        current_section = "General"
        chunk_id = 0
        
        for paragraph in paragraphs:
            # Check if this paragraph starts a new section
            section_match = self._detect_section_header(paragraph)
            if section_match:
                # Save current chunk if it exists
                if current_chunk.strip():
                    chunks.append(self._create_chunk(
                        f"{doc_name}_p{page_num}_c{chunk_id}",
                        doc_name,
                        page_num,
                        current_chunk.strip(),
                        current_section,
                        "regulation"
                    ))
                    chunk_id += 1
                
                # Start new chunk
                current_section = section_match
                current_chunk = paragraph + "\n\n"
            else:
                # Add to current chunk
                current_chunk += paragraph + "\n\n"
                
                # Check if chunk is getting too large
                if len(current_chunk) > self.chunk_size:
                    chunks.append(self._create_chunk(
                        f"{doc_name}_p{page_num}_c{chunk_id}",
                        doc_name,
                        page_num,
                        current_chunk.strip(),
                        current_section,
                        "regulation"
                    ))
                    chunk_id += 1
                    
                    # Start new chunk with overlap
                    overlap_text = self._get_overlap_text(current_chunk)
                    current_chunk = overlap_text
        
        # Add final chunk
        if current_chunk.strip():
            chunks.append(self._create_chunk(
                f"{doc_name}_p{page_num}_c{chunk_id}",
                doc_name,
                page_num,
                current_chunk.strip(),
                current_section,
                "regulation"
            ))
        
        return chunks
    
    def _detect_section_header(self, text: str) -> Optional[str]:
        """Detect if text is a section header"""
        for pattern in self.zoning_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        
        # Check for common header patterns
        if re.match(r"^\d+\.\d*\s+", text.strip()):
            return text.split('\n')[0].strip()[:50]
        
        return None
    
    def _fixed_size_chunking(self, text: str, doc_name: str, page_num: int) -> List[DocumentChunk]:
        """Fallback fixed-size chunking"""
        chunks = []
        words = text.split()
        
        chunk_id = 0
        start_idx = 0
        
        while start_idx < len(words):
            # Calculate end index for this chunk
            end_idx = min(start_idx + self.chunk_size, len(words))
            
            # Get chunk text
            chunk_words = words[start_idx:end_idx]
            chunk_text = " ".join(chunk_words)
            
            chunks.append(self._create_chunk(
                f"{doc_name}_p{page_num}_c{chunk_id}",
                doc_name,
                page_num,
                chunk_text,
                "General",
                "text"
            ))
            
            # Move start index with overlap
            start_idx = end_idx - self.chunk_overlap
            chunk_id += 1
        
        return chunks
    
    def _create_chunk(self, chunk_id: str, doc_name: str, page_num: int, 
                     content: str, section: str, chunk_type: str) -> DocumentChunk:
        """Create a DocumentChunk object"""
        return DocumentChunk(
            id=chunk_id,
            document_name=doc_name,
            page_number=page_num,
            content=content,
            section_title=section,
            chunk_type=chunk_type,
            metadata={
                "word_count": len(content.split()),
                "char_count": len(content),
                "contains_regulation": bool(re.search(r"(?i)(shall|must|required|minimum|maximum)", content))
            }
        )
    
    def _get_overlap_text(self, text: str) -> str:
        """Get overlap text for next chunk"""
        words = text.split()
        if len(words) <= self.chunk_overlap:
            return ""
        
        overlap_words = words[-self.chunk_overlap:]
        return " ".join(overlap_words)

class ZoningDocumentProcessor:
    """Main processor for zoning documents"""
    
    def __init__(self, data_directory: str = "data"):
        self.data_dir = Path(data_directory)
        self.extractor = PDFTextExtractor()
        self.chunker = DocumentChunker()
        self.embedding_model = None
        self.vector_store = None
        
        # Initialize embedding model if available
        if TEXT_PROCESSING_AVAILABLE:
            try:
                self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
                self.vector_store = chromadb.PersistentClient(path="./chroma_db")
                self.document_collection = self.vector_store.get_or_create_collection(
                    name="zoning_documents",
                    metadata={"description": "Processed zoning documents for Q&A"}
                )
            except Exception as e:
                logger.warning(f"Vector store initialization failed: {e}")
        
        # Document processing cache
        self.processed_documents = {}
        self.document_index = {}
        
        # Load the extracted zoning rules document
        self._load_extracted_zoning_rules()
    
    def process_all_documents(self) -> Dict[str, ProcessedDocument]:
        """Process all PDF documents in the data directory"""
        if not self.data_dir.exists():
            logger.error(f"Data directory not found: {self.data_dir}")
            return {}
        
        pdf_files = list(self.data_dir.glob("*.pdf"))
        
        if not pdf_files:
            logger.warning(f"No PDF files found in {self.data_dir}")
            return {}
        
        logger.info(f"Processing {len(pdf_files)} PDF documents...")
        
        for pdf_file in pdf_files:
            try:
                processed_doc = self.process_document(str(pdf_file))
                if processed_doc:
                    self.processed_documents[pdf_file.name] = processed_doc
                    logger.info(f"Successfully processed: {pdf_file.name}")
                else:
                    logger.warning(f"Failed to process: {pdf_file.name}")
            except Exception as e:
                logger.error(f"Error processing {pdf_file.name}: {e}")
        
        # Create document index for searching
        self._create_document_index()
        
        logger.info(f"Completed processing {len(self.processed_documents)} documents")
        return self.processed_documents
    
    def process_document(self, file_path: str) -> Optional[ProcessedDocument]:
        """Process a single document"""
        file_path = Path(file_path)
        
        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            return None
        
        # Extract text
        extracted_data = self.extractor.extract_text(str(file_path))
        if not extracted_data:
            logger.error(f"Failed to extract text from {file_path}")
            return None
        
        # Chunk document
        chunks = self.chunker.chunk_document(extracted_data, file_path.stem)
        
        if not chunks:
            logger.warning(f"No chunks created for {file_path}")
            return None
        
        # Generate embeddings for chunks
        if self.embedding_model:
            for chunk in chunks:
                try:
                    chunk.embedding = self.embedding_model.encode([chunk.content])[0].tolist()
                except Exception as e:
                    logger.warning(f"Failed to generate embedding for chunk {chunk.id}: {e}")
        
        # Add chunks to vector store
        if self.vector_store and self.document_collection:
            self._add_chunks_to_vector_store(chunks)
        
        # Create processed document
        processed_doc = ProcessedDocument(
            filename=file_path.name,
            title=extracted_data["metadata"].get("title", file_path.stem),
            total_pages=extracted_data["metadata"].get("num_pages", 0),
            chunks=chunks,
            metadata=extracted_data["metadata"],
            processing_timestamp=pd.Timestamp.now().isoformat()
        )
        
        return processed_doc
    
    def _add_chunks_to_vector_store(self, chunks: List[DocumentChunk]):
        """Add document chunks to vector store"""
        if not self.document_collection:
            return
        
        try:
            documents = [chunk.content for chunk in chunks]
            metadatas = [
                {
                    "document_name": chunk.document_name,
                    "page_number": chunk.page_number,
                    "section_title": chunk.section_title,
                    "chunk_type": chunk.chunk_type,
                    "word_count": chunk.metadata.get("word_count", 0)
                }
                for chunk in chunks
            ]
            ids = [chunk.id for chunk in chunks]
            
            self.document_collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"Added {len(chunks)} chunks to vector store")
            
        except Exception as e:
            logger.error(f"Failed to add chunks to vector store: {e}")
    
    def _create_document_index(self):
        """Create an index for document searching"""
        for doc_name, doc in self.processed_documents.items():
            # Index by document name
            self.document_index[doc_name] = doc
            
            # Index by title
            if doc.title:
                self.document_index[doc.title.lower()] = doc
            
            # Index by keywords
            keywords = self._extract_keywords(doc)
            for keyword in keywords:
                if keyword not in self.document_index:
                    self.document_index[keyword] = []
                if isinstance(self.document_index[keyword], list):
                    self.document_index[keyword].append(doc)
                else:
                    self.document_index[keyword] = [self.document_index[keyword], doc]
    
    def _extract_keywords(self, document: ProcessedDocument) -> List[str]:
        """Extract keywords from document for indexing"""
        keywords = []
        
        # Extract from filename
        filename_parts = document.filename.lower().replace('.pdf', '').split()
        keywords.extend(filename_parts)
        
        # Extract from title
        if document.title:
            title_parts = re.findall(r'\w+', document.title.lower())
            keywords.extend(title_parts)
        
        # Extract zoning-related keywords from content
        zoning_keywords = set()
        for chunk in document.chunks[:10]:  # Check first 10 chunks
            content_lower = chunk.content.lower()
            
            # Zone identifiers
            zones = re.findall(r'\b(rl\d+|rm\d+|ruc|rh)\b', content_lower)
            zoning_keywords.update(zones)
            
            # Common zoning terms
            terms = re.findall(r'\b(zoning|setback|coverage|height|frontage|bylaw|regulation)\b', content_lower)
            zoning_keywords.update(terms)
        
        keywords.extend(list(zoning_keywords))
        
        # Remove duplicates and return
        return list(set(keywords))
    
    def search_documents(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Search processed documents for relevant content"""
        if not self.document_collection:
            return self._keyword_search_documents(query, limit)
        
        try:
            # Vector search
            results = self.document_collection.query(
                query_texts=[query],
                n_results=limit
            )
            
            search_results = []
            
            if results["documents"] and results["documents"][0]:
                for i, doc in enumerate(results["documents"][0]):
                    metadata = results["metadatas"][0][i] if results["metadatas"] else {}
                    distance = results["distances"][0][i] if results["distances"] else 0.5
                    
                    search_results.append({
                        "content": doc,
                        "metadata": metadata,
                        "score": 1.0 - distance,
                        "source": "vector_search"
                    })
            
            return search_results
            
        except Exception as e:
            logger.warning(f"Vector search failed: {e}")
            return self._keyword_search_documents(query, limit)
    
    def _keyword_search_documents(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Fallback keyword search in processed documents"""
        results = []
        query_lower = query.lower()
        query_words = set(query_lower.split())
        
        for doc_name, document in self.processed_documents.items():
            for chunk in document.chunks:
                content_lower = chunk.content.lower()
                content_words = set(content_lower.split())
                
                # Calculate similarity score
                common_words = query_words.intersection(content_words)
                if common_words:
                    score = len(common_words) / len(query_words)
                    
                    results.append({
                        "content": chunk.content,
                        "metadata": {
                            "document_name": chunk.document_name,
                            "page_number": chunk.page_number,
                            "section_title": chunk.section_title,
                            "chunk_type": chunk.chunk_type
                        },
                        "score": score,
                        "source": "keyword_search"
                    })
        
        # Sort by score and limit results
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:limit]
    
    def get_document_summary(self, document_name: str) -> Optional[Dict[str, Any]]:
        """Get a summary of a specific document"""
        document = self.processed_documents.get(document_name)
        
        if not document:
            # Try partial match
            matches = [name for name in self.processed_documents.keys() 
                      if document_name.lower() in name.lower()]
            if matches:
                document = self.processed_documents[matches[0]]
            else:
                return None
        
        # Create summary
        summary = {
            "filename": document.filename,
            "title": document.title,
            "total_pages": document.total_pages,
            "total_chunks": len(document.chunks),
            "processing_timestamp": document.processing_timestamp,
            "metadata": document.metadata,
            "sections": self._get_document_sections(document),
            "key_topics": self._extract_key_topics(document)
        }
        
        return summary
    
    def _get_document_sections(self, document: ProcessedDocument) -> List[str]:
        """Get unique sections from document"""
        sections = set()
        for chunk in document.chunks:
            if chunk.section_title and chunk.section_title != "General":
                sections.add(chunk.section_title)
        
        return sorted(list(sections))
    
    def _extract_key_topics(self, document: ProcessedDocument) -> List[str]:
        """Extract key topics from document"""
        topics = set()
        
        for chunk in document.chunks:
            content_lower = chunk.content.lower()
            
            # Zone references
            zones = re.findall(r'\b(rl\d+|rm\d+|ruc|rh)\b', content_lower)
            topics.update(zones)
            
            # Key terms
            terms = re.findall(r'\b(setback|coverage|height|frontage|heritage|conservation)\b', content_lower)
            topics.update(terms)
        
        return sorted(list(topics))
    
    def answer_document_question(self, question: str, document_name: str = None) -> Dict[str, Any]:
        """Answer a question about document content"""
        # Search for relevant content
        if document_name:
            # Search within specific document
            relevant_chunks = []
            if document_name in self.processed_documents:
                document = self.processed_documents[document_name]
                for chunk in document.chunks:
                    if any(word in chunk.content.lower() for word in question.lower().split()):
                        relevant_chunks.append({
                            "content": chunk.content,
                            "metadata": {
                                "document_name": chunk.document_name,
                                "page_number": chunk.page_number,
                                "section_title": chunk.section_title
                            },
                            "score": 1.0,
                            "source": "document_specific"
                        })
            
            if not relevant_chunks:
                return {
                    "answer": f"I couldn't find information about '{question}' in the document '{document_name}'.",
                    "sources": [],
                    "confidence": 0.0
                }
        else:
            # Search across all documents
            relevant_chunks = self.search_documents(question, limit=3)
        
        if not relevant_chunks:
            return {
                "answer": "I couldn't find relevant information in the processed documents to answer your question.",
                "sources": [],
                "confidence": 0.0
            }
        
        # Create answer from relevant chunks
        answer_parts = []
        sources = []
        
        for chunk in relevant_chunks[:3]:  # Use top 3 chunks
            content = chunk["content"][:500] + "..." if len(chunk["content"]) > 500 else chunk["content"]
            answer_parts.append(content)
            
            metadata = chunk["metadata"]
            source_info = {
                "document": metadata.get("document_name", "Unknown"),
                "page": metadata.get("page_number", 0),
                "section": metadata.get("section_title", "General"),
                "score": chunk.get("score", 0.0)
            }
            sources.append(source_info)
        
        answer = f"Based on the processed documents:\n\n" + "\n\n".join(answer_parts)
        
        # Add disclaimer
        answer += "\n\n*Please refer to the original official documents for complete and authoritative information.*"
        
        return {
            "answer": answer,
            "sources": sources,
            "confidence": sum(source["score"] for source in sources) / len(sources) if sources else 0.0
        }
    
    def _load_extracted_zoning_rules(self):
        """Load the extracted zoning rules from the markdown file"""
        try:
            zoning_rules_path = self.data_dir / "oakville_zoning_rules.md"
            if zoning_rules_path.exists():
                with open(zoning_rules_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Create chunks from the zoning rules document
                chunks = self._chunk_zoning_rules_content(content)
                
                # Create a processed document for the zoning rules
                processed_doc = ProcessedDocument(
                    filename="oakville_zoning_rules.md",
                    title="Oakville Residential Zoning Rules and Regulations",
                    total_pages=1,
                    chunks=chunks,
                    metadata={
                        "title": "Oakville Residential Zoning Rules and Regulations",
                        "source": "Extracted from Town of Oakville Zoning By-law 2014-014",
                        "type": "structured_zoning_data"
                    },
                    processing_timestamp=pd.Timestamp.now().isoformat()
                )
                
                # Generate embeddings for chunks
                if self.embedding_model:
                    for chunk in chunks:
                        try:
                            chunk.embedding = self.embedding_model.encode([chunk.content])[0].tolist()
                        except Exception as e:
                            logger.warning(f"Failed to generate embedding for zoning rules chunk {chunk.id}: {e}")
                
                # Add chunks to vector store
                if self.vector_store and self.document_collection:
                    self._add_chunks_to_vector_store(chunks)
                
                # Add to processed documents
                self.processed_documents["oakville_zoning_rules.md"] = processed_doc
                
                logger.info("Successfully loaded extracted zoning rules into document processor")
                
        except Exception as e:
            logger.warning(f"Failed to load extracted zoning rules: {e}")
    
    def _chunk_zoning_rules_content(self, content: str) -> List[DocumentChunk]:
        """Create chunks from the structured zoning rules content"""
        chunks = []
        
        # Split content by major sections
        sections = content.split('\n## ')
        
        chunk_id = 0
        for i, section in enumerate(sections):
            if not section.strip():
                continue
            
            # Add back the ## prefix for sections after the first
            if i > 0:
                section = '## ' + section
            
            # Extract section title
            lines = section.split('\n')
            section_title = lines[0].replace('#', '').strip() if lines else "General"
            
            # Create subsections for large sections
            if len(section) > 2000:
                # Split by subsections (###)
                subsections = section.split('\n### ')
                for j, subsection in enumerate(subsections):
                    if not subsection.strip():
                        continue
                    
                    if j > 0:
                        subsection = '### ' + subsection
                    
                    chunk = DocumentChunk(
                        id=f"zoning_rules_chunk_{chunk_id}",
                        document_name="oakville_zoning_rules",
                        page_number=1,
                        content=subsection.strip(),
                        section_title=section_title,
                        chunk_type="regulation",
                        metadata={
                            "word_count": len(subsection.split()),
                            "char_count": len(subsection),
                            "contains_regulation": True,
                            "section_type": "zoning_rule"
                        }
                    )
                    chunks.append(chunk)
                    chunk_id += 1
            else:
                # Use the entire section as one chunk
                chunk = DocumentChunk(
                    id=f"zoning_rules_chunk_{chunk_id}",
                    document_name="oakville_zoning_rules",
                    page_number=1,
                    content=section.strip(),
                    section_title=section_title,
                    chunk_type="regulation",
                    metadata={
                        "word_count": len(section.split()),
                        "char_count": len(section),
                        "contains_regulation": True,
                        "section_type": "zoning_rule"
                    }
                )
                chunks.append(chunk)
                chunk_id += 1
        
        return chunks