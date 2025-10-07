"""
Chart Generator Module
Automatically generates charts and visualizations from tabular data.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
import logging
from datetime import datetime
import warnings

# Suppress warnings
warnings.filterwarnings('ignore')

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ChartGenerator:
    """
    A class to automatically generate charts and visualizations from tabular data.
    
    Features:
    - Automatic chart type detection based on data characteristics
    - Support for various chart types (bar, line, pie, scatter, etc.)
    - Interactive Plotly charts
    - Statistical analysis and insights
    - Customizable styling and themes
    """
    
    def __init__(self, theme: str = "plotly_white"):
        """
        Initialize the ChartGenerator.
        
        Args:
            theme (str): Plotly theme to use
        """
        self.theme = theme
        self.chart_count = 0
        logger.info("ChartGenerator initialized")
    
    def generate_charts_from_tables(self, tables: List[Dict], source_name: str = "Unknown") -> List[Dict]:
        """
        Generate charts from a list of tables.
        
        Args:
            tables (List[Dict]): List of table dictionaries
            source_name (str): Name of the data source
            
        Returns:
            List[Dict]: List of generated chart dictionaries
        """
        charts = []
        
        for table in tables:
            if 'dataframe' in table and not table['dataframe'].empty:
                try:
                    df = table['dataframe']
                    table_charts = self._generate_charts_for_dataframe(df, source_name, table)
                    charts.extend(table_charts)
                except Exception as e:
                    logger.error(f"Error generating charts for table: {str(e)}")
                    continue
        
        logger.info(f"Generated {len(charts)} charts from {len(tables)} tables")
        return charts

    def select_top_charts(self, charts: List[Dict], max_count: int = 7) -> List[Dict]:
        """
        Select up to max_count charts that are likely the most meaningful.

        Heuristics:
        - Prefer correlation heatmaps (broad relationships)
        - Prefer bar/line charts over pie/histogram when more informative
        - Prefer charts with more data points
        - Ensure diversity: avoid returning many of the same type
        """
        if not charts:
            return []

        # Score charts
        def score(chart: Dict[str, Any]) -> float:
            base = 0.0
            ctype = chart.get('chart_type', '')
            fig = chart.get('figure')
            # Chart type priority
            priority = {
                'correlation_heatmap': 5.0,
                'line_chart': 4.0,
                'bar_chart': 3.5,
                'scatter_plot': 3.0,
                'box_plot': 2.5,
                'histogram': 2.0,
                'pie_chart': 1.0,
            }
            base += priority.get(ctype, 0.5)
            # Prefer charts with more traces/data
            try:
                num_traces = len(fig.data) if hasattr(fig, 'data') else 1
                base += min(num_traces, 5) * 0.2
            except Exception:
                pass
            # Prefer unique titles
            title_len = len((chart.get('title') or '').strip())
            base += min(title_len / 50.0, 1.0) * 0.2
            return base

        scored = sorted(charts, key=score, reverse=True)

        # Enforce diversity by limiting repeats per chart type
        type_counts: Dict[str, int] = {}
        selected: List[Dict] = []
        for c in scored:
            ctype = c.get('chart_type', 'unknown')
            if type_counts.get(ctype, 0) >= 3:  # cap duplicates per type
                continue
            selected.append(c)
            type_counts[ctype] = type_counts.get(ctype, 0) + 1
            if len(selected) >= max_count:
                break

        return selected
    
    def _generate_charts_for_dataframe(self, df: pd.DataFrame, source_name: str, 
                                     table_info: Dict) -> List[Dict]:
        """Generate appropriate charts for a DataFrame."""
        charts = []
        
        # Clean the DataFrame
        df_clean = self._clean_dataframe(df)
        
        if df_clean.empty:
            return charts
        
        # Get numeric columns
        numeric_cols = df_clean.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df_clean.select_dtypes(include=['object', 'category']).columns.tolist()
        
        # Generate different types of charts based on data characteristics
        if len(numeric_cols) >= 2:
            # Correlation heatmap
            if len(numeric_cols) > 2:
                corr_chart = self._create_correlation_heatmap(df_clean[numeric_cols], source_name, table_info)
                if corr_chart:
                    charts.append(corr_chart)
            
            # Scatter plot for two numeric variables
            if len(numeric_cols) >= 2:
                scatter_chart = self._create_scatter_plot(df_clean, numeric_cols, source_name, table_info)
                if scatter_chart:
                    charts.append(scatter_chart)
        
        # Bar charts for categorical data
        if categorical_cols and numeric_cols:
            for cat_col in categorical_cols[:2]:  # Limit to first 2 categorical columns
                for num_col in numeric_cols[:2]:  # Limit to first 2 numeric columns
                    bar_chart = self._create_bar_chart(df_clean, cat_col, num_col, source_name, table_info)
                    if bar_chart:
                        charts.append(bar_chart)
        
        # Line chart for time series data
        if self._is_time_series(df_clean):
            line_chart = self._create_line_chart(df_clean, numeric_cols, source_name, table_info)
            if line_chart:
                charts.append(line_chart)
        
        # Pie chart for categorical data with counts
        if categorical_cols and len(df_clean) <= 20:  # Only for small datasets
            pie_chart = self._create_pie_chart(df_clean, categorical_cols[0], source_name, table_info)
            if pie_chart:
                charts.append(pie_chart)
        
        # Histogram for numeric data distribution
        if numeric_cols:
            hist_chart = self._create_histogram(df_clean, numeric_cols[0], source_name, table_info)
            if hist_chart:
                charts.append(hist_chart)
        
        # Box plot for numeric data
        if len(numeric_cols) >= 1 and len(df_clean) > 10:
            box_chart = self._create_box_plot(df_clean, numeric_cols, source_name, table_info)
            if box_chart:
                charts.append(box_chart)
        
        return charts
    
    def _clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and prepare DataFrame for charting."""
        df_clean = df.copy()
        
        # Remove completely empty rows and columns
        df_clean = df_clean.dropna(how='all').dropna(axis=1, how='all')
        
        # Convert object columns to numeric where possible
        for col in df_clean.columns:
            if df_clean[col].dtype == 'object':
                # Try to convert to numeric
                try:
                    df_clean[col] = pd.to_numeric(df_clean[col], errors='ignore')
                except:
                    pass
        
        # Remove rows with all NaN values
        df_clean = df_clean.dropna(how='all')
        
        return df_clean
    
    def _is_time_series(self, df: pd.DataFrame) -> bool:
        """Check if DataFrame contains time series data."""
        # Look for common date/time column names
        time_keywords = ['date', 'time', 'year', 'month', 'day', 'quarter', 'period']
        
        for col in df.columns:
            if any(keyword in col.lower() for keyword in time_keywords):
                try:
                    pd.to_datetime(df[col])
                    return True
                except:
                    continue
        
        return False
    
    def _create_correlation_heatmap(self, df: pd.DataFrame, source_name: str, 
                                  table_info: Dict) -> Optional[Dict]:
        """Create a correlation heatmap for numeric columns."""
        try:
            if len(df.columns) < 2:
                return None
            
            # Calculate correlation matrix
            corr_matrix = df.corr()
            
            # Create heatmap
            fig = px.imshow(
                corr_matrix,
                text_auto=True,
                aspect="auto",
                title=f"Correlation Matrix - {source_name}",
                color_continuous_scale='RdBu_r'
            )
            
            fig.update_layout(
                title_x=0.5,
                font_size=12,
                height=400
            )
            
            self.chart_count += 1
            return {
                'title': f"Correlation Matrix - {source_name}",
                'figure': fig,
                'chart_type': 'correlation_heatmap',
                'source': source_name,
                'table_info': table_info
            }
            
        except Exception as e:
            logger.error(f"Error creating correlation heatmap: {str(e)}")
            return None
    
    def _create_scatter_plot(self, df: pd.DataFrame, numeric_cols: List[str], 
                           source_name: str, table_info: Dict) -> Optional[Dict]:
        """Create a scatter plot for two numeric variables."""
        try:
            if len(numeric_cols) < 2:
                return None
            
            x_col, y_col = numeric_cols[0], numeric_cols[1]
            
            fig = px.scatter(
                df,
                x=x_col,
                y=y_col,
                title=f"Scatter Plot: {x_col} vs {y_col} - {source_name}",
                labels={x_col: x_col.replace('_', ' ').title(), 
                       y_col: y_col.replace('_', ' ').title()}
            )
            
            fig.update_layout(
                title_x=0.5,
                font_size=12,
                height=400
            )
            
            self.chart_count += 1
            return {
                'title': f"Scatter Plot: {x_col} vs {y_col}",
                'figure': fig,
                'chart_type': 'scatter_plot',
                'source': source_name,
                'table_info': table_info
            }
            
        except Exception as e:
            logger.error(f"Error creating scatter plot: {str(e)}")
            return None
    
    def _create_bar_chart(self, df: pd.DataFrame, cat_col: str, num_col: str, 
                         source_name: str, table_info: Dict) -> Optional[Dict]:
        """Create a bar chart for categorical vs numeric data."""
        try:
            # Group by categorical column and aggregate numeric column
            grouped = df.groupby(cat_col)[num_col].sum().reset_index()
            
            # Sort by numeric values
            grouped = grouped.sort_values(num_col, ascending=False)
            
            fig = px.bar(
                grouped,
                x=cat_col,
                y=num_col,
                title=f"Bar Chart: {cat_col} vs {num_col} - {source_name}",
                labels={cat_col: cat_col.replace('_', ' ').title(), 
                       num_col: num_col.replace('_', ' ').title()}
            )
            
            fig.update_layout(
                title_x=0.5,
                font_size=12,
                height=400,
                xaxis_tickangle=-45
            )
            
            self.chart_count += 1
            return {
                'title': f"Bar Chart: {cat_col} vs {num_col}",
                'figure': fig,
                'chart_type': 'bar_chart',
                'source': source_name,
                'table_info': table_info
            }
            
        except Exception as e:
            logger.error(f"Error creating bar chart: {str(e)}")
            return None
    
    def _create_line_chart(self, df: pd.DataFrame, numeric_cols: List[str], 
                          source_name: str, table_info: Dict) -> Optional[Dict]:
        """Create a line chart for time series data."""
        try:
            if not numeric_cols:
                return None
            
            # Find time column
            time_col = None
            for col in df.columns:
                if any(keyword in col.lower() for keyword in ['date', 'time', 'year', 'month']):
                    try:
                        pd.to_datetime(df[col])
                        time_col = col
                        break
                    except:
                        continue
            
            if not time_col:
                return None
            
            # Create line chart
            fig = px.line(
                df,
                x=time_col,
                y=numeric_cols[0],
                title=f"Line Chart: {numeric_cols[0]} over Time - {source_name}",
                labels={time_col: time_col.replace('_', ' ').title(), 
                       numeric_cols[0]: numeric_cols[0].replace('_', ' ').title()}
            )
            
            fig.update_layout(
                title_x=0.5,
                font_size=12,
                height=400
            )
            
            self.chart_count += 1
            return {
                'title': f"Line Chart: {numeric_cols[0]} over Time",
                'figure': fig,
                'chart_type': 'line_chart',
                'source': source_name,
                'table_info': table_info
            }
            
        except Exception as e:
            logger.error(f"Error creating line chart: {str(e)}")
            return None
    
    def _create_pie_chart(self, df: pd.DataFrame, cat_col: str, 
                         source_name: str, table_info: Dict) -> Optional[Dict]:
        """Create a pie chart for categorical data."""
        try:
            # Count values
            value_counts = df[cat_col].value_counts()
            
            if len(value_counts) > 10:  # Too many categories for pie chart
                return None
            
            fig = px.pie(
                values=value_counts.values,
                names=value_counts.index,
                title=f"Pie Chart: Distribution of {cat_col} - {source_name}"
            )
            
            fig.update_layout(
                title_x=0.5,
                font_size=12,
                height=400
            )
            
            self.chart_count += 1
            return {
                'title': f"Pie Chart: Distribution of {cat_col}",
                'figure': fig,
                'chart_type': 'pie_chart',
                'source': source_name,
                'table_info': table_info
            }
            
        except Exception as e:
            logger.error(f"Error creating pie chart: {str(e)}")
            return None
    
    def _create_histogram(self, df: pd.DataFrame, num_col: str, 
                         source_name: str, table_info: Dict) -> Optional[Dict]:
        """Create a histogram for numeric data distribution."""
        try:
            fig = px.histogram(
                df,
                x=num_col,
                title=f"Histogram: Distribution of {num_col} - {source_name}",
                labels={num_col: num_col.replace('_', ' ').title()}
            )
            
            fig.update_layout(
                title_x=0.5,
                font_size=12,
                height=400
            )
            
            self.chart_count += 1
            return {
                'title': f"Histogram: Distribution of {num_col}",
                'figure': fig,
                'chart_type': 'histogram',
                'source': source_name,
                'table_info': table_info
            }
            
        except Exception as e:
            logger.error(f"Error creating histogram: {str(e)}")
            return None
    
    def _create_box_plot(self, df: pd.DataFrame, numeric_cols: List[str], 
                        source_name: str, table_info: Dict) -> Optional[Dict]:
        """Create a box plot for numeric data."""
        try:
            if not numeric_cols:
                return None
            
            # Create box plot for first numeric column
            fig = px.box(
                df,
                y=numeric_cols[0],
                title=f"Box Plot: {numeric_cols[0]} - {source_name}",
                labels={numeric_cols[0]: numeric_cols[0].replace('_', ' ').title()}
            )
            
            fig.update_layout(
                title_x=0.5,
                font_size=12,
                height=400
            )
            
            self.chart_count += 1
            return {
                'title': f"Box Plot: {numeric_cols[0]}",
                'figure': fig,
                'chart_type': 'box_plot',
                'source': source_name,
                'table_info': table_info
            }
            
        except Exception as e:
            logger.error(f"Error creating box plot: {str(e)}")
            return None
    
    def create_custom_chart(self, df: pd.DataFrame, chart_type: str, 
                           x_col: str = None, y_col: str = None, 
                           title: str = None) -> Optional[Dict]:
        """
        Create a custom chart with specified parameters.
        
        Args:
            df (pd.DataFrame): DataFrame to plot
            chart_type (str): Type of chart to create
            x_col (str): X-axis column name
            y_col (str): Y-axis column name
            title (str): Chart title
            
        Returns:
            Optional[Dict]: Chart dictionary or None if failed
        """
        try:
            if chart_type == 'bar' and x_col and y_col:
                fig = px.bar(df, x=x_col, y=y_col, title=title or f"Bar Chart: {x_col} vs {y_col}")
            elif chart_type == 'line' and x_col and y_col:
                fig = px.line(df, x=x_col, y=y_col, title=title or f"Line Chart: {x_col} vs {y_col}")
            elif chart_type == 'scatter' and x_col and y_col:
                fig = px.scatter(df, x=x_col, y=y_col, title=title or f"Scatter Plot: {x_col} vs {y_col}")
            elif chart_type == 'pie' and x_col:
                value_counts = df[x_col].value_counts()
                fig = px.pie(values=value_counts.values, names=value_counts.index, 
                           title=title or f"Pie Chart: {x_col}")
            else:
                logger.warning(f"Unsupported chart type or missing columns: {chart_type}")
                return None
            
            fig.update_layout(title_x=0.5, font_size=12, height=400)
            
            self.chart_count += 1
            return {
                'title': title or f"{chart_type.title()} Chart",
                'figure': fig,
                'chart_type': chart_type,
                'source': 'Custom',
                'table_info': {}
            }
            
        except Exception as e:
            logger.error(f"Error creating custom chart: {str(e)}")
            return None
    
    def get_chart_summary(self, charts: List[Dict]) -> Dict[str, Any]:
        """
        Generate a summary of the created charts.
        
        Args:
            charts (List[Dict]): List of chart dictionaries
            
        Returns:
            Dict[str, Any]: Chart summary
        """
        if not charts:
            return {'total_charts': 0, 'chart_types': {}, 'sources': []}
        
        chart_types = {}
        sources = []
        
        for chart in charts:
            chart_type = chart.get('chart_type', 'unknown')
            chart_types[chart_type] = chart_types.get(chart_type, 0) + 1
            
            source = chart.get('source', 'unknown')
            if source not in sources:
                sources.append(source)
        
        return {
            'total_charts': len(charts),
            'chart_types': chart_types,
            'sources': sources,
            'success_rate': len(charts) / max(1, self.chart_count) * 100
        }
