# Grand Horizon Hotel – Guest Concierge

A polished Streamlit customer-facing hotel chatbot demo.

## Run on Windows
```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Demo functionality
- Luxury navy-and-gold customer interface
- Quick-action concierge shortcuts
- Hotel FAQs and room categories/rates
- 15 seeded rooms in SQLite
- Date-based room availability
- Conversational reservation flow
- Booking reference generation
- Reservation lookup and cancellation

## Notes
This is a demonstration MVP. The hotel is fictional. It does not process payments, send email confirmations, or include production authentication. FAQ matching is rule-based, not an LLM. Room allocation, cancellation policy, taxes and guest capacity need additional production validation before real use.

## Deploy online (GitHub + Streamlit Community Cloud)
1. Push this folder to a GitHub repository (files at the repo root).
2. Go to https://share.streamlit.io, sign in with GitHub and choose **Create app**.
3. Select the repository, branch `main` and main file `app.py`, then **Deploy**.

GitHub Pages cannot run Streamlit apps (it only serves static HTML), so Streamlit Community Cloud is used to run it.
Note: the SQLite database on the free tier is not permanent; bookings reset when the app restarts.
