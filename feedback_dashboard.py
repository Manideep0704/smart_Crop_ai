
import streamlit as st
import pandas as pd
import plotly.express as px
from database import SessionLocal, Feedback, Prediction
from sqlalchemy import func

def show_feedback_analytics():
    st.subheader("📈 Feedback Analytics")
    
    db = SessionLocal()
    try:
        feedback_data = db.query(Feedback).all()
        if not feedback_data:
            st.info("No feedback data available yet.")
            return

        df = pd.DataFrame([{
            'is_correct': f.is_correct,
            'rating': f.rating,
            'timestamp': f.timestamp
        } for f in feedback_data])

        col1, col2 = st.columns(2)
        
        with col1:
            # Accuracy Trends based on feedback
            correct_count = df['is_correct'].sum()
            total_count = len(df)
            accuracy = (correct_count / total_count) * 100 if total_count > 0 else 0
            st.metric("User-Validated Accuracy", f"{accuracy:.1f}%")
            
            fig_pie = px.pie(df, names='is_correct', title='Prediction Correctness', color='is_correct',
                             color_discrete_map={True: '#4CAF50', False: '#F44336'})
            st.plotly_chart(fig_pie, use_container_width=True)

        with col2:
            # Rating Distribution
            fig_bar = px.histogram(df, x='rating', title='User Ratings Distribution', nbins=5, range_x=[0.5, 5.5])
            fig_bar.update_layout(bargap=0.2)
            st.plotly_chart(fig_bar, use_container_width=True)

    finally:
        db.close()
