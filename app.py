import streamlit as st
import google.generativeai as genai
import json
import pandas as pd
import datetime

st.title("🎉 Event Budget Planner with Gemini AI")

# ---- Ask user for API Key ----
api_key = st.text_input("Enter your Gemini API Key:", type="password")

if api_key:
    genai.configure(api_key=api_key)

    # ---- Event Form ----
    with st.form("event_form"):
        event_name = st.text_input("Event Name", "Neha's Birthday Party")
        event_type = st.selectbox("Event Type", ["Birthday", "Wedding", "Anniversary", "Festival", "Corporate", "Concert", "Meetup", "Other"])
        event_date = st.date_input("Event Date", value=datetime.date.today())
        budget = st.number_input("Estimated Budget (₹)", min_value=1000, value=50000, step=1000)
        guests = st.number_input("Number of Guests", min_value=1, value=50)
        notes = st.text_area("Notes / Special Requests", "")
        submitted = st.form_submit_button("Plan Event")

    if submitted:
        st.info("Generating AI suggestions... 🚀")

        # ---- AI Prompt ----
        prompt = f"""
        You are an event planning assistant.
        Plan an event named "{event_name}" which is an "{event_type}" on {event_date}.
        Suggest creative ideas and budget breakdown suitable for this type of event.
        Avoid items not appropriate for the event type.
        - Event Name: {event_name}
        - Event Type: {event_type}
        - Event Date: {event_date}
        - Budget: ₹{budget}
        - Guests: {guests}
        - Notes: {notes}

        Return ONLY a JSON array (no markdown, no explanation, no text outside JSON).  
        Each item must have: title, description, estimated_cost.
        """

        try:
            model = genai.GenerativeModel("gemini-2.0-flash")
            response = model.generate_content(prompt)
            ai_text = response.text

            # ---- Clean JSON output ----
            clean_text = ai_text.strip()
            if clean_text.startswith("```"):
                clean_text = clean_text.strip("`").replace("json", "", 1).strip()

            suggestions = json.loads(clean_text)

            # ---- Show as Table ----
            st.subheader("💡 AI Suggestions")
            df = pd.DataFrame(suggestions)
            st.table(df)

            # ---- Total Budget ----
            total = sum(s.get("estimated_cost", 0) for s in suggestions)
            st.success(f"💰 Total Estimated Budget: ₹{total:,}")

            # ---- Download CSV ----
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Event Plan as CSV",
                data=csv,
                file_name=f"{event_name}_plan.csv",
                mime="text/csv"
            )

        except Exception as e:
            st.error(f"Error calling Gemini API: {e}")

else:
    st.warning("Please enter your Gemini API Key to continue.")
