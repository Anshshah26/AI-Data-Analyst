import streamlit as st
import plotly.express as px
import utils
import os

def apply_custom_css():
    """Apply custom CSS for better UI/UX."""
    st.markdown("""
        <style>
        .stApp {
            background-color: #f8f9fa;
        }
        [data-testid="stSidebar"] {
            background-color: #ffffff;
            border-right: 1px solid #e9ecef;
        }
        .main-header {
            font-size: 2.5rem;
            font-weight: 700;
            color: #1e88e5;
            margin-bottom: 0px;
        }
        .sub-header {
            font-size: 1.2rem;
            color: #6c757d;
            margin-bottom: 2rem;
        }
        .card {
            background-color: #ffffff;
            padding: 1.5rem;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.05);
            margin-bottom: 1rem;
        }
        .metric-value {
            font-size: 2rem;
            font-weight: bold;
            color: #212529;
        }
        .metric-label {
            font-size: 1rem;
            color: #6c757d;
        }
        .footer {
            text-align: center;
            margin-top: 3rem;
            padding-top: 1rem;
            border-top: 1px solid #e9ecef;
            color: #6c757d;
        }
        
        /* Dark mode compatibility */
        @media (prefers-color-scheme: dark) {
            .stApp { background-color: #121212; }
            [data-testid="stSidebar"] { background-color: #1e1e1e; border-right: 1px solid #333; }
            .card { background-color: #1e1e1e; box-shadow: 0 4px 6px rgba(0,0,0,0.2); }
            .metric-value { color: #f8f9fa; }
            .metric-label { color: #adb5bd; }
        }
        </style>
    """, unsafe_allow_html=True)

def render_data_overview(df):
    """Render the data overview section."""
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("📋 Dataset Preview")
    st.dataframe(df.head(10), use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("📊 Dataset Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    overview = utils.get_data_overview(df)
    
    with col1:
        st.metric("Total Rows", overview['rows'])
    with col2:
        st.metric("Total Columns", overview['columns'])
    with col3:
        st.metric("Missing Values", sum(overview['missing_values'].values()))
    with col4:
        st.metric("Duplicate Rows", overview['duplicates'])
        
    st.divider()
    
    st.subheader("Data Types & Missing Values")
    col_info = []
    for col in df.columns:
        col_info.append({
            "Column Name": col,
            "Data Type": overview['dtypes'][col],
            "Missing Values": overview['missing_values'][col]
        })
    st.dataframe(col_info, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

def render_visualizations(df):
    """Render the automatic visualizations section."""
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("📈 Smart Visualizations")
    
    numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
    
    if len(numeric_cols) > 0:
        st.markdown("### Distribution of Numeric Variables")
        num_col = st.selectbox("Select numeric column for Histogram", numeric_cols)
        fig_hist = px.histogram(df, x=num_col, title=f"Distribution of {num_col}", template="plotly_white")
        st.plotly_chart(fig_hist, use_container_width=True)
        
    if len(categorical_cols) > 0 and len(numeric_cols) > 0:
        st.markdown("### Categorical vs Numeric")
        cat_col = st.selectbox("Select categorical column", categorical_cols)
        num_col_bar = st.selectbox("Select numeric column for Bar Chart", numeric_cols, key="bar_num")
        
        # Group by and aggregate
        df_grouped = df.groupby(cat_col)[num_col_bar].mean().reset_index().sort_values(by=num_col_bar, ascending=False).head(15)
        fig_bar = px.bar(df_grouped, x=cat_col, y=num_col_bar, title=f"Average {num_col_bar} by {cat_col}", template="plotly_white")
        st.plotly_chart(fig_bar, use_container_width=True)
        
    if len(numeric_cols) >= 2:
        st.markdown("### Correlation Heatmap")
        corr = df[numeric_cols].corr()
        fig_corr = px.imshow(corr, text_auto=True, aspect="auto", title="Correlation Matrix", template="plotly_white")
        st.plotly_chart(fig_corr, use_container_width=True)
        
        st.markdown("### Line Chart")
        line_x = st.selectbox("Select X-axis", df.columns)
        line_y = st.selectbox("Select Y-axis", numeric_cols)
        fig_line = px.line(df.sort_values(by=line_x).head(100), x=line_x, y=line_y, title=f"{line_y} over {line_x} (First 100 rows)", template="plotly_white")
        st.plotly_chart(fig_line, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_ai_insights(df):
    """Render the AI-generated insights section."""
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("🧠 Auto-Generated Insights")
    
    if st.button("✨ Generate Insights", type="primary"):
        with st.spinner("Analyzing dataset and generating insights..."):
            api_key = os.environ.get("GEMINI_API_KEY")
            if not api_key or api_key == "your_gemini_api_key_here":
                st.error("⚠️ Please enter a valid Gemini API Key. You are currently using the placeholder.")
            else:
                insights = utils.generate_insights(df, api_key)
                if "Error generating insights" in insights:
                    st.error(insights)
                else:
                    st.markdown(insights)
    else:
        st.info("Click the button above to let AI analyze your dataset and extract key insights.")
    st.markdown('</div>', unsafe_allow_html=True)

def render_chat_interface(df):
    """Render the Natural Language query interface."""
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("💬 Ask AI about your Data")
    st.caption("Ask questions like: 'Show top 5 rows', 'Plot a bar chart of Sales by Region', or 'What is the average price?'")
    
    if "messages" not in st.session_state:
        st.session_state.messages = []
        
    # Display chat messages from history on app rerun
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message["type"] == "text":
                st.markdown(message["content"])
            elif message["type"] == "dataframe":
                st.dataframe(message["content"])
            elif message["type"] == "plotly":
                st.plotly_chart(message["content"])
            elif message["type"] == "error":
                st.error(message["content"])

    # React to user input
    if prompt := st.chat_input("Ask a question about your data..."):
        # Display user message in chat message container
        st.chat_message("user").markdown(prompt)
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "type": "text", "content": prompt})

        with st.chat_message("assistant"):
            with st.spinner("Thinking & Executing..."):
                api_key = os.environ.get("GEMINI_API_KEY")
                if not api_key or api_key == "your_gemini_api_key_here":
                    st.error("⚠️ Please enter a valid Gemini API Key. You are currently using the placeholder.")
                else:
                    success, result, code = utils.execute_natural_language_query(df, prompt, api_key)
                    
                    if success:
                        # Depending on result type, display appropriately
                        import plotly.graph_objs as go
                        import pandas as pd
                        
                        if isinstance(result, go.Figure):
                            st.plotly_chart(result)
                            st.session_state.messages.append({"role": "assistant", "type": "plotly", "content": result})
                        elif isinstance(result, (pd.DataFrame, pd.Series)):
                            st.dataframe(result)
                            st.session_state.messages.append({"role": "assistant", "type": "dataframe", "content": result})
                        else:
                            st.markdown(result)
                            st.session_state.messages.append({"role": "assistant", "type": "text", "content": str(result)})
                            
                        with st.expander("Show Generated Code"):
                            st.code(code, language='python')
                    else:
                        st.error(f"Failed to execute query.\n\n{result}")
                        st.session_state.messages.append({"role": "assistant", "type": "error", "content": result})
                        with st.expander("Show Attempted Code"):
                            st.code(code, language='python')
                        
    st.markdown('</div>', unsafe_allow_html=True)

def render_footer():
    """Render the application footer."""
    st.markdown("""
        <div class="footer">
            <p>Built with ❤️ using AI | Streamlit + Pandas + Plotly</p>
        </div>
    """, unsafe_allow_html=True)
