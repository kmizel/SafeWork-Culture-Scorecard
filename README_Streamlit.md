# ScoreCard Streamlit Application

A Streamlit version of the ScoreCard Safety Management Dashboard that integrates with your existing data and functionality.

## 🚀 Quick Start

### Option 1: Automated Startup (Recommended)

```bash
python run_streamlit.py
```

This script will:
- Check for required files
- Install dependencies (optional)
- Start the Streamlit application
- Open in your browser at http://localhost:8501

### Option 2: Manual Startup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements_streamlit.txt
   ```

2. **Start Streamlit**:
   ```bash
   streamlit run streamlit_app.py
   ```

3. **Access Application**:
   - Open your browser to http://localhost:8501

## 🔐 Demo Credentials

- **Admin User**: `admin@scorecard.com` / `admin123`
- **Client User**: `john@acme.com` / `password`
- **Client User**: `sarah@xyz.com` / `password`

## 📋 Features Implemented

### ✅ Authentication System
- Simple login/logout functionality
- Role-based access (Admin vs Client)
- Session management

### ✅ Client Dashboard
- Risk score overview with color-coded metrics
- Interactive charts and visualizations
- Safety tasks tracking
- Achievement system
- Progress monitoring

### ✅ Admin Dashboard
- Client management overview
- Summary statistics
- Individual client details
- Action buttons for management tasks

### ✅ Document Processing
- File upload interface (PDF, TXT, DOCX)
- Mock document analysis
- Results display with confidence scores
- Company information extraction

### ✅ Safety Assessment Form
- Dynamic form generation from `scorecard_questions.csv`
- Category-based organization
- Point values and impact levels
- Progress tracking

### ✅ Data Integration
- References your existing `scorecard_questions.csv`
- Uses your client data structure
- Compatible with your document processing logic

## 🎨 UI Features

### Custom Styling
- Gradient headers
- Color-coded risk scores
- Achievement badges
- Metric cards with shadows
- Responsive layout

### Interactive Elements
- Plotly charts for data visualization
- Expandable sections
- Progress bars
- Status indicators
- Action buttons

## 📊 Data Sources

The application references your existing data:

1. **`scorecard_questions.csv`** - Safety assessment questions
2. **`client_data/clients.json`** - Client information
3. **`demo_client_data/clients.json`** - Demo client data
4. **Document processing logic** - From your existing Python files

## 🔧 Customization

### Adding New Questions
1. Update `scorecard_questions.csv`
2. The form will automatically include new questions
3. Categories are dynamically generated

### Modifying Client Data
1. Update the `generate_mock_client_data()` function
2. Or integrate with your existing JSON files
3. Add new fields as needed

### Styling Changes
1. Modify the CSS in the `st.markdown()` sections
2. Update color schemes in `get_score_color_class()`
3. Customize the gradient headers

## 🚀 Deployment Options

### Streamlit Cloud (Easiest)
1. Push to GitHub
2. Connect to Streamlit Cloud
3. Deploy with one click

### Heroku
1. Add `Procfile`: `web: streamlit run streamlit_app.py --server.port=$PORT --server.address=0.0.0.0`
2. Deploy with Heroku CLI

### Docker
```dockerfile
FROM python:3.9-slim
COPY requirements_streamlit.txt .
RUN pip install -r requirements_streamlit.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

## 🔄 Integration with Existing System

### Document Processing
- The Streamlit app includes mock document processing
- Can be easily connected to your `scraper_server.py`
- File upload functionality is ready for integration

### Data Persistence
- Currently uses session state (temporary)
- Can be extended to use your existing JSON files
- Database integration possible with SQLAlchemy

### API Integration
- Ready to connect to your Flask API endpoints
- File upload can be sent to `/api/process-document`
- Results can be displayed in the UI

## 🆚 Comparison with React Version

| Feature | React Version | Streamlit Version |
|---------|---------------|-------------------|
| **UI Polish** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Development Speed** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Deployment** | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Customization** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Mobile Experience** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Performance** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |

## 🐛 Troubleshooting

### Common Issues

1. **Port Already in Use**:
   ```bash
   streamlit run streamlit_app.py --server.port 8502
   ```

2. **Missing Dependencies**:
   ```bash
   pip install -r requirements_streamlit.txt
   ```

3. **File Not Found Errors**:
   - Ensure `scorecard_questions.csv` is in the same directory
   - Check file paths in the application

4. **Authentication Issues**:
   - Use the demo credentials provided
   - Check the `authenticate_user()` function

## 📈 Next Steps

### Immediate Improvements
1. Connect to your existing Flask API
2. Integrate real document processing
3. Add data persistence
4. Implement real authentication

### Advanced Features
1. Real-time notifications
2. Advanced analytics
3. Report generation
4. Email integration
5. Multi-language support

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the console output
3. Verify all dependencies are installed
4. Ensure you're in the correct directory

## 📄 License

This Streamlit version maintains the same license as your original ScoreCard project.


