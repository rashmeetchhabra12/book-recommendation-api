# app.py
from flask import Flask, request, jsonify
import pandas as pd
import numpy as np
import pickle
import os
from sklearn.metrics.pairwise import cosine_similarity

# Initialize the Flask application
app = Flask(__name__)

# --- Load Model Artifacts ---
# This block runs once at startup to load the pre-computed model components.
try:
    artifacts_path = 'model_artifacts'
    book_mapping_df = pickle.load(open(os.path.join(artifacts_path, 'book_mapping.pkl'), 'rb'))
    similarity_matrix = pickle.load(open(os.path.join(artifacts_path, 'similarity_matrix.pkl'), 'rb'))
    
    # Create a mapping from book titles to their index for quick lookups
    indices = pd.Series(book_mapping_df.index, index=book_mapping_df['title']).drop_duplicates()
    
    print("Model artifacts loaded successfully.")
    print(f"Total books in database: {len(book_mapping_df)}")
except FileNotFoundError as e:
    print(f"Error: Model artifacts not found. Run build_model.py first. Details: {e}")
    exit()

# --- API Endpoint Definition ---

@app.route('/recommend', methods=['POST'])
def get_recommendations():
    """
    API endpoint to get book recommendations based on a list of favorite books.
    Expects a JSON body with a 'titles' key, which is a list of strings.
    Example: {"titles": ["The Hobbit", "1984", "Dune"]}
    """
    data = request.get_json()
    
    if not data or 'titles' not in data or not isinstance(data['titles'], list):
        return jsonify({
            'error': 'Invalid request. Please provide a "titles" key with a list of book titles.'
        }), 400
    
    input_titles = data['titles']
    
    if len(input_titles) == 0:
        return jsonify({
            'error': 'Please provide at least one book title.'
        }), 400
    
    # 1. Find the indices for all valid favorite books from the input list
    favorite_indices = []
    found_titles = []
    not_found_titles = []
    
    for title in input_titles:
        if title in indices:
            favorite_indices.append(indices[title])
            found_titles.append(title)
        else:
            not_found_titles.append(title)
    
    if not favorite_indices:
        return jsonify({
            'error': 'None of the provided books were found in our dataset.',
            'provided_titles': input_titles
        }), 404
    
    # 2. Create an aggregated "taste profile" by averaging the similarity vectors
    # of the user's favorite books.
    user_profile = np.mean(similarity_matrix[favorite_indices], axis=0)
    
    # 3. Calculate the similarity of all books in the dataset to this user profile
    profile_sim_scores = cosine_similarity(user_profile.reshape(1, -1), similarity_matrix)
    
    # 4. Get the scores as a list of (index, score) tuples
    sim_scores = list(enumerate(profile_sim_scores[0]))
    
    # 5. Sort the books based on the aggregated similarity scores
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    
    # 6. Get the indices of the top recommended books
    recommended_book_indices = [i[0] for i in sim_scores]
    
    # 7. Filter out the books the user has already listed as favorites
    final_recommendations_indices = [idx for idx in recommended_book_indices if idx not in favorite_indices]
    
    # 8. Get the titles of the top 10 recommended books
    recommended_titles = book_mapping_df['title'].iloc[final_recommendations_indices[:10]].tolist()
    
    # Return the list of recommendations
    response = {
        'recommendations': recommended_titles,
        'found_titles': found_titles
    }
    
    if not_found_titles:
        response['not_found_titles'] = not_found_titles
    
    return jsonify(response)

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for monitoring."""
    return jsonify({
        'status': 'healthy',
        'total_books': len(book_mapping_df)
    })

@app.route('/', methods=['GET'])
def home():
    """Root endpoint with API information."""
    return jsonify({
        'message': 'Book Recommendation API',
        'version': '1.0',
        'endpoints': {
            '/recommend': 'POST - Get book recommendations',
            '/health': 'GET - Health check'
        }
    })

if __name__ == '__main__':
    # For local development only. Use Gunicorn in production.
    app.run(debug=True, host='0.0.0.0', port=5000)