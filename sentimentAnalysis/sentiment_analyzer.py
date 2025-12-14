import pandas as pd
import os
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.stem import WordNetLemmatizer
from collections import Counter, defaultdict
from nltk.sentiment.vader import SentimentIntensityAnalyzer

# Télécharger les ressources nécessaires de NLTK
nltk.download('punkt')
nltk.download('stopwords')
nltk.download('wordnet')
nltk.download('vader_lexicon')

lemmatizer = WordNetLemmatizer()
stop_words = set(stopwords.words('english'))


def load_reviews(csv_file):
    """ Charge les avis depuis un fichier CSV en s'assurant de la bonne lecture """
    return pd.read_csv(csv_file, encoding="utf-8")


def clean_review(review):
    """ Nettoie un avis en supprimant HTML, URLs, ponctuation et en appliquant la lemmatisation """
    if pd.isna(review):
        return ""

    review = review.lower()
    review = re.sub(r'<.*?>', '', review)  # Supprimer balises HTML
    review = re.sub(r'http\S+|www\S+', '', review)  # Supprimer URLs
    review = re.sub(r'\W', ' ', review)  # Supprimer caractères spéciaux
    review = re.sub(r'\d', '', review)  # Supprimer chiffres
    tokens = word_tokenize(review)
    tokens = [lemmatizer.lemmatize(word) for word in tokens if word not in stop_words]

    return ' '.join(tokens)


def clean_reviews(reviews):
    """ Nettoie tous les avis et applique la normalisation """
    reviews['cleaned_review_text'] = reviews['review_text'].astype(str).apply(clean_review)
    return reviews


def calculate_word_frequencies(cleaned_reviews):
    """ Calcule la fréquence normalisée des mots """
    all_words = ' '.join(cleaned_reviews['cleaned_review_text']).split()
    word_frequencies = Counter(all_words)

    if not word_frequencies:
        return {}

    max_frequency = max(word_frequencies.values())
    return {word: freq / max_frequency for word, freq in word_frequencies.items()}


def generate_summary(cleaned_reviews, word_frequencies, max_sentences=5):
    """ Génère un résumé basé sur la fréquence des mots """
    sentences = [sent for review in cleaned_reviews['review_text'] for sent in sent_tokenize(str(review))]
    sentence_scores = defaultdict(int)

    for sentence in sentences:
        for word in word_tokenize(sentence.lower()):
            if word in word_frequencies:
                sentence_scores[sentence] += word_frequencies[word]

    summary_sentences = sorted(sentence_scores, key=sentence_scores.get, reverse=True)[:max_sentences]
    return ' '.join(summary_sentences)


def analyze_sentiment(review):
    """ Analyse le sentiment d'un avis en utilisant Vader """
    sid = SentimentIntensityAnalyzer()
    sentiment_scores = sid.polarity_scores(review)

    return 'pos' if sentiment_scores['compound'] >= 0.05 else 'neg' if sentiment_scores['compound'] <= -0.05 else 'neu'


def main(csv_file, cleaned_output_file, summary_output_file):
    reviews = load_reviews(csv_file)
    cleaned_reviews = clean_reviews(reviews)

    # Analyse des sentiments
    cleaned_reviews['sentiment'] = cleaned_reviews['cleaned_review_text'].apply(analyze_sentiment)

    # Sauvegarde des avis nettoyés
    cleaned_reviews.to_csv(cleaned_output_file, index=False, encoding="utf-8")
    print(f"Cleaned reviews saved to {cleaned_output_file}")

    # Génération du résumé
    word_frequencies = calculate_word_frequencies(cleaned_reviews)
    summary = generate_summary(cleaned_reviews, word_frequencies)

    with open(summary_output_file, 'w', encoding="utf-8") as f:
        f.write(summary)

    print(f"Summary saved to {summary_output_file}")


if __name__ == "__main__":
    base_path = os.path.dirname(__file__)
    raw_reviews_path = os.path.join(base_path, "..", "data", "raw_reviews.csv")
    processed_reviews_path = os.path.join(base_path, "..", "data", "processed_reviews.csv")
    summary_path = os.path.join(base_path, "..", "data", "review_summary.txt")

    main(raw_reviews_path, processed_reviews_path, summary_path)
