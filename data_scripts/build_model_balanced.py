# data_scripts/build_model_balanced.py
# Optimized for faster processing of 2,000-3,000 books
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pickle
import os
import numpy as np

def create_content_soup(df):
    """Creates a weighted combined text field for better recommendations."""
    # Title: 4x weight (most important for matching)
    # Authors: 3x weight (author style is important)
    # Subjects: 2x weight (genre matching)
    # Description: 1x weight (supporting detail)
    
    return (df['title'].fillna('') + ' ') * 4 + \
           (df['authors'].fillna('') + ' ') * 3 + \
           (df['subjects'].fillna('') + ' ') * 2 + \
           df['description'].fillna('')

def main():
    """Build optimized model for balanced dataset."""
    print("="*70)
    print("BALANCED MODEL BUILDING")
    print("="*70)
    
    # Load data
    try:
        books_df = pd.read_csv('book_data.csv')
        print(f"✓ Loaded dataset: {len(books_df):,} books")
    except FileNotFoundError:
        print("❌ Error: book_data.csv not found.")
        print("   Run: python data_scripts/fetch_data_balanced.py")
        return
    
    # Data cleaning
    print("\n📊 Cleaning and preparing data...")
    initial_count = len(books_df)
    
    books_df.dropna(subset=['title'], inplace=True)
    books_df['authors'] = books_df['authors'].fillna('Unknown')
    books_df['subjects'] = books_df['subjects'].fillna('')
    books_df['description'] = books_df['description'].fillna('')
    
    print(f"   Valid books: {len(books_df):,}")
    
    # Feature engineering
    print("\n🔧 Creating content features...")
    books_df['content_soup'] = create_content_soup(books_df)
    
    # TF-IDF with balanced parameters for this dataset size
    print("\n🧮 Building TF-IDF matrix...")
    tfidf = TfidfVectorizer(
        stop_words='english',
        max_features=5000,      # Optimal for 2-3k books
        ngram_range=(1, 2),     # Unigrams and bigrams
        min_df=2,               # Ignore very rare terms
        max_df=0.7              # Ignore very common terms
    )
    
    tfidf_matrix = tfidf.fit_transform(books_df['content_soup'])
    print(f"   Matrix shape: {tfidf_matrix.shape}")
    print(f"   Features: {len(tfidf.get_feature_names_out()):,}")
    print(f"   Sparsity: {(1 - tfidf_matrix.nnz / (tfidf_matrix.shape[0] * tfidf_matrix.shape[1])) * 100:.1f}%")
    
    # Compute similarity matrix
    print("\n📐 Computing similarity matrix...")
    print("   (This should take 1-2 minutes...)")
    
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
    
    print(f"   ✓ Similarity matrix: {cosine_sim.shape}")
    
    # Quality check
    np.fill_diagonal(cosine_sim, 0)  # Exclude self-similarity
    avg_sim = np.mean(cosine_sim)
    max_sim = np.max(cosine_sim)
    
    print(f"\n📊 Model Quality Metrics:")
    print(f"   Average similarity: {avg_sim:.4f}")
    print(f"   Maximum similarity: {max_sim:.4f}")
    print(f"   Recommendation quality: {'Excellent' if avg_sim < 0.3 else 'Good' if avg_sim < 0.5 else 'Fair'}")
    
    # Restore diagonal
    np.fill_diagonal(cosine_sim, 1.0)
    
    # Save artifacts
    artifacts_dir = 'model_artifacts'
    if not os.path.exists(artifacts_dir):
        os.makedirs(artifacts_dir)
    
    print(f"\n💾 Saving model artifacts...")
    
    books_df.reset_index(drop=True, inplace=True)
    
    pickle.dump(books_df, open(os.path.join(artifacts_dir, 'book_mapping.pkl'), 'wb'))
    pickle.dump(tfidf, open(os.path.join(artifacts_dir, 'vectorizer.pkl'), 'wb'))
    pickle.dump(cosine_sim, open(os.path.join(artifacts_dir, 'similarity_matrix.pkl'), 'wb'))
    
    # Calculate sizes
    total_size = sum(
        os.path.getsize(os.path.join(artifacts_dir, f))
        for f in os.listdir(artifacts_dir)
        if f.endswith('.pkl')
    ) / (1024 * 1024)
    
    print(f"\n{'='*70}")
    print(f"✅ MODEL BUILDING COMPLETE!")
    print(f"{'='*70}")
    print(f"Books in model: {len(books_df):,}")
    print(f"Model size: {total_size:.1f} MB")
    print(f"Average similarity: {avg_sim:.4f}")
    
    # Show sample recommendations
    print(f"\n📚 Quick test - Books similar to first book:")
    test_idx = 0
    test_book = books_df.iloc[test_idx]
    sim_scores = list(enumerate(cosine_sim[test_idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)[1:4]
    
    print(f"\n   Input: {test_book['title']} by {test_book['authors']}")
    print(f"   Similar books:")
    for i, (idx, score) in enumerate(sim_scores, 1):
        similar = books_df.iloc[idx]
        print(f"   {i}. {similar['title']} by {similar['authors']} (score: {score:.3f})")
    
    print(f"\n🚀 Next step: Start API with 'flask --app app run'")
    print(f"   Test with: curl -X POST -H 'Content-Type: application/json' \\")
    print(f"              -d '{{\"titles\": [\"{test_book['title']}\"]}}' \\")
    print(f"              http://127.0.0.1:5000/recommend")

if __name__ == "__main__":
    main()