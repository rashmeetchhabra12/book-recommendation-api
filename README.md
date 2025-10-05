# Book Recommendation API (Multi-Book Version)

This project provides a backend service for a book recommendation system. It uses a content-based filtering model built with Python, Scikit-learn, and Pandas. The API accepts a list of a user's favorite books and returns personalized recommendations based on their combined tastes.

## Project Structure

```
book_recommendation_api/
│
├── data_scripts/
│   ├── __init__.py
│   ├── fetch_data.py
│   └── build_model.py
│
├── model_artifacts/
│   └── (Created by build_model.py)
│
├── app.py
├── requirements.txt
└── README.md
```

- **data_scripts/**: Contains scripts for data acquisition and model building
- **model_artifacts/**: Stores the serialized model components
- **app.py**: The main Flask application that serves the API
- **requirements.txt**: A list of all Python dependencies

## Setup and Usage

### 1. Installation

Clone the repository and create a Python virtual environment.

```bash
git clone <your-repo-url>
cd book_recommendation_api
python -m venv venv
source venv/bin/activate  # On Windows use venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Data Acquisition and Model Building

Before running the API, you must first fetch the data and build the model. These steps only need to be done once.

#### Step 1: Fetch Data

This script will contact the Open Library API and create a `book_data.csv` file.

```bash
python data_scripts/fetch_data.py
```

**Note:** This process can take 10-30 minutes depending on your internet connection.

#### Step 2: Build the Model

This script will process the CSV and create the model artifacts in the `model_artifacts/` directory.

```bash
python data_scripts/build_model.py
```

### 3. Running the API

#### For Local Development:

Run the Flask development server:

```bash
flask --app app run
```

The API will be available at `http://127.0.0.1:5000`.

#### For Production:

Use a production-grade WSGI server like Gunicorn.

```bash
gunicorn app:app
```

## API Endpoints

### Get Recommendations

- **URL**: `/recommend`
- **Method**: `POST`
- **Description**: Returns a list of 10 book recommendations based on a list of favorite book titles provided in the request body.

#### Request Body (JSON):

```json
{
  "titles": ["The Hobbit", "1984", "Dune"]
}
```

#### Success Response (200 OK):

```json
{
  "recommendations": [
    "Foundation",
    "Brave New World",
    "Neuromancer",
    "Snow Crash",
    "The Left Hand of Darkness",
    "Ender's Game",
    "Hyperion",
    "The Martian",
    "Ready Player One",
    "The Expanse"
  ],
  "found_titles": ["The Hobbit", "1984", "Dune"]
}
```

#### Error Response (404 Not Found):

```json
{
  "error": "None of the provided books were found in our dataset.",
  "provided_titles": ["Invalid Book Title"]
}
```

#### Error Response (400 Bad Request):

```json
{
  "error": "Invalid request. Please provide a \"titles\" key with a list of book titles."
}
```

### Health Check

- **URL**: `/health`
- **Method**: `GET`
- **Description**: Returns the health status of the API

#### Response:

```json
{
  "status": "healthy",
  "total_books": 850
}
```

## Testing the API

### Using curl (Linux/macOS):

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"titles": ["The Hobbit", "1984"]}' \
  http://127.0.0.1:5000/recommend
```

### Using curl (Windows Command Prompt):

```bash
curl -X POST -H "Content-Type: application/json" -d "{\"titles\": [\"The Hobbit\", \"1984\"]}" http://127.0.0.1:5000/recommend
```

### Using Python requests:

```python
import requests

url = "http://127.0.0.1:5000/recommend"
payload = {"titles": ["The Hobbit", "1984", "Dune"]}

response = requests.post(url, json=payload)
print(response.json())
```

## Deployment

### Deploying to Render

1. **Initialize Git** (if not already done):
   ```bash
   git init
   ```

2. **Commit all files**:
   ```bash
   git add .
   git commit -m "Initial commit of recommendation API"
   ```

3. **Push to GitHub**:
   - Create a new repository on GitHub
   - Push your local repository to it

4. **Deploy on Render**:
   - Go to [render.com](https://render.com) and sign up/login
   - Click "New +" and select "Web Service"
   - Connect your GitHub repository
   - Configure the service:
     - **Name**: book-recommendation-api
     - **Environment**: Python 3
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `gunicorn app:app`
   - Click "Create Web Service"

## Technology Stack

- **Python 3.8+**
- **Flask**: Web framework for the REST API
- **Gunicorn**: Production WSGI server
- **Pandas**: Data manipulation
- **Scikit-learn**: Machine learning (TF-IDF, cosine similarity)
- **NumPy**: Numerical computations
- **Requests**: HTTP library for API calls

## How It Works

1. **Data Collection**: Fetches book metadata from Open Library API across multiple genres
2. **Feature Engineering**: Creates a "content soup" combining title, author, subjects, and description
3. **TF-IDF Vectorization**: Converts text into numerical vectors
4. **Similarity Calculation**: Computes cosine similarity between all books
5. **Recommendation**: Averages similarity vectors of favorite books to create a user profile and recommends books most similar to this profile

## Troubleshooting

### Model artifacts not found
- **Solution**: Run `python data_scripts/fetch_data.py` followed by `python data_scripts/build_model.py`

### No books found in dataset
- **Solution**: Ensure the book titles match exactly with titles in the database. Try common book titles first.

### API returns empty recommendations
- **Solution**: Check that `model_artifacts/` directory contains the `.pkl` files and restart the server

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.