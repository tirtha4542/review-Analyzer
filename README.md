# Review Analyzer

A sentiment analysis application that analyzes customer reviews using Mistral AI. The app provides a FastAPI backend for processing reviews and a Streamlit frontend for interactive analysis.

## Features

- Analyze customer reviews for sentiment (positive/negative/neutral)
- Get sentiment scores (1-5 scale)
- Extract review themes (delivery, taste, price, service, quality)
- Batch processing of multiple reviews
- View analysis history
- Export results to CSV

## Technologies Used

- **Backend**: FastAPI
- **Frontend**: Streamlit
- **AI Model**: Mistral AI (mistral-large-latest) via langchain_mistralai
- **Database**: SQLite
- **Data Processing**: pandas
- **Data Validation**: Pydantic
- **Environment Variables**: python-dotenv

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd new_prac
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment**:
   - Windows:
     ```bash
     .venv\Scripts\activate
     ```
   - macOS/Linux:
     ```bash
     source .venv/bin/activate
     ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up environment variables**:
   Create a `.env` file in the project root and add your Mistral API key:
   ```
   MISTRAL_API_KEY=your_api_key_here
   ```

## Usage

1. **Start the FastAPI server**:
   ```bash
   fastapi run test.py
   ```
   The API will be available at `http://127.0.0.1:8000`

2. **Start the Streamlit UI** (in a separate terminal):
   ```bash
   streamlit run app.py
   ```
   The UI will be available at `http://localhost:8501`

3. **Analyze reviews**:
   - Open the Streamlit UI in your browser
   - Paste one or more reviews (one per line)
   - Click "Analyze all reviews"
   - View the sentiment breakdown and per-review results

## API Endpoints

- `POST /analyze`: Analyze a single review
  - Request body: `{"text": "review text here"}`
  - Response: `{"label": "positive/negative/neutral", "score": 1-5, "theme": "topic"}`

## Project Structure

```
new_prac/
├── app.py              # Streamlit frontend
├── test.py             # FastAPI backend
├── database.py         # SQLite database operations
├── main.py             # Entry point
├── requirements.txt    # Python dependencies
├── pyproject.toml      # Project configuration
└── .env                # Environment variables (MISTRAL_API_KEY)
```