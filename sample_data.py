"""
Sample data generator for testing the Automated Report Generation System
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def create_sample_excel_file():
    """Create a sample Excel file with various data types for testing."""
    
    # Create sample sales data
    np.random.seed(42)
    dates = pd.date_range(start='2023-01-01', end='2023-12-31', freq='M')
    
    sales_data = {
        'Date': dates,
        'Product': np.random.choice(['Product A', 'Product B', 'Product C', 'Product D'], len(dates)),
        'Sales_Amount': np.random.randint(10000, 100000, len(dates)),
        'Units_Sold': np.random.randint(100, 1000, len(dates)),
        'Region': np.random.choice(['North', 'South', 'East', 'West'], len(dates)),
        'Customer_Satisfaction': np.random.uniform(3.0, 5.0, len(dates)).round(1)
    }
    
    df_sales = pd.DataFrame(sales_data)
    
    # Create sample financial data
    financial_data = {
        'Quarter': ['Q1 2023', 'Q2 2023', 'Q3 2023', 'Q4 2023'],
        'Revenue': [2500000, 2800000, 3200000, 3500000],
        'Expenses': [1800000, 2000000, 2200000, 2400000],
        'Profit': [700000, 800000, 1000000, 1100000],
        'Growth_Rate': [0.0, 0.12, 0.14, 0.09]
    }
    
    df_financial = pd.DataFrame(financial_data)
    
    # Create sample market research data
    market_data = {
        'Market_Segment': ['Enterprise', 'SMB', 'Startup', 'Government', 'Education'],
        'Market_Size': [50000000, 30000000, 15000000, 8000000, 12000000],
        'Growth_Potential': [0.15, 0.25, 0.35, 0.10, 0.20],
        'Competition_Level': ['High', 'Medium', 'Low', 'Very High', 'Medium'],
        'Customer_Count': [500, 1200, 800, 200, 600]
    }
    
    df_market = pd.DataFrame(market_data)
    
    # Create Excel file with multiple sheets
    output_file = os.path.join('data', 'sample_business_data.xlsx')
    
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        df_sales.to_excel(writer, sheet_name='Sales_Data', index=False)
        df_financial.to_excel(writer, sheet_name='Financial_Data', index=False)
        df_market.to_excel(writer, sheet_name='Market_Research', index=False)
    
    print(f"Sample Excel file created: {output_file}")
    return output_file

def create_sample_word_content():
    """Create sample Word document content for testing."""
    
    content = """
    BUSINESS INTELLIGENCE REPORT
    
    EXECUTIVE SUMMARY
    
    This comprehensive business intelligence report analyzes our company's performance across multiple dimensions including sales, financial metrics, and market positioning. The analysis reveals strong growth trends and identifies key opportunities for strategic expansion.
    
    KEY FINDINGS
    
    1. Sales Performance: Our sales have shown consistent growth throughout 2023, with Q4 achieving the highest revenue of $3.5M.
    
    2. Market Position: We maintain a strong position in the Enterprise segment with 50% market share, while showing significant growth potential in the SMB sector.
    
    3. Financial Health: Profit margins have improved from 28% in Q1 to 31% in Q4, indicating operational efficiency gains.
    
    4. Customer Satisfaction: Average customer satisfaction scores have remained above 4.0 throughout the year, with Product A leading at 4.7.
    
    STRATEGIC RECOMMENDATIONS
    
    Based on our analysis, we recommend the following strategic initiatives:
    
    - Expand SMB market presence through targeted marketing campaigns
    - Invest in Product A development to capitalize on high customer satisfaction
    - Implement cost optimization measures to further improve profit margins
    - Explore new market segments with high growth potential
    
    RISK ASSESSMENT
    
    Key risks identified include:
    - Increased competition in the Enterprise segment
    - Economic uncertainty affecting customer spending
    - Technology disruption in our core product areas
    - Regulatory changes impacting market access
    
    CONCLUSION
    
    Our business shows strong fundamentals with significant growth opportunities. By implementing the recommended strategic initiatives and managing identified risks, we are well-positioned for continued success in 2024.
    """
    
    return content.strip()

if __name__ == "__main__":
    # Create sample data files
    create_sample_excel_file()
    print("Sample data generation completed!")
    print("You can now use these files to test the Automated Report Generation System.")

