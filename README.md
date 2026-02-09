# Autonomous Web Research Agent

An intelligent research assistant that behaves like Google Search + AI Summarizer + Automated Report Writer.

## Features

- **Natural Language Queries**: Enter questions, not keywords
- **Real Web Search**: Searches multiple reliable sources automatically
- **AI-Powered Summarization**: Uses OpenAI GPT to understand and summarize content
- **Structured Reports**: Presents results in clean, organized format
- **Session-Based**: Track research progress with unique session IDs

## Architecture

### Backend (FastAPI)
- **Query Processor**: Expands and refines queries for better search coverage
- **Web Search**: Uses Tavily API or SerpAPI for real web search
- **Content Extractor**: Scrapes webpage content using BeautifulSoup or Jina Reader
- **Summarizer**: Summarizes each source using OpenAI GPT
- **Synthesizer**: Combines summaries into coherent understanding
- **Report Generator**: Builds final structured reports

### Frontend (React)
- Clean, modern interface
- Real-time progress tracking
- Responsive design
- Clickable references

## Project Structure

```
web agent/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── query_processor.py      # Query expansion and refinement
│   ├── web_search.py          # Web search functionality
│   ├── content_extractor.py    # Content scraping
│   ├── summarizer.py          # AI summarization
│   ├── synthesizer.py         # Information synthesis
│   ├── report_generator.py    # Report generation
│   ├── requirements.txt       # Python dependencies
│   └── .env.example          # Environment variables template
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── App.tsx          # Main application
│   │   └── App.css          # Global styles
│   ├── package.json         # Node.js dependencies
│   └── .env                 # Frontend environment variables
└── README.md
```

## Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js 16+
- API keys (see below)

### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

5. **Required API Keys**
   - **Tavily API** (Recommended): Get from [tavily.com](https://tavily.com/)
   - **OpenAI API**: Get from [platform.openai.com](https://platform.openai.com/)
   - **Alternative**: SerpAPI from [serpapi.com](https://serpapi.com/)

6. **Start the backend server**
   ```bash
   uvicorn main:app --reload
   ```

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start the frontend**
   ```bash
   npm start
   ```

4. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## API Endpoints

### POST /research
Start a new research session.

**Request:**
```json
{
  "query": "What are the latest developments in renewable energy?",
  "num_sources": 5
}
```

**Response:**
```json
{
  "session_id": "unique_id",
  "status": "processing"
}
```

### GET /research/{session_id}/report
Get the research report.

**Response:**
```json
{
  "summary": "AI-generated summary",
  "key_insights": [
    "Insight 1",
    "Insight 2",
    "Insight 3"
  ],
  "references": [
    "https://source1.com",
    "https://source2.com"
  ]
}
```

### GET /research/{session_id}/status
Check research status.

### GET /health
Check system health and API key status.

## Usage Examples

### Students
- Research papers and academic topics
- Summarize complex subjects
- Find reliable sources quickly

### Journalists
- Track breaking news developments
- Research background information
- Generate story summaries

### Business Analysts
- Market research and trends
- Competitive analysis
- Industry reports

### Academics
- Literature reviews
- Research synthesis
- Citation gathering

## Output Format

Every research report contains exactly three sections:

1. **Summary of Findings**: Comprehensive overview of the research
2. **Key Insights**: Bulleted list of important takeaways
3. **References**: Clickable links to all sources

## Configuration

### Environment Variables

**Backend (.env):**
- `TAVILY_API_KEY`: Tavily search API key
- `SERPAPI_KEY`: Alternative search API key
- `OPENAI_API_KEY`: OpenAI API key for summarization
- `HOST`: Server host (default: 0.0.0.0)
- `PORT`: Server port (default: 8000)

**Frontend (.env):**
- `REACT_APP_API_URL`: Backend API URL (default: http://localhost:8000)

## Troubleshooting

### Common Issues

1. **API Key Errors**
   - Ensure all required API keys are set in `.env`
   - Check API key validity and quotas

2. **CORS Issues**
   - Verify frontend URL is in `ALLOWED_ORIGINS`
   - Check API URL configuration

3. **Search Failures**
   - Try reducing `num_sources` parameter
   - Check search API quotas and limits

4. **Slow Processing**
   - Research typically takes 30-60 seconds
   - Complex queries may take longer

### Debug Mode

Enable debug logging by setting:
```bash
export DEBUG=true
uvicorn main:app --reload --log-level debug
```

## Development

### Adding New Features

1. **New Search Providers**: Extend `web_search.py`
2. **Custom Summarization**: Modify `summarizer.py`
3. **Report Formats**: Update `report_generator.py`
4. **UI Components**: Add to `frontend/src/components/`

### Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## Production Deployment

### Backend
```bash
# Use production server
uvicorn main:app --host 0.0.0.0 --port 8000

# Or use Docker
docker build -t research-agent .
docker run -p 8000:8000 research-agent
```

### Frontend
```bash
# Build for production
npm run build

# Serve with nginx or similar
```

## License

This project is for educational and research purposes. Please respect the terms of service of all external APIs used.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review API documentation
3. Check system health at `/health` endpoint

---

**Built with**: FastAPI, React, OpenAI, Tavily/SerpAPI
# Autonomous-Web-Research-Agent
