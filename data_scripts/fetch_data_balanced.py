# data_scripts/fetch_data_balanced.py
# Optimized for 2,000-3,000 books with faster fetching
import requests
import pandas as pd
import time
import os

# API URLs
SUBJECTS_API_URL = "http://openlibrary.org/subjects/"
WORKS_API_URL = "https://openlibrary.org/works/"

def fetch_book_details_fast(work_id):
    """Faster version - fetches book details without making extra author API calls."""
    try:
        response = requests.get(f"{WORKS_API_URL}{work_id}.json", timeout=8)
        response.raise_for_status()
        data = response.json()
        
        # Quick author extraction - just use names if available in the work data
        author_names = []
        for author in data.get('authors', []):
            # Try to get name directly from author object
            if isinstance(author.get('author'), dict):
                name = author['author'].get('name', '')
                if name:
                    author_names.append(name)
        
        # If no names found, make minimal author API calls (max 2)
        if not author_names:
            authors = [author['author']['key'] for author in data.get('authors', [])][:2]
            for author_key in authors:
                try:
                    author_response = requests.get(f"https://openlibrary.org{author_key}.json", timeout=5)
                    if author_response.status_code == 200:
                        author_data = author_response.json()
                        name = author_data.get('name', '')
                        if name:
                            author_names.append(name)
                except:
                    continue
        
        # Extract description
        description = data.get('description', '')
        if isinstance(description, dict):
            description = description.get('value', '')
        
        # Only return if we have minimum required data
        title = data.get('title', '')
        authors = ', '.join(filter(None, author_names))
        
        if not title or not authors:
            return None
            
        return {
            'title': title,
            'authors': authors,
            'subjects': ', '.join(data.get('subjects', [])[:15]),  # Limit subjects
            'description': description[:500] if description else ''  # Limit description length
        }
    except:
        return None

def main():
    """Fetch 2,000-3,000 high-quality books efficiently."""
    
    # Curated list of popular subjects (25 subjects × 100 books = ~2,500 books)
    subjects = [
        # Popular Fiction (most requested)
        "science_fiction", "fantasy", "mystery", "thriller", "romance",
        "horror", "adventure", "dystopian", "historical_fiction",
        
        # Non-Fiction Essentials
        "history", "biography", "science", "psychology", "philosophy",
        "business", "self_help", "memoir",
        
        # Technical (for tech-savvy users)
        "programming", "computer_science", "technology", "mathematics",
        
        # Popular Culture
        "poetry", "cooking", "travel", "health"
    ]
    
    all_books_data = []
    books_per_subject = 100  # Balanced amount
    
    print("="*70)
    print("BALANCED DATA ACQUISITION")
    print("="*70)
    print(f"Subjects: {len(subjects)}")
    print(f"Books per subject: {books_per_subject}")
    print(f"Target: 2,000-3,000 unique books")
    print(f"Estimated time: 15-25 minutes")
    print(f"Current directory: {os.getcwd()}\n")
    
    for idx, subject in enumerate(subjects, 1):
        print(f"[{idx}/{len(subjects)}] Fetching: {subject}...", end=' ')
        
        try:
            # Fetch works list for this subject
            response = requests.get(
                f"{SUBJECTS_API_URL}{subject}.json?limit={books_per_subject}", 
                timeout=10
            )
            response.raise_for_status()
            works = response.json().get('works', [])
            
            successful = 0
            # Process works for this subject
            for work in works:
                work_id = work.get('key', '').replace('/works/', '')
                if work_id:
                    book_details = fetch_book_details_fast(work_id)
                    if book_details:
                        all_books_data.append(book_details)
                        successful += 1
                    time.sleep(0.05)  # Minimal delay for API politeness
            
            print(f"✓ {successful} books | Total: {len(all_books_data)}")
            
        except Exception as e:
            print(f"✗ Error: {str(e)[:50]}")
            continue
    
    if not all_books_data:
        print("\n❌ ERROR: No books were fetched. Check your internet connection.")
        return
    
    # Create DataFrame and clean data
    print(f"\n{'='*70}")
    print("Processing and cleaning data...")
    print(f"{'='*70}")
    
    books_df = pd.DataFrame(all_books_data)
    initial_count = len(books_df)
    
    # Remove duplicates
    books_df.drop_duplicates(subset=['title', 'authors'], inplace=True)
    
    # Quality filters
    books_df = books_df[
        (books_df['title'].str.len() > 1) & 
        (books_df['authors'].str.len() > 0) &
        (books_df['title'].str.len() < 200)  # Remove unusually long titles
    ]
    
    # Save to CSV
    output_path = 'book_data.csv'
    books_df.to_csv(output_path, index=False)
    
    # Statistics
    print(f"\n{'='*70}")
    print(f"✅ DATA ACQUISITION COMPLETE!")
    print(f"{'='*70}")
    print(f"Dataset saved to: {os.path.abspath(output_path)}")
    print(f"Raw books fetched: {initial_count:,}")
    print(f"Unique quality books: {len(books_df):,}")
    print(f"Duplicates removed: {initial_count - len(books_df):,}")
    print(f"Data retention: {len(books_df)/initial_count*100:.1f}%")
    
    # Sample some books to verify quality
    print(f"\n📚 Sample books from dataset:")
    for i, row in books_df.head(5).iterrows():
        print(f"   • {row['title']} by {row['authors']}")
    
    print(f"\n🎯 Next step: Run 'python data_scripts/build_model.py'")

if __name__ == "__main__":
    main()