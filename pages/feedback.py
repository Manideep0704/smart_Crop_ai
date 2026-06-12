
import streamlit as st
from database import SessionLocal, Prediction, create_feedback


def show_feedback_page():
    st.markdown("""
    <div style='margin-bottom:20px;'>
        <h1 style='margin-bottom:4px;'>💬 Farmer Feedback</h1>
        <p style='color:#64748b; font-size:14px; margin:0;'>
            Help us improve Smart Crop Doctor by rating the AI predictions you've received.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.info("📝 **How it works:** After making a prediction, come here to rate how accurate it was. Your feedback trains better AI for all farmers.")

    db = SessionLocal()
    try:
        from database import Feedback
        
        # Load latest predictions across all users to include seeded records
        latest_predictions = (db.query(Prediction)
                               .order_by(Prediction.prediction_date.desc())
                               .limit(10)
                               .all())

        if not latest_predictions:
            st.markdown("""
            <div style='background:rgba(16,185,129,0.05); border:1px solid rgba(52,211,153,0.2);
                        border-radius:16px; padding:48px; text-align:center; margin-top:24px;'>
                <div style='font-size:48px; margin-bottom:16px;'>🌱</div>
                <h3 style='color:#a7f3d0 !important; -webkit-text-fill-color:#a7f3d0 !important;'>
                    No Predictions Yet
                </h3>
                <p style='color:#64748b; font-size:14px; margin-top:8px;'>
                    Go to <strong>Disease Prediction</strong> to analyze a crop first,
                    then come back here to rate the result.
                </p>
            </div>
            """, unsafe_allow_html=True)
            return

        st.markdown(f"### 🔮 Recent System Predictions ({len(latest_predictions)} found)")

        for pred in latest_predictions:
            date_str = pred.prediction_date.strftime('%d %b %Y, %I:%M %p') if pred.prediction_date else "Unknown"

            with st.expander(f"🌿 {pred.crop_type or 'Crop'} ({pred.disease_predicted})  ·  {date_str}", expanded=False):
                col_info, col_form = st.columns([1, 2])

                with col_info:
                    st.markdown(f"""
                    <div style='background:rgba(255,255,255,0.03); border:1px solid rgba(52,211,153,0.15);
                                border-radius:12px; padding:16px;'>
                        <div style='color:#64748b; font-size:11px; margin-bottom:4px;'>CROP TYPE</div>
                        <div style='color:#e2e8f0; font-weight:600; margin-bottom:12px;'>{pred.crop_type or 'General'}</div>
                        <div style='color:#64748b; font-size:11px; margin-bottom:4px;'>PREDICTION DATE</div>
                        <div style='color:#e2e8f0; font-size:13px; margin-bottom:12px;'>{date_str}</div>
                        {'<div style="color:#64748b; font-size:11px; margin-bottom:4px;">CONFIDENCE</div>' +
                         f'<div style="color:#34d399; font-weight:600;">{round(pred.confidence_score*100,1)}%</div>'
                         if pred.confidence_score else ''}
                    </div>
                    """, unsafe_allow_html=True)

                    if pred.temperature and pred.humidity:
                        st.markdown(f"""
                        <div style='background:rgba(59,130,246,0.05); border:1px solid rgba(59,130,246,0.15);
                                    border-radius:10px; padding:12px; margin-top:10px;'>
                            <div style='color:#64748b; font-size:11px; margin-bottom:6px;'>CONDITIONS</div>
                            <div style='color:#93c5fd; font-size:13px;'>🌡️ {pred.temperature}°C</div>
                            <div style='color:#93c5fd; font-size:13px;'>💧 {pred.humidity}%</div>
                            <div style='color:#93c5fd; font-size:13px;'>🌧️ {pred.rainfall or 0}mm</div>
                        </div>
                        """, unsafe_allow_html=True)

                with col_form:
                    # Check if feedback already exists for this prediction
                    existing_fb = db.query(Feedback).filter(Feedback.prediction_id == pred.id).first()

                    if existing_fb:
                        stars_display = "⭐" * existing_fb.rating + "☆" * (5 - existing_fb.rating)
                        correct_badge = "✅ Accurate" if existing_fb.is_correct else "❌ Inaccurate"
                        color_badge = "#10b981" if existing_fb.is_correct else "#ef4444"
                        st.markdown(f"""
                        <div style='background:rgba(255,255,255,0.02); border:1px solid rgba(52,211,153,0.15);
                                    border-radius:12px; padding:20px; height: 100%;'>
                            <div style='color:#a7f3d0; font-weight:600; font-size:14px; margin-bottom:12px;'>📝 Submitted Feedback</div>
                            <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;'>
                                <span style='background:rgba({("16,185,129" if existing_fb.is_correct else "239,68,68")},0.15);
                                             color:{color_badge}; border:1px solid {color_badge}40;
                                             border-radius:8px; padding:4px 12px; font-size:12px; font-weight:600;'>
                                    {correct_badge}
                                </span>
                                <span style='color:#fbbf24; font-size:16px; font-weight:700;'>{stars_display}</span>
                            </div>
                            {f'<div style="color:#94a3b8; font-size:13px; line-height:1.5; font-style:italic; border-left:3px solid #10b981; padding-left:10px; margin-top:8px;">"{existing_fb.comment}"</div>' if existing_fb.comment else '<div style="color:#64748b; font-size:12px; font-style:italic;">No comment provided.</div>'}
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown("**Rate This Prediction**")
                        is_correct = st.radio(
                            "Was the prediction accurate?",
                            ["✅ Yes, it was correct", "❌ No, it was wrong"],
                            key=f"correct_{pred.id}",
                            horizontal=True
                        )
                        rating = st.slider(
                            "Overall recommendation quality (1–5 ⭐)",
                            1, 5, 4,
                            key=f"rating_{pred.id}"
                        )

                        # Star display
                        stars = "⭐" * rating + "☆" * (5 - rating)
                        st.caption(f"Rating: {stars}")

                        comment = st.text_area(
                            "Additional comments (optional)",
                            placeholder="e.g. The treatment advice was very helpful...",
                            key=f"comment_{pred.id}",
                            height=80
                        )

                        if st.button("📤 Submit Feedback", key=f"btn_{pred.id}", use_container_width=True):
                            correct_bool = "Yes" in is_correct
                            from database import User
                            farmer = db.query(User).filter(User.is_admin == False).first()
                            farmer_id = farmer.id if farmer else 1
                            create_feedback(db, owner_id=farmer_id, prediction_id=pred.id,
                                            is_correct=correct_bool, rating=rating, comment=comment)
                            st.success("🎉 Thank you! Your feedback helps improve the AI for all farmers.")
                            st.rerun()

    finally:
        db.close()


if __name__ == "__main__":
    show_feedback_page()
