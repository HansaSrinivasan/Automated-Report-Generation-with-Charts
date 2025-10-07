"""
Document Processor Module
Handles extraction of text and tables from PDF, Word, and Excel files.
"""

import os
import pandas as pd
import pdfplumber
from docx import Document
import openpyxl
from typing import Dict, List, Any
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentProcessor:
    """
    A class to process various document types and extract text and tabular data.
    
    Supported formats:
    - PDF files (using pdfplumber)
    - Word documents (using python-docx)
    - Excel files (using openpyxl and pandas)
    """
    
    def __init__(self):
        """Initialize the DocumentProcessor."""
        self.supported_formats = ['.pdf', '.docx', '.xlsx', '.xls']
        logger.info("DocumentProcessor initialized")
    
    def process_document(self, file_path: str) -> Dict[str, Any]:
        """
        Process a document and extract text and tables.
        
        Args:
            file_path (str): Path to the document file
            
        Returns:
            Dict[str, Any]: Dictionary containing extracted text, tables, and metadata
        """
        try:
            file_extension = os.path.splitext(file_path)[1].lower()
            
            if file_extension not in self.supported_formats:
                raise ValueError(f"Unsupported file format: {file_extension}")
            
            logger.info(f"Processing document: {os.path.basename(file_path)}")
            
            if file_extension == '.pdf':
                return self._process_pdf(file_path)
            elif file_extension == '.docx':
                return self._process_word(file_path)
            elif file_extension in ['.xlsx', '.xls']:
                return self._process_excel(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
                
        except Exception as e:
            logger.error(f"Error processing document {file_path}: {str(e)}")
            return {
                'text': '',
                'tables': [],
                'metadata': {'error': str(e), 'file_type': 'unknown'},
                'success': False
            }
    
    def _process_pdf(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text and tables from PDF files.
        
        Args:
            file_path (str): Path to the PDF file
            
        Returns:
            Dict[str, Any]: Extracted content from PDF
        """
        text_content = []
        tables = []
        metadata = {'file_type': 'pdf', 'pages': 0}
        
        try:
            with pdfplumber.open(file_path) as pdf:
                metadata['pages'] = len(pdf.pages)
                
                for page_num, page in enumerate(pdf.pages):
                    # Extract text from each page
                    page_text = page.extract_text()
                    if page_text:
                        text_content.append(f"--- Page {page_num + 1} ---\n{page_text}")
                    
                    # Extract tables from each page
                    page_tables = page.extract_tables()
                    for table_num, table in enumerate(page_tables):
                        if table and len(table) > 1:  # Ensure table has data
                            # Convert table to DataFrame for easier handling
                            df = pd.DataFrame(table[1:], columns=table[0])
                            tables.append({
                                'page': page_num + 1,
                                'table_number': table_num + 1,
                                'dataframe': df,
                                'raw_data': table
                            })
                
                # Combine all text
                full_text = '\n\n'.join(text_content)
                
                logger.info(f"PDF processed: {len(text_content)} pages, {len(tables)} tables")
                
                return {
                    'text': full_text,
                    'tables': tables,
                    'metadata': metadata,
                    'success': True
                }
                
        except Exception as e:
            logger.error(f"Error processing PDF {file_path}: {str(e)}")
            return {
                'text': '',
                'tables': [],
                'metadata': {'error': str(e), 'file_type': 'pdf'},
                'success': False
            }
    
    def _process_word(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text and tables from Word documents.
        
        Args:
            file_path (str): Path to the Word document
            
        Returns:
            Dict[str, Any]: Extracted content from Word document
        """
        try:
            doc = Document(file_path)
            text_content = []
            tables = []
            metadata = {'file_type': 'docx', 'paragraphs': 0, 'tables': 0}
            
            # Extract text from paragraphs
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_content.append(paragraph.text)
            
            metadata['paragraphs'] = len(text_content)
            
            # Extract tables
            for table_num, table in enumerate(doc.tables):
                table_data = []
                for row in table.rows:
                    row_data = [cell.text.strip() for cell in row.cells]
                    table_data.append(row_data)
                
                if table_data and len(table_data) > 1:
                    # Convert to DataFrame
                    df = pd.DataFrame(table_data[1:], columns=table_data[0])
                    tables.append({
                        'table_number': table_num + 1,
                        'dataframe': df,
                        'raw_data': table_data
                    })
            
            metadata['tables'] = len(tables)
            
            # Combine all text
            full_text = '\n\n'.join(text_content)
            
            logger.info(f"Word document processed: {len(text_content)} paragraphs, {len(tables)} tables")
            
            return {
                'text': full_text,
                'tables': tables,
                'metadata': metadata,
                'success': True
            }
            
        except Exception as e:
            logger.error(f"Error processing Word document {file_path}: {str(e)}")
            return {
                'text': '',
                'tables': [],
                'metadata': {'error': str(e), 'file_type': 'docx'},
                'success': False
            }
    
    def _process_excel(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text and tables from Excel files.
        
        Args:
            file_path (str): Path to the Excel file
            
        Returns:
            Dict[str, Any]: Extracted content from Excel file
        """
        try:
            # Read all sheets from Excel file using a context manager to avoid file locks on Windows
            text_content = []
            tables = []
            metadata = {'file_type': 'excel', 'sheets': [], 'total_tables': 0}

            with pd.ExcelFile(file_path) as xls:
                sheet_names = list(xls.sheet_names)
                for sheet_name in sheet_names:
                    metadata['sheets'].append(sheet_name)

                    # Read each sheet as DataFrame from the same file handle
                    df = xls.parse(sheet_name=sheet_name)

                    # Add sheet info to text content
                    text_content.append(f"--- Sheet: {sheet_name} ---")

                    # Convert DataFrame to text representation
                    if not df.empty:
                        # Add column names
                        text_content.append(f"Columns: {', '.join(df.columns.astype(str))}")

                        # Add sample data (first 5 rows)
                        sample_data = df.head(5).to_string(index=False)
                        text_content.append(f"Sample Data:\n{sample_data}")

                        # Store as table
                        tables.append({
                            'sheet_name': sheet_name,
                            'table_number': len(tables) + 1,
                            'dataframe': df,
                            'raw_data': df.values.tolist()
                        })

            metadata['total_tables'] = len(tables)

            # Combine all text
            full_text = '\n\n'.join(text_content)

            logger.info(f"Excel file processed: {len(metadata['sheets'])} sheets, {len(tables)} tables")

            return {
                'text': full_text,
                'tables': tables,
                'metadata': metadata,
                'success': True
            }
            
        except Exception as e:
            logger.error(f"Error processing Excel file {file_path}: {str(e)}")
            return {
                'text': '',
                'tables': [],
                'metadata': {'error': str(e), 'file_type': 'excel'},
                'success': False
            }
    
    def extract_numeric_data(self, tables: List[Dict]) -> List[Dict]:
        """
        Extract numeric data from tables for chart generation.
        
        Args:
            tables (List[Dict]): List of table dictionaries
            
        Returns:
            List[Dict]: List of numeric data dictionaries
        """
        numeric_data = []
        
        for table in tables:
            if 'dataframe' in table:
                df = table['dataframe']
                
                # Find numeric columns
                numeric_columns = df.select_dtypes(include=['number']).columns.tolist()
                
                if numeric_columns:
                    numeric_data.append({
                        'table_info': table,
                        'numeric_columns': numeric_columns,
                        'data': df[numeric_columns]
                    })
        
        return numeric_data
    
    def get_document_summary(self, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a summary of the extracted document data.
        
        Args:
            extracted_data (Dict[str, Any]): Extracted document data
            
        Returns:
            Dict[str, Any]: Summary statistics
        """
        summary = {
            'text_length': len(extracted_data.get('text', '')),
            'table_count': len(extracted_data.get('tables', [])),
            'metadata': extracted_data.get('metadata', {}),
            'success': extracted_data.get('success', False)
        }
        
        # Add word count
        if extracted_data.get('text'):
            summary['word_count'] = len(extracted_data['text'].split())
        
        # Add table details
        if extracted_data.get('tables'):
            summary['table_details'] = []
            for table in extracted_data['tables']:
                if 'dataframe' in table:
                    df = table['dataframe']
                    summary['table_details'].append({
                        'rows': len(df),
                        'columns': len(df.columns),
                        'numeric_columns': len(df.select_dtypes(include=['number']).columns)
                    })
        
        return summary
