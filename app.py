import streamlit as st
import os
from dotenv import load_dotenv
import utils
import components

# Load environment variables
load_dotenv()

# App configuration
st.set_page_config(
    page_title="AI Data Analyst",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom styling
components.apply_custom_css()

def main():
    st.markdown('<p class="main-header">🤖 AI Data Analyst</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Your personal AI assistant for data analysis and visualization. Upload a dataset to get started!</p>', unsafe_allow_html=True)
    
    # Sidebar setup
    with st.sidebar:
        st.header("📂 Data Input")
        uploaded_file = st.file_uploader("Upload CSV or Excel file", type=["csv", "xlsx"])
        use_sample = st.checkbox("Use Sample Dataset", help="Load a sample dataset to test the app.")
        
        st.divider()
        st.header("⚙️ Settings")
        api_key = st.text_input("Gemini API Key", type="password", help="Enter your Gemini API key for AI features.")
        if api_key:
            os.environ["GEMINI_API_KEY"] = api_key.strip()
            
        st.divider()
        if st.button("Clear Chat History"):
            if "messages" in st.session_state:
                st.session_state.messages = []
                st.success("Chat history cleared!")
                
    # Data loading logic
    df = None
    if uploaded_file is not None:
        df = utils.load_data(uploaded_file)
        if df is None:
            st.error("Error loading file. Please ensure it is a valid CSV or Excel file.")
    elif use_sample:
        df = utils.load_sample_data()
        st.info("Using Sample Dataset.")
        
    # Main dashboard logic
    if df is not None:
        st.success(f"Data loaded successfully! Shape: {df.shape[0]} rows, {df.shape[1]} columns")
        
        # Adding a download button for the current dataset
        with st.sidebar:
            st.download_button(
                label="📥 Download Data as CSV",
                data=utils.convert_df_to_csv(df),
                file_name='dataset.csv',
                mime='text/csv',
            )
            
        # Create tabs for the dashboard layout
        tab1, tab2, tab3, tab4 = st.tabs(["📝 Data Overview", "📈 Visualizations", "🧠 AI Insights", "💬 AI Chat"])
        
        with tab1:
            components.render_data_overview(df)
            
        with tab2:
            components.render_visualizations(df)
            
        with tab3:
            if not os.environ.get("GEMINI_API_KEY"):
                st.warning("Please enter your Gemini API key in the sidebar to generate AI insights.")
            else:
                components.render_ai_insights(df)
                
        with tab4:
            if not os.environ.get("GEMINI_API_KEY"):
                st.warning("Please enter your Gemini API key in the sidebar to use the AI Chat.")
            else:
                components.render_chat_interface(df)
                
    else:
        # Initial empty state
        st.info("👈 Upload a dataset or select the sample dataset from the sidebar to begin analysis.")
        
    components.render_footer()

if __name__ == "__main__":
    main()
