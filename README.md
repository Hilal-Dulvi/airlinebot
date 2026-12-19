# SkyNova Airways Support Bot

A Streamlit chatbot that answers customer-support questions using the fictional airline Q&A dataset in `Airline_QA_Dataset_for_LLM_Training.xlsx`. OpenAI is instructed to stay within the supplied policies and say when the workbook does not contain an answer.

## Run locally

1. Install Python dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

2. Add your OpenAI API key to a `.env` file in the project folder:

   ```text
   OPENAI_API_KEY=your-api-key
   ```

3. Start the app:

   ```powershell
   python -m streamlit run app.py
   ```

## Deploy with Streamlit Community Cloud

1. Create a new app and select this GitHub repository, its `main` branch, and `app.py`.
2. In the app's **Settings → Secrets**, add:

   ```toml
   OPENAI_API_KEY = "your-api-key"
   ```

3. Deploy. The dependencies are installed from `requirements.txt`.

Do not commit `.env` or paste an API key into source code. The `.gitignore` excludes local secret files.
