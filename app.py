"""
Automated Report Generation System - Main Streamlit Application
This is the main entry point for the report generation system.
"""

import streamlit as st
import os
import tempfile
from datetime import datetime
import pandas as pd
import time
import plotly.express as px
import plotly.graph_objects as go

# Import our custom modules
from document_processor import DocumentProcessor
from web_scraper import WebScraper
from ai_summarizer import AISummarizer
from chart_generator import ChartGenerator
from report_exporter import ReportExporter

# Configure Streamlit page
st.set_page_config(
    page_title="Automated Report Generator",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    """Main function to run the Streamlit application."""
    
    # Initialize session state
    if 'report_data' not in st.session_state:
        st.session_state.report_data = {}
    if 'generated_charts' not in st.session_state:
        st.session_state.generated_charts = []
    
    # Main title and description
    st.title("📊 Automated Report Generation System")
    st.markdown("""
    Upload your documents (PDF, Word, Excel) and let AI generate comprehensive reports with insights, charts, and analysis.
    """)
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Key input
        openai_api_key = st.text_input(
            "GROQ API Key", 
            type="password",
            help="Enter your GROQ API key for AI-powered summarization"
        )
        
        # Language selection removed per requirements
        
        # Web scraping toggle
        enable_web_scraping = st.checkbox(
            "Enable Web Scraping",
            value=True,
            help="Fetch additional information from the web"
        )
        
        # Chart generation toggle
        enable_charts = st.checkbox(
            "Generate Charts",
            value=True,
            help="Automatically generate charts from numeric data"
        )
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("📁 Upload Documents")
        
        # File uploader
        uploaded_files = st.file_uploader(
            "Choose files to analyze",
            type=['pdf', 'docx', 'xlsx', 'xls'],
            accept_multiple_files=True,
            help="Upload PDF, Word, or Excel files for analysis"
        )
        
        # Natural language input
        st.subheader("💬 Natural Language Query (Optional)")
        natural_query = st.text_area(
            "Describe what kind of report you want to generate",
            placeholder="e.g., 'Generate a market trend report on renewable energy for 2025'",
            height=100
        )
    
    with col2:
        st.header("🎯 Quick Actions")
        
        # Generate report button
        if st.button("🚀 Generate Report", type="primary", use_container_width=True):
            if not uploaded_files and not natural_query:
                st.error("Please upload files or enter a natural language query!")
            elif not openai_api_key:
                st.error("Please enter your GROQ API key!")
            else:
                generate_report(uploaded_files, natural_query, openai_api_key, 
                              enable_web_scraping, enable_charts)
        
        # Clear data button
        if st.button("🗑️ Clear All Data", use_container_width=True):
            clear_session_data()
    
    # Display uploaded files info
    if uploaded_files:
        st.subheader("📋 Uploaded Files")
        for i, file in enumerate(uploaded_files):
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.write(f"**{i+1}.** {file.name}")
            with col2:
                st.write(f"Size: {file.size / 1024:.1f} KB")
            with col3:
                st.write(f"Type: {file.name.split('.')[-1].upper()}")
    
    # Display generated content
    if st.session_state.report_data:
        display_generated_content()
    
    # Display charts
    if st.session_state.generated_charts:
        display_charts()

def generate_report(uploaded_files, natural_query, api_key, 
                   enable_web, enable_charts):
    """Generate the complete report using all modules."""
    
    with st.spinner("🔄 Generating report... This may take a few minutes."):
        try:
            # Initialize processors
            doc_processor = DocumentProcessor()
            web_scraper = WebScraper()
            ai_summarizer = AISummarizer(api_key)
            chart_generator = ChartGenerator()
            report_exporter = ReportExporter()
            
            # Step 1: Process uploaded documents
            extracted_data = {}
            if uploaded_files:
                st.info("📄 Processing uploaded documents...")
                for file in uploaded_files:
                    # Save uploaded file temporarily
                    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file.name.split('.')[-1]}") as tmp_file:
                        tmp_file.write(file.getvalue())
                        tmp_file_path = tmp_file.name
                    
                    # Process the document
                    file_data = doc_processor.process_document(tmp_file_path)
                    extracted_data[file.name] = file_data
                    
                    # Clean up temporary file with retry (Windows can lock files briefly)
                    for _ in range(5):
                        try:
                            os.unlink(tmp_file_path)
                            break
                        except PermissionError:
                            time.sleep(0.2)
                    else:
                        # If still locked, leave it for OS temp cleanup
                        pass
            
            # Step 2: Web scraping (if enabled)
            web_data = ""
            if enable_web and (natural_query or any('text' in data for data in extracted_data.values())):
                st.info("🌐 Fetching additional web information...")
                search_query = natural_query or " ".join([data.get('text', '')[:100] for data in extracted_data.values()])
                web_data = web_scraper.scrape_related_content(search_query)
            
            # Step 3: Combine all text data
            all_text = ""
            if extracted_data:
                all_text += "\n\n".join([data.get('text', '') for data in extracted_data.values()])
            if web_data:
                all_text += f"\n\nWeb Information:\n{web_data}"
            if natural_query:
                all_text += f"\n\nUser Query: {natural_query}"
            
            # Step 4: AI Summarization
            st.info("🤖 Generating AI insights and summaries...")
            ai_insights = ai_summarizer.generate_report_sections(
                all_text, natural_query=natural_query
            )
            
            # Step 5: Generate charts (if enabled)
            charts = []
            if enable_charts:
                st.info("📊 Generating charts from data...")
                for file_name, data in extracted_data.items():
                    if 'tables' in data and data['tables']:
                        file_charts = chart_generator.generate_charts_from_tables(
                            data['tables'], file_name
                        )
                        charts.extend(file_charts)

                # Select top 7 meaningful charts
                charts = chart_generator.select_top_charts(charts, max_count=7)
            
            # Step 6: Store results in session state
            st.session_state.report_data = {
                'extracted_data': extracted_data,
                'web_data': web_data,
                'ai_insights': ai_insights,
                'metadata': {
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'file_count': len(uploaded_files) if uploaded_files else 0
                }
            }
            st.session_state.generated_charts = charts
            
            st.success("✅ Report generated successfully!")
            
            # Step 7: Generate and provide download link
            st.info("📄 Generating PDF report...")
            pdf_path = report_exporter.create_pdf_report(
                st.session_state.report_data, 
                st.session_state.generated_charts
            )
            
            # Provide download button
            with open(pdf_path, "rb") as pdf_file:
                st.download_button(
                    label="📥 Download PDF Report",
                    data=pdf_file.read(),
                    file_name=f"generated_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            
        except Exception as e:
            st.error(f"❌ Error generating report: {str(e)}")
            st.exception(e)

def display_generated_content():
    """Display the generated report content in the UI."""
    
    st.header("📋 Generated Report Content")
    
    # Display AI insights
    if 'ai_insights' in st.session_state.report_data:
        insights = st.session_state.report_data['ai_insights']
        
        # Create tabs for different sections
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 Executive Summary", "🔍 Key Insights", "💡 Recommendations", 
            "⚠️ Risks", "📚 References"
        ])
        
        with tab1:
            st.write(insights.get('executive_summary', 'No executive summary generated.'))
        
        with tab2:
            st.write(insights.get('key_insights', 'No key insights generated.'))
        
        with tab3:
            st.write(insights.get('recommendations', 'No recommendations generated.'))
        
        with tab4:
            st.write(insights.get('risks', 'No risks identified.'))
        
        with tab5:
            st.write(insights.get('references', 'No references available.'))

def display_charts():
    """Display generated charts in the UI."""
    
    st.header("📊 Generated Charts")
    
    for i, chart in enumerate(st.session_state.generated_charts):
        st.subheader(f"Chart {i+1}: {chart.get('title', 'Untitled')}")
        # Provide a unique key to avoid StreamlitDuplicateElementId
        st.plotly_chart(chart['figure'], use_container_width=True, key=f"plotly-chart-{i}-{chart.get('title','')}")

def clear_session_data():
    """Clear all session state data."""
    st.session_state.report_data = {}
    st.session_state.generated_charts = []
    st.rerun()

if __name__ == "__main__":
    main()
