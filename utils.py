import pandas as pd
import io
import os
import json
import google.generativeai as genai
import traceback

def load_data(uploaded_file):
    """Load data from uploaded file."""
    try:
        if uploaded_file.name.endswith('.csv'):
            return pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith('.xlsx'):
            return pd.read_excel(uploaded_file)
        else:
            return None
    except Exception as e:
        return None

def load_sample_data():
    """Load a sample dataset (Iris dataset or similar) for demonstration."""
    url = "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/sales.csv"
    try:
        # We will use a mock sales dataset if available, otherwise fallback to titanic
        return pd.read_csv("https://raw.githubusercontent.com/mwaskom/seaborn-data/master/titanic.csv")
    except Exception:
        # Create a dummy dataframe if network fails
        data = {
            'Date': pd.date_range(start='1/1/2023', periods=100),
            'Product': ['A', 'B', 'C', 'D'] * 25,
            'Sales': [x * 100 for x in range(100)],
            'Region': ['North', 'South', 'East', 'West'] * 25
        }
        return pd.DataFrame(data)

def get_data_overview(df):
    """Return shape, columns, and data types."""
    overview = {
        'rows': df.shape[0],
        'columns': df.shape[1],
        'dtypes': df.dtypes.astype(str).to_dict(),
        'missing_values': df.isnull().sum().to_dict(),
        'duplicates': df.duplicated().sum()
    }
    return overview

def generate_insights(df, api_key):
    """Generate automatic insights using Gemini."""
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Prepare data summary for the prompt
        summary = df.describe(include='all').to_string()
        cols = ", ".join(df.columns)
        
        prompt = f"""
        You are an expert AI Data Analyst. Analyze the following dataset summary and provide 3-5 key insights.
        Keep them concise and actionable.
        
        Columns: {cols}
        
        Summary statistics:
        {summary[:1000]} # Limiting chars to save tokens
        
        Provide the insights as a markdown bulleted list.
        """
        
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error generating insights: {str(e)}"

def execute_natural_language_query(df, query, api_key):
    """
    Converts a natural language query into pandas code, executes it, and returns the result.
    """
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        df_head = df.head(3).to_string()
        columns_info = str(df.dtypes)
        
        prompt = f"""
        You are a python pandas expert. I have a pandas DataFrame named `df`.
        Here is the info about the dataframe:
        {columns_info}
        
        Here are the first 3 rows:
        {df_head}
        
        User Query: "{query}"
        
        Write Python code using pandas to answer the user query.
        The code should assign the final result to a variable named `result`.
        If the query asks for a plot, assign a plotly Figure object to `result`.
        Otherwise, assign a string, number, or pandas DataFrame/Series to `result`.
        
        Important:
        - Output ONLY valid Python code.
        - Do not include markdown formatting like ```python
        - Import necessary libraries (e.g., pandas as pd, plotly.express as px).
        - Assume `df` is already defined and loaded.
        """
        
        response = model.generate_content(prompt)
        
        code = response.text.strip()
        if code.startswith('```python'):
            code = code[9:]
        if code.endswith('```'):
            code = code[:-3]
            
        # Create a safe local environment for execution
        local_vars = {'df': df, 'pd': pd}
        try:
            exec(code, globals(), local_vars)
            result = local_vars.get('result', "Code executed but `result` variable was not assigned.")
            return True, result, code
        except Exception as exec_err:
            return False, f"Execution Error: {str(exec_err)}", code
            
    except Exception as e:
        return False, f"API Error: {str(e)}", ""

def convert_df_to_csv(df):
    """Convert dataframe to CSV format for downloading."""
    return df.to_csv(index=False).encode('utf-8')
