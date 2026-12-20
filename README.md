# PropCopilot PK

AI property assistant for Lahore Motorway City. Buyers message on WhatsApp, the AI replies 24/7
with plots, taxes and total cost. No agent needed.

## Run
    pip install -r requirements.txt
    export ANTHROPIC_API_KEY=sk-ant-...        # optional; without it a simple offline mode runs

    streamlit run app.py                        # agent dashboard + buyer chat demo
    uvicorn whatsapp_bot:app --port 8000        # WhatsApp webhook

## WhatsApp (Twilio sandbox, fastest for demo)
1. Create a free Twilio account -> Messaging -> Try WhatsApp (sandbox).
2. `ngrok http 8000` (or deploy on Render) and set the sandbox "When a message comes in" URL to
   `https://<your-host>/whatsapp` (POST).
3. Message the sandbox number from your phone. The AI answers by itself, day or night,
   as long as the server is running.

## Notes
- plots.json is sample data. Agents add real plots from the Streamlit tab.
- Tax rates in tax.py are approximate demo values. Edit RATES/FEES to the current FBR rates.
- All money math is plain Python; the AI only calls tools and relays the numbers.
